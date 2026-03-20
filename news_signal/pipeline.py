"""SignalPipeline: compose signals, run on a symbol, return unified PipelineResult."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Union

import pandas as pd

from .output.result import Direction, PipelineResult, Regime, SignalResult
from .signals.base import Signal
from .signals.confluence import ConfluenceSignal
from .signals.momentum import MomentumSignal
from .signals.regime import RegimeSignal
from .signals.sentiment_signal import SentimentSignal
from .data.news_source import NewsSource, MockNewsSource
from .data.fetcher import fetch_prices
from .sentiment.vader import score_headlines


_BUY_DIRS = {Direction.BUY, Direction.STRONG_BUY}
_SELL_DIRS = {Direction.SELL, Direction.STRONG_SELL}


class SignalPipeline:
    """
    Compose multiple signals and run them against a symbol.

    Parameters
    ----------
    signals : list of Signal names or instances
        Supported string names: "sentiment", "momentum", "regime", "confluence"
        Pass instances for custom signals.
    news_source : NewsSource
        News provider (default: MockNewsSource).
    min_confluence : int
        Minimum signals that must agree for BUY/SELL output (used by ConfluenceSignal).
    """

    _SIGNAL_ALIASES = {
        "sentiment": SentimentSignal,
        "momentum": MomentumSignal,
        "regime": RegimeSignal,
        "confluence": ConfluenceSignal,
    }

    def __init__(
        self,
        signals: Optional[List[Union[str, Signal]]] = None,
        news_source: Optional[NewsSource] = None,
        min_confluence: int = 2,
    ) -> None:
        if signals is None:
            signals = ["sentiment", "momentum", "regime", "confluence"]

        self._signals: List[Signal] = []
        for s in signals:
            if isinstance(s, str):
                cls = self._SIGNAL_ALIASES.get(s)
                if cls is None:
                    raise ValueError(f"Unknown signal name: {s!r}")
                if s == "confluence":
                    self._signals.append(ConfluenceSignal(min_agreement=min_confluence))
                else:
                    self._signals.append(cls())
            else:
                self._signals.append(s)

        self.news_source = news_source or MockNewsSource()

    def run(
        self,
        symbol: str,
        prices: Optional[pd.DataFrame] = None,
        headlines: Optional[List[Any]] = None,
        vix: Optional[float] = None,
    ) -> PipelineResult:
        """
        Run all signals for *symbol* and aggregate results.

        Parameters
        ----------
        symbol    : Ticker symbol
        prices    : Optional pre-fetched price DataFrame (avoids network call)
        headlines : Optional pre-fetched headline list (avoids network call)
        vix       : Optional pre-fetched VIX value (avoids network call)
        """
        results: List[SignalResult] = []
        regime_result: Optional[SignalResult] = None
        confluence_signal: Optional[ConfluenceSignal] = None
        non_confluence: List[Signal] = []

        for sig in self._signals:
            if isinstance(sig, ConfluenceSignal):
                confluence_signal = sig
            else:
                non_confluence.append(sig)

        # Run non-confluence signals
        for sig in non_confluence:
            try:
                if isinstance(sig, SentimentSignal):
                    heads = headlines or self.news_source.fetch(symbol)
                    # heads may be (headline, datetime) tuples — extract strings
                    if heads and isinstance(heads[0], tuple):
                        head_strings = [h for h, _ in heads]
                    else:
                        head_strings = heads
                    result = sig.score(head_strings)
                elif isinstance(sig, MomentumSignal):
                    df = prices if prices is not None else fetch_prices(symbol)
                    result = sig.score(df)
                elif isinstance(sig, RegimeSignal):
                    # If vix is None (not provided), pass sentinel to trigger live fetch
                    from .signals.regime import _FETCH_LIVE
                    result = sig.score(_FETCH_LIVE if vix is None else vix)
                    regime_result = result
                else:
                    # Custom signal — pass prices by default
                    df = prices if prices is not None else fetch_prices(symbol)
                    result = sig.score(df)
                results.append(result)
            except Exception as exc:
                # Graceful degradation: log and skip
                results.append(SignalResult(
                    signal_name=sig.name,
                    direction=Direction.HOLD,
                    confidence=0.0,
                    value=0.0,
                    metadata={"error": str(exc)},
                ))

        # Run confluence over other results
        if confluence_signal is not None:
            conf_result = confluence_signal.score(results)
            results.append(conf_result)
            final_direction = conf_result.direction
            final_confidence = conf_result.confidence
        else:
            # Simple majority vote
            final_direction, final_confidence = _majority_vote(results)

        # Determine regime and position multiplier
        regime: Optional[Regime] = None
        position_multiplier = 1.0
        if regime_result is not None:
            regime_str = regime_result.metadata.get("regime")
            if regime_str:
                regime = Regime(regime_str)
            position_multiplier = regime_result.metadata.get("position_multiplier", 1.0)

        return PipelineResult(
            symbol=symbol,
            direction=final_direction,
            confidence=round(final_confidence, 4),
            regime=regime,
            position_multiplier=position_multiplier,
            signals=results,
        )


def _majority_vote(results: List[SignalResult]):
    """Simple majority vote over signal directions."""
    if not results:
        return Direction.HOLD, 0.0

    buy_count = sum(1 for r in results if r.direction in _BUY_DIRS)
    sell_count = sum(1 for r in results if r.direction in _SELL_DIRS)
    n = len(results)

    if buy_count > sell_count and buy_count >= 1:
        return Direction.BUY, buy_count / n
    elif sell_count > buy_count and sell_count >= 1:
        return Direction.SELL, sell_count / n
    else:
        return Direction.HOLD, 1.0 - max(buy_count, sell_count) / n
