"""Aggregate multiple headline scores: weighted mean, recency decay, confidence."""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import List, Optional, Tuple


def recency_weight(timestamp: datetime, half_life_hours: float = 6.0) -> float:
    """
    Exponential decay weight based on age.
    A headline that is ``half_life_hours`` old gets weight 0.5.
    """
    now = datetime.now(tz=timezone.utc)
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    age_hours = (now - timestamp).total_seconds() / 3600.0
    return math.exp(-math.log(2) * age_hours / half_life_hours)


def aggregate_scores(
    scores: List[float],
    weights: Optional[List[float]] = None,
) -> Tuple[float, float]:
    """
    Return (weighted_mean, confidence).

    confidence = absolute value of weighted mean (how strongly the signal agrees).
    All scores should be in [-1, 1].
    """
    if not scores:
        return 0.0, 0.0

    if weights is None:
        weights = [1.0] * len(scores)

    total_weight = sum(weights)
    if total_weight == 0:
        return 0.0, 0.0

    weighted_sum = sum(s * w for s, w in zip(scores, weights))
    mean = weighted_sum / total_weight
    confidence = abs(mean)
    return mean, confidence


def aggregate_with_recency(
    scored_headlines: List[Tuple[str, float, datetime]],
    half_life_hours: float = 6.0,
) -> Tuple[float, float]:
    """
    Aggregate (headline, score, timestamp) triples with recency decay.

    Returns (weighted_mean, confidence).
    """
    if not scored_headlines:
        return 0.0, 0.0

    weights = [recency_weight(ts, half_life_hours) for _, _, ts in scored_headlines]
    scores = [score for _, score, _ in scored_headlines]
    return aggregate_scores(scores, weights)
