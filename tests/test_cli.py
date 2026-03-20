"""Tests for CLI."""
import sys
import pytest
from unittest.mock import patch
import pandas as pd


def make_synthetic_prices(n=60):
    closes = [100 + i for i in range(n)]
    return pd.DataFrame({"Close": closes, "Open": closes, "High": closes, "Low": closes, "Volume": [1e6] * n})


def test_cli_score_exits_0(monkeypatch):
    """CLI invocation exits 0."""
    from news_signal import cli
    from news_signal import data

    # Patch fetcher to avoid network call
    monkeypatch.setattr("news_signal.pipeline.fetch_prices", lambda *a, **kw: make_synthetic_prices())

    args = ["score", "--symbol", "AAPL", "--signals", "sentiment,momentum", "--vix", "18.0"]
    rc = cli.main(args)
    assert rc == 0


def test_cli_score_json_format(monkeypatch, capsys):
    from news_signal import cli

    monkeypatch.setattr("news_signal.pipeline.fetch_prices", lambda *a, **kw: make_synthetic_prices())

    args = ["score", "--symbol", "TSLA", "--signals", "sentiment,momentum", "--vix", "20.0", "--format", "json"]
    rc = cli.main(args)
    assert rc == 0
    captured = capsys.readouterr()
    import json
    data = json.loads(captured.out)
    assert "symbol" in data
    assert data["symbol"] == "TSLA"


def test_cli_no_command_exits_1():
    from news_signal import cli
    rc = cli.main([])
    assert rc == 1


def test_cli_markdown_format(monkeypatch, capsys):
    from news_signal import cli

    monkeypatch.setattr("news_signal.pipeline.fetch_prices", lambda *a, **kw: make_synthetic_prices())

    args = ["score", "--symbol", "MSFT", "--signals", "sentiment", "--vix", "15.0", "--format", "markdown"]
    rc = cli.main(args)
    assert rc == 0
    captured = capsys.readouterr()
    assert "MSFT" in captured.out
