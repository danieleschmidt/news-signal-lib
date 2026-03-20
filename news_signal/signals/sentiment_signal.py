"""Sentiment → trading signal: STRONG_BUY / BUY / HOLD / SELL / STRONG_SELL."""
from __future__ import annotations

from typing import Any, List, Tuple
from datetime import datetime

from .base import Signal
from ..output.result import Direction, SignalResult
from ..sentiment.vader import score_headlines
from ..sentiment.aggregator import aggregate_scores, aggregate_with_recency


class SentimentSignal(Signal):
    """
    Convert headline sentiment (VADER compound) into a trading direction.

    Thresholds
    ----------
    - STRONG_BUY  : compound ≥  0.5
    - BUY         : compound  0.2–0.5
    - STRONG_SELL : compound ≤ -0.5
    - SELL        : compound -0.5 to -0.2
    - HOLD        : otherwise
    """

    name = "sentiment"

    def score(self, data: Any) -> SignalResult:
        """
        Parameters
        ----------
        data : list of str | list of (str, float) | list of (str, float, datetime)
            - List of headline strings → scores computed internally
            - List of (headline, score) tuples → scores used directly
            - List of (headline, score, timestamp) → recency-weighted
        """
        if not data:
            return SignalResult(
                signal_name=self.name,
                direction=Direction.HOLD,
                confidence=0.0,
                value=0.0,
                metadata={"headline_count": 0},
            )

        sample = data[0]

        if isinstance(sample, str):
            # Plain headlines — score them
            scores = score_headlines(data)
            compound, confidence = aggregate_scores(scores)
            headline_count = len(data)
        elif len(sample) == 3:
            # (headline, score, timestamp) — recency weighted
            compound, confidence = aggregate_with_recency(data)
            headline_count = len(data)
        else:
            # (headline, score) — use scores directly
            scores = [s for _, s in data]
            compound, confidence = aggregate_scores(scores)
            headline_count = len(data)

        direction = _compound_to_direction(compound)

        return SignalResult(
            signal_name=self.name,
            direction=direction,
            confidence=round(confidence, 4),
            value=round(compound, 4),
            metadata={"compound": round(compound, 4), "headline_count": headline_count},
        )


def _compound_to_direction(compound: float) -> Direction:
    if compound >= 0.5:
        return Direction.STRONG_BUY
    elif compound >= 0.2:
        return Direction.BUY
    elif compound <= -0.5:
        return Direction.STRONG_SELL
    elif compound <= -0.2:
        return Direction.SELL
    else:
        return Direction.HOLD
