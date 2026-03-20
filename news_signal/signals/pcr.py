"""Put/call ratio signal from options data (yfinance-based, graceful fallback)."""
from __future__ import annotations

from typing import Any, Optional

from .base import Signal
from ..output.result import Direction, SignalResult

# PCR thresholds: high PCR = bearish sentiment (puts > calls), low = bullish
PCR_BEARISH_THRESHOLD = 1.2
PCR_BULLISH_THRESHOLD = 0.7


def _fetch_pcr(symbol: str) -> Optional[float]:
    """
    Attempt to compute put/call ratio from yfinance options chain.
    Returns None on any failure.
    """
    try:
        import yfinance as yf

        ticker = yf.Ticker(symbol)
        expirations = ticker.options
        if not expirations:
            return None

        # Use nearest expiry
        chain = ticker.option_chain(expirations[0])
        put_volume = chain.puts["volume"].fillna(0).sum()
        call_volume = chain.calls["volume"].fillna(0).sum()

        if call_volume == 0:
            return None

        return float(put_volume / call_volume)
    except Exception:
        return None


class PCRSignal(Signal):
    """
    Put/Call Ratio signal.

    - PCR > 1.2 → SELL (too many puts = bearish)
    - PCR < 0.7 → BUY  (too many calls = bullish)
    - otherwise → HOLD
    - Falls back to HOLD with low confidence if data unavailable.

    data parameter can be:
    - str symbol name (live fetch via yfinance)
    - float PCR value directly (for testing)
    """

    name = "pcr"

    def score(self, data: Any) -> SignalResult:
        if isinstance(data, (int, float)):
            pcr = float(data)
        elif isinstance(data, str):
            pcr = _fetch_pcr(data)
        else:
            pcr = None

        if pcr is None:
            return SignalResult(
                signal_name=self.name,
                direction=Direction.HOLD,
                confidence=0.1,
                value=0.0,
                metadata={"pcr": None, "fallback": True},
            )

        # Confidence scales with distance from 1.0 (neutral)
        distance = abs(pcr - 1.0)
        confidence = min(1.0, distance / 0.5)

        if pcr > PCR_BEARISH_THRESHOLD:
            direction = Direction.SELL
        elif pcr < PCR_BULLISH_THRESHOLD:
            direction = Direction.BUY
        else:
            direction = Direction.HOLD

        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=round(confidence, 4),
            value=round(pcr, 4),
            metadata={"pcr": round(pcr, 4)},
        )
