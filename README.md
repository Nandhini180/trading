# My Trading AI — demo starter

A small cloud-deployable web dashboard that calculates a basic Gold trend/momentum signal.
It is **analysis-only / paper mode**. It does not connect to MT5 and does not place trades.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```
Open http://localhost:8000

## Deploy to Render
1. Create a GitHub account and a new empty repository.
2. Upload all files in this folder to the repository (keep `app.py`, `Dockerfile`, `render.yaml`, `requirements.txt`, and `templates/`).
3. In Render, choose **New + → Blueprint**, connect the repository, and deploy.
4. Open the generated `onrender.com` URL. The first market-data request may take a little time.

Free hosting availability and sleep limits can change. Market data is supplied by Yahoo Finance through `yfinance`; it can be delayed, rate-limited, or unavailable. `GC=F` is a gold-futures proxy, not your broker's exact XAUUSD quote.

## Configuration
Environment variables:
- `START_BALANCE` default 30
- `RISK_PERCENT` default 1.0 (illustrative risk budget only)
- `YF_SYMBOL` default `GC=F`
- `INTERVAL` default `15m`

## Important before live trading
This project does not send orders. Do not add broker passwords/API secrets to source code or GitHub.
A real MT5 auto-trader requires a separate execution service running an MT5 terminal (normally on Windows/VPS), broker-specific symbol/contract settings, demo testing, position sizing based on contract specifications, max daily loss controls, and secure secret storage. Stop-loss execution can slip during gaps/fast markets. No strategy can guarantee a win rate or daily profit.
