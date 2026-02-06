# prices.py
from __future__ import annotations

import time
from typing import Dict, Any

import yfinance as yf


def _pct_change(last: float, prev: float) -> float:
    if prev == 0:
        return 0.0
    return (last - prev) / prev * 100.0


def get_market_data() -> Dict[str, Dict[str, Any]]:
    """
    Free proxies (not futures live):
    - QQQ ~ NQ
    - SPY ~ ES
    - ^VIX ~ volatility
    """
    out: Dict[str, Dict[str, Any]] = {}
    tickers = ["QQQ", "SPY", "^VIX"]

    for t in tickers:
        try:
            df = yf.Ticker(t).history(period="5d", interval="1d")
            if df is None or df.empty or len(df) < 2:
                continue
            last = float(df["Close"].iloc[-1])
            prev = float(df["Close"].iloc[-2])
            out[t] = {
                "price": round(last, 2),
                "change_pct": round(_pct_change(last, prev), 2),
                "ts": int(time.time()),
            }
        except Exception:
            # Fail closed: return missing values rather than crashing the app
            continue

    return out
