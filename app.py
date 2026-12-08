import os
from datetime import datetime, timezone
from typing import Optional

import numpy as np
import pandas as pd
import yfinance as yf
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request

APP_NAME = "My Trading AI"
SYMBOL = os.getenv("YF_SYMBOL", "GC=F")  # Gold futures proxy; not broker XAUUSD
INTERVAL = os.getenv("INTERVAL", "15m")
PERIOD = os.getenv("PERIOD", "5d")
START_BALANCE = float(os.getenv("START_BALANCE", "30"))
RISK_PERCENT = float(os.getenv("RISK_PERCENT", "1.0"))
templates = Jinja2Templates(directory="templates")
app = FastAPI(title=APP_NAME)

def get_market_data():
    ticker = yf.Ticker(SYMBOL)
    df = ticker.history(period=PERIOD, interval=INTERVAL, auto_adjust=False)
    if df is None or df.empty or len(df) < 50:
        raise RuntimeError("Market data unavailable. Try again later or check the data provider.")
    df = df.rename(columns=str.title)
    return df.dropna()

def analyze(df):
    close = df["Close"]
    high, low = df["High"], df["Low"]
    ema_fast = close.ewm(span=9, adjust=False).mean()
    ema_slow = close.ewm(span=21, adjust=False).mean()

    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    prev_close = close.shift(1)
    tr = pd.concat([(high-low), (high-prev_close).abs(), (low-prev_close).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()

    price = float(close.iloc[-1])
    ef, es = float(ema_fast.iloc[-1]), float(ema_slow.iloc[-1])
    rv = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else 50.0
    av = float(atr.iloc[-1]) if pd.notna(atr.iloc[-1]) else price * 0.002

    signal = "NO TRADE"
    reason = "Trend / momentum conditions are not aligned."
    if ef > es and 50 < rv < 68:
        signal, reason = "BUY", "EMA 9 is above EMA 21 and RSI confirms positive momentum."
    elif ef < es and 32 < rv < 50:
        signal, reason = "SELL", "EMA 9 is below EMA 21 and RSI confirms negative momentum."

    # ATR-based illustrative levels. These are analysis levels, not guaranteed fills.
    if signal == "BUY":
        sl = price - 1.5 * av
        tp = price + 2.0 * av
    elif signal == "SELL":
        sl = price + 1.5 * av
        tp = price - 2.0 * av
    else:
        sl = tp = None

    risk_cash = START_BALANCE * (RISK_PERCENT / 100)
    return {
        "symbol": SYMBOL, "interval": INTERVAL, "price": price,
        "signal": signal, "reason": reason, "rsi": rv,
        "ema9": ef, "ema21": es, "atr": av,
        "sl": sl, "tp": tp, "risk_cash": risk_cash,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "mode": "PAPER / ANALYSIS ONLY"
    }

@app.get("/api/signal")
def signal():
    try:
        return {"ok": True, **analyze(get_market_data())}
    except Exception as e:
        return {"ok": False, "error": str(e),
                "hint": "Yahoo Finance data can be delayed, unavailable, or rate-limited."}

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "app_name": APP_NAME})

@app.get("/health")
def health():
    return {"status": "ok", "app": APP_NAME}
