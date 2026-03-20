"""Confluence signal: weighted sum across active signals, requires N to agree."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .base import Signal
from ..output.result import Direction, SignalResult

_BUY_DIRECTIONS = {Direction.BUY, Direction.STRONG_BUY}
_SELL_DIRECTIONS = {Direction.SELL, Direction.STRONG_SELL}


class ConfluenceSignal(Signal):
    """
    Meta-signal that aggregates results from multiple child signals.

    Rules
    -----
    - Requires ≥ ``min_agreement`` signals to agree for a BUY/SELL call.
    - If all active signals agree → STRONG_BUY / STRONG_SELL.
    - Any disagreement → HOLD.
    - Confidence = fraction of active signals agreeing with the majority.

    Parameters
    ----------
    min_agreement : int
        Minimum number of agreeing signals to emit BUY / SELL (default 2).
    """

    name = "confluence"

    def __init__(self, min_agreement: int = 2) -> None:
        self.min_agreement = min_agreement

    def score(self, data: Any) -> SignalResult:
        """
        Parameters
        ----------
        data : list of SignalResult
            Results from other signals to aggregate.
        """
        if not data:
            return SignalResult(
                signal_name=self.name,
                direction=Direction.HOLD,
                confidence=0.0,
                value=0.0,
                metadata={"signal_count": 0},
            )

        results: List[SignalResult] = data
        n = len(results)

        buy_count = sum(1 for r in results if r.direction in _BUY_DIRECTIONS)
        sell_count = sum(1 for r in results if r.direction in _SELL_DIRECTIONS)

        max_agree = max(buy_count, sell_count)
        fraction_agree = max_agree / n

        is_all_buy = buy_count == n
        is_all_sell = sell_count == n

        if buy_count >= self.min_agreement and buy_count > sell_count:
            if is_all_buy:
                direction = Direction.STRONG_BUY
            else:
                direction = Direction.BUY
        elif sell_count >= self.min_agreement and sell_count > buy_count:
            if is_all_sell:
                direction = Direction.STRONG_SELL
            else:
                direction = Direction.SELL
        else:
            direction = Direction.HOLD
            fraction_agree = 1.0 - fraction_agree  # inverse: confidence in HOLD

        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=round(fraction_agree, 4),
            value=round(fraction_agree, 4),
            metadata={
                "buy_count": buy_count,
                "sell_count": sell_count,
                "signal_count": n,
                "min_agreement": self.min_agreement,
            },
        )
