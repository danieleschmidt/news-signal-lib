"""Tests for VADER scorer."""
import pytest
from news_signal.sentiment.vader import score_headline, score_headlines, score_headlines_with_scores


def test_vader_scores_positive_headline():
    score = score_headline("Company beats earnings expectations with record profits")
    assert score > 0.2, f"Expected positive score, got {score}"


def test_vader_scores_negative_headline():
    score = score_headline("Company crashes amid massive losses and fraud allegations")
    assert score < -0.2, f"Expected negative score, got {score}"


def test_vader_scores_neutral_headline():
    score = score_headline("Company files quarterly report with SEC")
    # Neutral headlines should be near 0
    assert -0.3 < score < 0.3


def test_vader_batch_scoring():
    headlines = [
        "Stock soars to new highs on strong earnings",
        "Company reports disappointing results",
        "Annual shareholder meeting scheduled",
    ]
    scores = score_headlines(headlines)
    assert len(scores) == 3
    assert all(isinstance(s, float) for s in scores)
    # First should be most positive, second most negative
    assert scores[0] > scores[1]


def test_vader_batch_with_scores():
    headlines = ["Great results!", "Terrible losses!"]
    pairs = score_headlines_with_scores(headlines)
    assert len(pairs) == 2
    assert pairs[0][0] == "Great results!"
    assert isinstance(pairs[0][1], float)


def test_vader_compound_range():
    """All scores should be in [-1, 1]."""
    samples = [
        "amazing wonderful fantastic great",
        "terrible horrible awful disaster",
        "the company filed a report",
    ]
    for h in samples:
        s = score_headline(h)
        assert -1.0 <= s <= 1.0, f"Out of range: {s} for {h!r}"
