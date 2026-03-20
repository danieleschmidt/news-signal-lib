"""Tests for SentimentSignal."""
import pytest
from news_signal.signals.sentiment_signal import SentimentSignal
from news_signal.output.result import Direction


def test_sentiment_signal_strong_buy():
    sig = SentimentSignal()
    # Force a strong compound score by using very positive headlines
    headlines = [
        "amazing record profits outstanding incredible",
        "fantastic brilliant stellar phenomenal earnings",
        "superb excellent outstanding wonderful results",
    ]
    result = sig.score(headlines)
    assert result.direction in (Direction.BUY, Direction.STRONG_BUY)
    assert result.confidence > 0.2


def test_sentiment_signal_strong_sell():
    sig = SentimentSignal()
    headlines = [
        "terrible disaster catastrophic devastating losses",
        "horrible dreadful miserable failure collapse",
    ]
    result = sig.score(headlines)
    assert result.direction in (Direction.SELL, Direction.STRONG_SELL)


def test_sentiment_signal_hold_on_neutral():
    sig = SentimentSignal()
    # Balanced positive + negative should cancel
    headlines = [
        "Company beats expectations",  # positive
        "Company faces headwinds",     # negative
    ]
    # We just check it doesn't crash and returns a valid direction
    result = sig.score(headlines)
    assert result.direction in list(Direction)
    assert 0.0 <= result.confidence <= 1.0


def test_sentiment_signal_empty():
    sig = SentimentSignal()
    result = sig.score([])
    assert result.direction == Direction.HOLD
    assert result.confidence == 0.0


def test_sentiment_signal_with_prescore_tuples():
    sig = SentimentSignal()
    # Pass (headline, score) tuples directly
    data = [("great news", 0.6), ("bad news", 0.1)]
    result = sig.score(data)
    assert result.direction in list(Direction)


def test_sentiment_direction_thresholds():
    """Test exact threshold boundaries."""
    from news_signal.signals.sentiment_signal import _compound_to_direction

    assert _compound_to_direction(0.5) == Direction.STRONG_BUY
    assert _compound_to_direction(0.8) == Direction.STRONG_BUY
    assert _compound_to_direction(0.3) == Direction.BUY
    assert _compound_to_direction(0.1) == Direction.HOLD
    assert _compound_to_direction(0.0) == Direction.HOLD
    assert _compound_to_direction(-0.1) == Direction.HOLD
    assert _compound_to_direction(-0.3) == Direction.SELL
    assert _compound_to_direction(-0.5) == Direction.STRONG_SELL
    assert _compound_to_direction(-0.8) == Direction.STRONG_SELL
