"""SignalResult and PipelineResult dataclasses."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional


class Direction(str, Enum):
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"


class Regime(str, Enum):
    BULL = "BULL"
    NEUTRAL = "NEUTRAL"
    BEAR = "BEAR"


@dataclass
class SignalResult:
    """Result from a single signal."""
    signal_name: str
    direction: Direction
    confidence: float  # 0.0 – 1.0
    value: float  # raw numeric value (e.g. RSI, compound score)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["direction"] = self.direction.value
        return d

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SignalResult":
        d = dict(d)
        d["direction"] = Direction(d["direction"])
        return cls(**d)

    @classmethod
    def from_json(cls, s: str) -> "SignalResult":
        return cls.from_dict(json.loads(s))


@dataclass
class PipelineResult:
    """Aggregated result from a full signal pipeline run."""
    symbol: str
    direction: Direction
    confidence: float
    regime: Optional[Regime]
    position_multiplier: float  # 1.0 normally, 0.5 in BEAR regime
    signals: List[SignalResult] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "symbol": self.symbol,
            "direction": self.direction.value,
            "confidence": self.confidence,
            "regime": self.regime.value if self.regime else None,
            "position_multiplier": self.position_multiplier,
            "signals": [s.to_dict() for s in self.signals],
            "metadata": self.metadata,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "PipelineResult":
        d = dict(d)
        d["direction"] = Direction(d["direction"])
        d["regime"] = Regime(d["regime"]) if d.get("regime") else None
        d["signals"] = [SignalResult.from_dict(s) for s in d.get("signals", [])]
        return cls(**d)

    @classmethod
    def from_json(cls, s: str) -> "PipelineResult":
        return cls.from_dict(json.loads(s))
