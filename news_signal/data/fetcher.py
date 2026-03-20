"""Price fetcher: yfinance wrapper with retry and simple in-process caching."""
from __future__ import annotations

import time
import functools
from datetime import datetime, timedelta
from typing import Optional

import pandas as pd


# Simple TTL cache keyed on (symbol, period, interval)
_cache: dict = {}
_cache_ts: dict = {}
_TTL_SECONDS = 300  # 5 minutes


def _cache_key(symbol: str, period: str, interval: str) -> str:
    return f"{symbol}:{period}:{interval}"


def fetch_prices(
    symbol: str,
    period: str = "3mo",
    interval: str = "1d",
    retries: int = 3,
    retry_delay: float = 1.0,
) -> pd.DataFrame:
    """
    Fetch OHLCV price data for *symbol* using yfinance.

    Results are cached in-process for ``_TTL_SECONDS`` seconds.

    Parameters
    ----------
    symbol   : Ticker symbol (e.g. "AAPL")
    period   : yfinance period string (e.g. "3mo", "1y")
    interval : yfinance interval string (e.g. "1d", "1h")
    retries  : Number of retry attempts on failure
    retry_delay : Seconds between retries

    Returns
    -------
    pd.DataFrame with columns: Open, High, Low, Close, Volume
    """
    key = _cache_key(symbol, period, interval)
    now = time.time()

    if key in _cache and now - _cache_ts.get(key, 0) < _TTL_SECONDS:
        return _cache[key]

    import yfinance as yf

    last_exc: Optional[Exception] = None
    for attempt in range(retries):
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)
            if df.empty:
                raise ValueError(f"No price data returned for {symbol!r}")
            _cache[key] = df
            _cache_ts[key] = now
            return df
        except Exception as exc:
            last_exc = exc
            if attempt < retries - 1:
                time.sleep(retry_delay)

    raise RuntimeError(
        f"Failed to fetch prices for {symbol!r} after {retries} attempts: {last_exc}"
    )


def clear_price_cache() -> None:
    """Clear the in-process price cache."""
    _cache.clear()
    _cache_ts.clear()
