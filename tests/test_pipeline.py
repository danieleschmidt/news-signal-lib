"""Tests for SignalPipeline end-to-end."""
import json
import pytest
import pandas as pd
from news_signal.pipeline import SignalPipeline
from news_signal.data.news_source import MockNewsSource
from news_signal.output.result import Direction, PipelineResult, Regime


def make_synthetic_prices(n=60, trend="up"):
    """Generate a synthetic price DataFrame."""
    import numpy as np
    if trend == "up":
        closes = [100 + i * 1.5 for i in range(n)]
    elif trend == "down":
        closes = [200 - i * 1.5 for i in range(n)]
    else:
        closes = [100 + (i % 5) - 2 for i in range(n)]
    return pd.DataFrame({"Close": closes, "Open": closes, "High": closes, "Low": closes, "Volume": [1e6] * n})


def test_pipeline_runs_end_to_end():
    """MockNewsSource + synthetic prices → PipelineResult."""
    news = MockNewsSource(bias=0.5, seed=42)
    pipeline = SignalPipeline(
        signals=["sentiment", "momentum", "confluence"],
        news_source=news,
    )
    prices = make_synthetic_prices(60, trend="up")
    result = pipeline.run("AAPL", prices=prices, vix=18.0)

    assert isinstance(result, PipelineResult)
    assert result.symbol == "AAPL"
    assert result.direction in list(Direction)
    assert 0.0 <= result.confidence <= 1.0
    assert len(result.signals) >= 2


def test_pipeline_with_regime():
    news = MockNewsSource(seed=1)
    pipeline = SignalPipeline(signals=["sentiment", "regime"], news_source=news)
    prices = make_synthetic_prices(60)
    result = pipeline.run("TSLA", prices=prices, vix=30.0)

    assert result.regime == Regime.BEAR
    assert result.position_multiplier == 0.5


def test_pipeline_bull_regime():
    news = MockNewsSource(seed=2)
    pipeline = SignalPipeline(signals=["sentiment", "regime"], news_source=news)
    prices = make_synthetic_prices(60)
    result = pipeline.run("MSFT", prices=prices, vix=12.0)

    assert result.regime == Regime.BULL
    assert result.position_multiplier == 1.0


def test_signal_result_serialization():
    """PipelineResult → JSON roundtrip."""
    news = MockNewsSource(seed=99)
    pipeline = SignalPipeline(
        signals=["sentiment", "momentum"],
        news_source=news,
    )
    prices = make_synthetic_prices(60)
    result = pipeline.run("GOOG", prices=prices, vix=18.0)

    # Serialize to JSON
    json_str = result.to_json()
    assert isinstance(json_str, str)

    # Deserialize
    restored = PipelineResult.from_json(json_str)
    assert restored.symbol == result.symbol
    assert restored.direction == result.direction
    assert len(restored.signals) == len(result.signals)
    assert restored.signals[0].signal_name == result.signals[0].signal_name


def test_pipeline_custom_signal():
    """Custom signal that always returns HOLD should be composable."""
    from news_signal.signals.base import Signal
    from news_signal.output.result import SignalResult

    class AlwaysHold(Signal):
        name = "always_hold"
        def score(self, data):
            return SignalResult("always_hold", Direction.HOLD, 1.0, 0.0)

    news = MockNewsSource(seed=5)
    pipeline = SignalPipeline(signals=[AlwaysHold()], news_source=news)
    prices = make_synthetic_prices(60)
    result = pipeline.run("TEST", prices=prices)
    assert result.direction == Direction.HOLD
