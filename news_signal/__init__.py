"""
news-signal-lib: Reusable News Sentiment and Trading Signal Library
"""
from .pipeline import SignalPipeline
from .output.result import SignalResult, PipelineResult, Direction, Regime
from .signals.base import Signal
from .data.news_source import NewsSource, MockNewsSource

__version__ = "0.1.0"

__all__ = [
    "SignalPipeline",
    "SignalResult",
    "PipelineResult",
    "Direction",
    "Regime",
    "Signal",
    "NewsSource",
    "MockNewsSource",
    "__version__",
]
