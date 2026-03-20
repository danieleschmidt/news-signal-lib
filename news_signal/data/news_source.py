"""Abstract NewsSource interface + MockNewsSource for testing/demo."""
from __future__ import annotations

import random
from abc import ABC, abstractmethod
from datetime import datetime, timezone, timedelta
from typing import List, Optional, Tuple


class NewsSource(ABC):
    """Abstract news provider. Implementors return (headline, timestamp) pairs."""

    @abstractmethod
    def fetch(
        self,
        symbol: str,
        limit: int = 20,
    ) -> List[Tuple[str, datetime]]:
        """
        Fetch recent headlines for *symbol*.

        Returns list of (headline_text, utc_datetime) tuples,
        most-recent first.
        """


POSITIVE_TEMPLATES = [
    "{symbol} beats earnings expectations",
    "{symbol} raises guidance, analysts bullish",
    "{symbol} announces record revenue growth",
    "{symbol} wins major contract, stock surges",
    "{symbol} reports strong quarterly profit",
    "{symbol} receives analyst upgrade",
    "{symbol} launches successful new product",
    "{symbol} expands into new markets",
]

NEGATIVE_TEMPLATES = [
    "{symbol} faces regulatory headwinds",
    "{symbol} misses earnings forecast",
    "{symbol} cuts guidance amid uncertainty",
    "{symbol} under investigation, shares fall",
    "{symbol} loses key contract",
    "{symbol} receives analyst downgrade",
    "{symbol} struggles with rising costs",
    "{symbol} reports disappointing results",
]

NEUTRAL_TEMPLATES = [
    "{symbol} announces leadership transition",
    "{symbol} to report earnings next week",
    "{symbol} holds annual shareholder meeting",
    "{symbol} files quarterly report with SEC",
]


class MockNewsSource(NewsSource):
    """
    Synthetic news source for testing and demos.

    Parameters
    ----------
    bias : float
        Range [-1, 1]. Positive = lean positive, negative = lean negative.
        0.0 = random mix.
    seed : Optional[int]
        Random seed for reproducibility.
    """

    def __init__(self, bias: float = 0.0, seed: Optional[int] = None) -> None:
        self.bias = max(-1.0, min(1.0, bias))
        self._rng = random.Random(seed)

    def fetch(
        self,
        symbol: str,
        limit: int = 20,
    ) -> List[Tuple[str, datetime]]:
        headlines = []
        now = datetime.now(tz=timezone.utc)

        # Build weighted pool based on bias
        pos_weight = 0.5 + 0.5 * self.bias
        neg_weight = 0.5 - 0.5 * self.bias

        for i in range(limit):
            r = self._rng.random()
            if r < pos_weight * 0.7:
                template = self._rng.choice(POSITIVE_TEMPLATES)
            elif r < pos_weight * 0.7 + neg_weight * 0.7:
                template = self._rng.choice(NEGATIVE_TEMPLATES)
            else:
                template = self._rng.choice(NEUTRAL_TEMPLATES)

            headline = template.format(symbol=symbol)
            # Stagger timestamps — older as index grows
            ts = now - timedelta(hours=i * 2 + self._rng.uniform(0, 1.5))
            headlines.append((headline, ts))

        return headlines
