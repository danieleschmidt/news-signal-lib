"""Format PipelineResult / SignalResult as dict, JSON, or markdown."""
from __future__ import annotations

import json
from typing import Union

from .result import PipelineResult, SignalResult


def to_dict(result: Union[PipelineResult, SignalResult]) -> dict:
    return result.to_dict()


def to_json(result: Union[PipelineResult, SignalResult], indent: int = 2) -> str:
    return json.dumps(result.to_dict(), indent=indent)


def to_markdown(result: PipelineResult) -> str:
    lines = [
        f"# Signal Report: {result.symbol}",
        "",
        f"**Direction:** {result.direction.value}  ",
        f"**Confidence:** {result.confidence:.1%}  ",
        f"**Regime:** {result.regime.value if result.regime else 'N/A'}  ",
        f"**Position Multiplier:** {result.position_multiplier:.2f}  ",
        "",
        "## Individual Signals",
        "",
    ]
    for s in result.signals:
        lines.append(f"### {s.signal_name}")
        lines.append(f"- Direction: {s.direction.value}")
        lines.append(f"- Confidence: {s.confidence:.1%}")
        lines.append(f"- Value: {s.value:.4f}")
        if s.metadata:
            for k, v in s.metadata.items():
                lines.append(f"- {k}: {v}")
        lines.append("")
    return "\n".join(lines)
