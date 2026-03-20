"""Price momentum signal: RSI(14), MACD(12/26/9), rate-of-change."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .base import Signal
from ..output.result import Direction, SignalResult

RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9


def compute_rsi(closes: pd.Series, period: int = RSI_PERIOD) -> float:
    """Compute RSI for the most recent bar."""
    if len(closes) < period + 1:
        return 50.0  # neutral fallback

    delta = closes.diff().dropna()
    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)

    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()

    last_gain = avg_gain.iloc[-1]
    last_loss = avg_loss.iloc[-1]

    if last_loss == 0:
        return 100.0
    rs = last_gain / last_loss
    return float(100 - 100 / (1 + rs))


def compute_macd(
    closes: pd.Series,
    fast: int = MACD_FAST,
    slow: int = MACD_SLOW,
    signal: int = MACD_SIGNAL,
) -> tuple[float, float, float]:
    """
    Return (macd_line, signal_line, histogram) for the last bar.
    """
    ema_fast = closes.ewm(span=fast, adjust=False).mean()
    ema_slow = closes.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line

    return float(macd_line.iloc[-1]), float(signal_line.iloc[-1]), float(histogram.iloc[-1])


class MomentumSignal(Signal):
    """
    Momentum signal based on RSI + MACD.

    Decision logic
    --------------
    - RSI < 35 → bullish; RSI > 65 → bearish
    - MACD crossover (macd_line > signal_line) → bullish confirmation
    - RSI + MACD agreement → BUY / SELL
    - RSI alone (no MACD confirmation) → HOLD
    - Confidence scales with distance from neutral RSI (50)
    """

    name = "momentum"

    def score(self, data: Any) -> SignalResult:
        """
        Parameters
        ----------
        data : pd.DataFrame or pd.Series
            If DataFrame, uses the 'Close' column.
            If Series, treated as close prices directly.
        """
        if isinstance(data, pd.DataFrame):
            closes = data["Close"].dropna()
        elif isinstance(data, pd.Series):
            closes = data.dropna()
        else:
            raise TypeError(f"Expected DataFrame or Series, got {type(data)}")

        rsi = compute_rsi(closes)
        macd_line, signal_line, _ = compute_macd(closes)

        macd_bullish = macd_line > signal_line
        macd_bearish = macd_line < signal_line

        rsi_bullish = rsi < 35
        rsi_bearish = rsi > 65

        # Confidence: distance from neutral
        rsi_distance = abs(rsi - 50) / 50.0  # 0–1

        if rsi_bullish and macd_bullish:
            direction = Direction.BUY
            confidence = min(1.0, rsi_distance * 1.2)
        elif rsi_bearish and macd_bearish:
            direction = Direction.SELL
            confidence = min(1.0, rsi_distance * 1.2)
        else:
            direction = Direction.HOLD
            confidence = 1.0 - rsi_distance  # more neutral = more confident in HOLD

        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=round(confidence, 4),
            value=round(rsi, 4),
            metadata={
                "rsi": round(rsi, 2),
                "macd_line": round(macd_line, 6),
                "macd_signal": round(signal_line, 6),
                "macd_bullish": macd_bullish,
                "rsi_bullish": rsi_bullish,
                "rsi_bearish": rsi_bearish,
            },
        )
