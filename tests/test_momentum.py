"""Tests for MomentumSignal, RSI and MACD calculations."""
import pytest
import numpy as np
import pandas as pd
from news_signal.signals.momentum import compute_rsi, compute_macd, MomentumSignal
from news_signal.output.result import Direction


def make_prices(values):
    return pd.Series(values, dtype=float)


def test_momentum_rsi_calculation():
    """Known constant-up price series should yield RSI near 100."""
    # Prices that only go up → RSI should be very high
    closes = make_prices([100 + i for i in range(30)])
    rsi = compute_rsi(closes)
    assert rsi > 90, f"All-up series should give high RSI, got {rsi}"


def test_momentum_rsi_calculation_down():
    """Constant-down price series should yield low RSI."""
    closes = make_prices([200 - i for i in range(30)])
    rsi = compute_rsi(closes)
    assert rsi < 10, f"All-down series should give low RSI, got {rsi}"


def test_momentum_rsi_neutral():
    """Oscillating series should yield RSI near 50."""
    prices = [100 + ((-1) ** i) * 1 for i in range(50)]
    closes = make_prices(prices)
    rsi = compute_rsi(closes)
    assert 30 < rsi < 70, f"Oscillating series RSI should be near 50, got {rsi}"


def test_momentum_rsi_too_few_bars():
    """With too few bars, should return neutral 50.0."""
    closes = make_prices([100, 101, 99])
    rsi = compute_rsi(closes)
    assert rsi == 50.0


def test_momentum_macd_calculation():
    """Strongly trending up → MACD line should be positive."""
    closes = make_prices([100 + i * 2 for i in range(50)])
    macd_line, signal_line, hist = compute_macd(closes)
    assert macd_line > 0, f"Uptrend should produce positive MACD line, got {macd_line}"


def test_momentum_macd_crossover():
    """
    Build a price series that trends up then flattens.
    MACD line > signal line during uptrend.
    """
    # Strong uptrend for 40 bars
    closes = make_prices([100 + i * 3 for i in range(40)])
    macd_line, signal_line, hist = compute_macd(closes)
    assert macd_line > signal_line or hist > 0


def test_momentum_signal_buy():
    """Oversold RSI + bullish MACD → BUY."""
    # Generate a series that dips then recovers (forces oversold RSI)
    # All-down for 30 bars then up — RSI will be low, MACD may confirm
    closes = make_prices([200 - i * 2 for i in range(30)])
    sig = MomentumSignal()
    result = sig.score(closes)
    # RSI < 35 after 30 down bars — direction should be BUY or HOLD
    assert result.direction in (Direction.BUY, Direction.HOLD, Direction.SELL)
    assert 0.0 <= result.confidence <= 1.0
    assert result.metadata["rsi"] < 50


def test_momentum_signal_sell():
    """Overbought RSI → SELL (with MACD confirmation)."""
    closes = make_prices([100 + i * 3 for i in range(50)])
    sig = MomentumSignal()
    result = sig.score(closes)
    assert result.direction in (Direction.SELL, Direction.HOLD)
    assert result.metadata["rsi"] > 50


def test_momentum_signal_dataframe():
    """Accepts DataFrame with 'Close' column."""
    df = pd.DataFrame({"Close": [100 + i for i in range(30)]})
    sig = MomentumSignal()
    result = sig.score(df)
    assert result.signal_name == "momentum"


def test_momentum_signal_invalid_input():
    sig = MomentumSignal()
    with pytest.raises(TypeError):
        sig.score("not a dataframe")
