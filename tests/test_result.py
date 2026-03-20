"""Tests for result dataclasses."""
import json
import pytest
from news_signal.output.result import SignalResult, PipelineResult, Direction, Regime


def test_signal_result_to_dict():
    r = SignalResult("test", Direction.BUY, 0.75, 0.3)
    d = r.to_dict()
    assert d["direction"] == "BUY"
    assert d["signal_name"] == "test"
    assert d["confidence"] == 0.75


def test_signal_result_json_roundtrip():
    r = SignalResult("test", Direction.STRONG_SELL, 0.9, -0.8, {"key": "value"})
    j = r.to_json()
    r2 = SignalResult.from_json(j)
    assert r2.direction == r.direction
    assert r2.confidence == r.confidence
    assert r2.metadata["key"] == "value"


def test_pipeline_result_json_roundtrip():
    signals = [
        SignalResult("momentum", Direction.BUY, 0.7, 30.0),
        SignalResult("sentiment", Direction.STRONG_BUY, 0.9, 0.6),
    ]
    pr = PipelineResult(
        symbol="AAPL",
        direction=Direction.BUY,
        confidence=0.8,
        regime=Regime.BULL,
        position_multiplier=1.0,
        signals=signals,
    )
    j = pr.to_json()
    pr2 = PipelineResult.from_json(j)
    assert pr2.symbol == "AAPL"
    assert pr2.regime == Regime.BULL
    assert len(pr2.signals) == 2
    assert pr2.signals[0].signal_name == "momentum"


def test_direction_enum_values():
    assert Direction.STRONG_BUY.value == "STRONG_BUY"
    assert Direction.STRONG_SELL.value == "STRONG_SELL"
    assert Direction.HOLD.value == "HOLD"
