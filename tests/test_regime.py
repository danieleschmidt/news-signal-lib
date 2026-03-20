"""Tests for RegimeSignal."""
import pytest
from news_signal.signals.regime import RegimeSignal, VIX_BULL_THRESHOLD, VIX_BEAR_THRESHOLD
from news_signal.output.result import Direction, Regime


def test_regime_bull_at_low_vix():
    sig = RegimeSignal()
    result = sig.score(10.0)  # VIX 10 → BULL
    assert result.direction == Direction.BUY
    assert result.metadata["regime"] == Regime.BULL.value
    assert result.metadata["position_multiplier"] == 1.0


def test_regime_neutral():
    sig = RegimeSignal()
    result = sig.score(20.0)  # VIX 20 → NEUTRAL
    assert result.direction == Direction.HOLD
    assert result.metadata["regime"] == Regime.NEUTRAL.value


def test_regime_bear_at_high_vix():
    sig = RegimeSignal()
    result = sig.score(35.0)  # VIX 35 → BEAR
    assert result.direction == Direction.SELL
    assert result.metadata["regime"] == Regime.BEAR.value


def test_regime_bear_multiplier():
    """BEAR regime should halve position sizes."""
    sig = RegimeSignal()
    result = sig.score(30.0)  # VIX 30 → BEAR
    assert result.metadata["position_multiplier"] == 0.5, (
        f"Expected 0.5 multiplier in BEAR regime, got {result.metadata['position_multiplier']}"
    )


def test_regime_bull_multiplier_is_full():
    sig = RegimeSignal()
    result = sig.score(12.0)
    assert result.metadata["position_multiplier"] == 1.0


def test_regime_vix_boundary_bull():
    sig = RegimeSignal()
    # Exactly at threshold — just below = BULL
    result = sig.score(VIX_BULL_THRESHOLD - 0.01)
    assert result.metadata["regime"] == Regime.BULL.value


def test_regime_fallback_on_none():
    """Should return HOLD with low confidence when VIX unavailable."""
    sig = RegimeSignal()
    result = sig.score(None)
    assert result.direction == Direction.HOLD
    assert result.confidence <= 0.15
    assert result.metadata.get("fallback") is True
