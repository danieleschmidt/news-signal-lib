"""Tests for ConfluenceSignal."""
import pytest
from news_signal.signals.confluence import ConfluenceSignal
from news_signal.output.result import Direction, SignalResult


def make_result(name, direction, confidence=0.8, value=0.5):
    return SignalResult(
        signal_name=name,
        direction=direction,
        confidence=confidence,
        value=value,
    )


def test_confluence_requires_agreement():
    """BUY should only fire if ≥ 2 signals agree."""
    sig = ConfluenceSignal(min_agreement=2)
    # Only 1 BUY signal — should be HOLD
    results = [
        make_result("s1", Direction.BUY),
        make_result("s2", Direction.HOLD),
        make_result("s3", Direction.SELL),
    ]
    result = sig.score(results)
    assert result.direction == Direction.HOLD


def test_confluence_buy_with_agreement():
    sig = ConfluenceSignal(min_agreement=2)
    results = [
        make_result("s1", Direction.BUY),
        make_result("s2", Direction.BUY),
        make_result("s3", Direction.HOLD),
    ]
    result = sig.score(results)
    assert result.direction in (Direction.BUY, Direction.STRONG_BUY)


def test_confluence_strong_buy_all_agree():
    sig = ConfluenceSignal(min_agreement=2)
    results = [
        make_result("s1", Direction.BUY),
        make_result("s2", Direction.STRONG_BUY),
        make_result("s3", Direction.BUY),
    ]
    result = sig.score(results)
    assert result.direction == Direction.STRONG_BUY


def test_confluence_hold_on_disagreement():
    sig = ConfluenceSignal(min_agreement=2)
    results = [
        make_result("s1", Direction.BUY),
        make_result("s2", Direction.SELL),
        make_result("s3", Direction.HOLD),
    ]
    result = sig.score(results)
    assert result.direction == Direction.HOLD


def test_confluence_sell():
    sig = ConfluenceSignal(min_agreement=2)
    results = [
        make_result("s1", Direction.SELL),
        make_result("s2", Direction.STRONG_SELL),
    ]
    result = sig.score(results)
    assert result.direction in (Direction.SELL, Direction.STRONG_SELL)


def test_confluence_confidence_fraction():
    sig = ConfluenceSignal(min_agreement=2)
    # 3 BUY out of 4 signals → fraction = 0.75
    results = [
        make_result("s1", Direction.BUY),
        make_result("s2", Direction.BUY),
        make_result("s3", Direction.BUY),
        make_result("s4", Direction.HOLD),
    ]
    result = sig.score(results)
    assert result.direction == Direction.BUY
    assert result.confidence == pytest.approx(0.75, abs=0.01)


def test_confluence_empty():
    sig = ConfluenceSignal()
    result = sig.score([])
    assert result.direction == Direction.HOLD
    assert result.confidence == 0.0
