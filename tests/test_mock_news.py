"""Tests for MockNewsSource."""
import pytest
from datetime import datetime, timezone
from news_signal.data.news_source import MockNewsSource


def test_mock_news_returns_headlines():
    src = MockNewsSource(seed=42)
    headlines = src.fetch("AAPL", limit=10)
    assert len(headlines) == 10
    for h, ts in headlines:
        assert isinstance(h, str)
        assert "AAPL" in h
        assert isinstance(ts, datetime)


def test_mock_news_positive_bias():
    from news_signal.sentiment.vader import score_headlines
    src = MockNewsSource(bias=1.0, seed=0)
    headlines = [h for h, _ in src.fetch("MSFT", limit=20)]
    scores = score_headlines(headlines)
    avg = sum(scores) / len(scores)
    # Strong positive bias should yield mostly positive headlines
    assert avg > 0.0, f"Expected positive avg with bias=1.0, got {avg}"


def test_mock_news_negative_bias():
    from news_signal.sentiment.vader import score_headlines
    src = MockNewsSource(bias=-1.0, seed=0)
    headlines = [h for h, _ in src.fetch("TSLA", limit=20)]
    scores = score_headlines(headlines)
    avg = sum(scores) / len(scores)
    assert avg < 0.3, f"Expected mostly negative with bias=-1.0, got {avg}"


def test_mock_news_timestamps_are_ordered():
    src = MockNewsSource(seed=7)
    results = src.fetch("GOOG", limit=5)
    timestamps = [ts for _, ts in results]
    # Most recent first
    assert timestamps[0] >= timestamps[-1]


def test_mock_news_reproducible():
    src1 = MockNewsSource(seed=123)
    src2 = MockNewsSource(seed=123)
    h1 = [h for h, _ in src1.fetch("XYZ", limit=5)]
    h2 = [h for h, _ in src2.fetch("XYZ", limit=5)]
    assert h1 == h2
