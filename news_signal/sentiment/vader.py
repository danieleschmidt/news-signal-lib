"""VADER sentiment scorer with batch support and simple caching."""
from __future__ import annotations

import hashlib
import functools
from typing import Dict, List, Tuple


def _get_analyzer():
    """Lazy-load VADER analyzer (caches at module level)."""
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    return SentimentIntensityAnalyzer()


@functools.lru_cache(maxsize=2048)
def _score_cached(text: str) -> float:
    """Return compound score for text (cached by text hash)."""
    analyzer = _get_analyzer()
    return analyzer.polarity_scores(text)["compound"]


def score_headline(headline: str) -> float:
    """Return VADER compound score [-1, 1] for a single headline."""
    return _score_cached(headline.strip())


def score_headlines(headlines: List[str]) -> List[float]:
    """Batch-score a list of headlines."""
    return [score_headline(h) for h in headlines]


def score_headlines_with_scores(headlines: List[str]) -> List[Tuple[str, float]]:
    """Return (headline, compound_score) pairs."""
    return [(h, score_headline(h)) for h in headlines]


def clear_cache() -> None:
    """Clear the in-memory score cache."""
    _score_cached.cache_clear()
