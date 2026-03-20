"""Market regime signal: VIX + momentum composite → BULL / NEUTRAL / BEAR."""
from __future__ import annotations

from typing import Any, Optional

from .base import Signal
from ..output.result import Direction, Regime, SignalResult


VIX_BULL_THRESHOLD = 15.0
VIX_BEAR_THRESHOLD = 25.0

BEAR_POSITION_MULTIPLIER = 0.5
NORMAL_POSITION_MULTIPLIER = 1.0

# Sentinel for "fetch live VIX" vs explicitly passing None (unavailable)
_FETCH_LIVE = object()


def _fetch_vix() -> Optional[float]:
    """Fetch latest VIX close from yfinance. Returns None on failure."""
    try:
        import yfinance as yf

        vix = yf.Ticker("^VIX")
        hist = vix.history(period="5d")
        if hist.empty:
            return None
        return float(hist["Close"].iloc[-1])
    except Exception:
        return None


class RegimeSignal(Signal):
    """
    Market regime classifier.

    - VIX < 15  → BULL  (low fear, positive multiplier)
    - VIX 15–25 → NEUTRAL
    - VIX > 25  → BEAR  (high fear, halve position sizes)

    data parameter can be:
    - float VIX value directly (for testing / offline use)
    - None / "live" → fetch via yfinance
    - str symbol (ignored, fetches ^VIX regardless)

    The returned SignalResult carries the regime and position multiplier in
    metadata for use by downstream components.
    """

    name = "regime"

    def score(self, data: Any = _FETCH_LIVE) -> SignalResult:
        if isinstance(data, (int, float)):
            vix = float(data)
        elif data is None:
            # Explicitly passed None → unavailable (e.g. testing fallback)
            vix = None
        else:
            # Default sentinel or string "live" → fetch from yfinance
            vix = _fetch_vix()

        if vix is None:
            return SignalResult(
                signal_name=self.name,
                direction=Direction.HOLD,
                confidence=0.1,
                value=0.0,
                metadata={
                    "regime": Regime.NEUTRAL.value,
                    "vix": None,
                    "position_multiplier": NORMAL_POSITION_MULTIPLIER,
                    "fallback": True,
                },
            )

        if vix < VIX_BULL_THRESHOLD:
            regime = Regime.BULL
            direction = Direction.BUY
            multiplier = NORMAL_POSITION_MULTIPLIER
        elif vix > VIX_BEAR_THRESHOLD:
            regime = Regime.BEAR
            direction = Direction.SELL
            multiplier = BEAR_POSITION_MULTIPLIER
        else:
            regime = Regime.NEUTRAL
            direction = Direction.HOLD
            multiplier = NORMAL_POSITION_MULTIPLIER

        # Confidence: distance from thresholds
        if regime == Regime.BULL:
            confidence = min(1.0, (VIX_BULL_THRESHOLD - vix) / VIX_BULL_THRESHOLD)
        elif regime == Regime.BEAR:
            confidence = min(1.0, (vix - VIX_BEAR_THRESHOLD) / VIX_BEAR_THRESHOLD)
        else:
            confidence = 0.5

        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=round(abs(confidence), 4),
            value=round(vix, 2),
            metadata={
                "regime": regime.value,
                "vix": round(vix, 2),
                "position_multiplier": multiplier,
            },
        )
