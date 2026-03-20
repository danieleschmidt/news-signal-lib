"""Tests for sentiment aggregator."""
import pytest
from datetime import datetime, timezone, timedelta
from news_signal.sentiment.aggregator import (
    aggregate_scores,
    aggregate_with_recency,
    recency_weight,
)


def test_aggregate_scores_positive():
    scores = [0.6, 0.7, 0.8]
    mean, conf = aggregate_scores(scores)
    assert mean > 0.5
    assert conf == pytest.approx(mean, abs=1e-9)


def test_aggregate_scores_negative():
    scores = [-0.6, -0.7, -0.8]
    mean, conf = aggregate_scores(scores)
    assert mean < -0.5
    assert conf > 0.5


def test_aggregate_scores_empty():
    mean, conf = aggregate_scores([])
    assert mean == 0.0
    assert conf == 0.0


def test_aggregate_with_weights():
    # Heavy weight on positive score
    scores = [0.8, -0.8]
    weights = [10.0, 1.0]
    mean, conf = aggregate_scores(scores, weights)
    assert mean > 0, "Heavy weight on positive should yield positive mean"


def test_recency_weight_fresh():
    now = datetime.now(tz=timezone.utc)
    w = recency_weight(now, half_life_hours=6)
    assert w == pytest.approx(1.0, abs=0.01)


def test_recency_weight_half_life():
    ts = datetime.now(tz=timezone.utc) - timedelta(hours=6)
    w = recency_weight(ts, half_life_hours=6)
    assert w == pytest.approx(0.5, abs=0.05)


def test_recency_decay():
    """Older headlines should be weighted less."""
    now = datetime.now(tz=timezone.utc)
    recent = ("AAPL beats earnings", 0.8, now - timedelta(hours=1))
    old = ("AAPL disappoints", -0.8, now - timedelta(hours=20))
    mean, conf = aggregate_with_recency([recent, old])
    # Recent positive should dominate
    assert mean > 0, f"Recent positive should dominate, got mean={mean}"


def test_aggregator_confidence():
    """Confidence scales with agreement (all same direction)."""
    all_positive = [0.7, 0.8, 0.9]
    mixed = [0.7, -0.7, 0.0]
    _, conf_agree = aggregate_scores(all_positive)
    _, conf_mixed = aggregate_scores(mixed)
    assert conf_agree > conf_mixed, "Agreement should yield higher confidence"
