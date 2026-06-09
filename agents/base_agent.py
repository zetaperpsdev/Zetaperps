from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any
import logging
import time

log = logging.getLogger(__name__)


@dataclass
class Signal:
    agent:      str
    symbol:     str
    direction:  str          # "long" | "short" | "neutral"
    strength:   float        # 0.0 – 1.0
    reason:     str
    data:       dict = field(default_factory=dict)
    ts:         float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "agent":     self.agent,
            "symbol":    self.symbol,
            "direction": self.direction,
            "strength":  round(self.strength, 4),
            "reason":    self.reason,
            "data":      self.data,
            "ts":        self.ts,
        }


class BaseAgent(ABC):
    name: str = "base"

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.log = logging.getLogger(f"zetaperps.{self.name}")

    @abstractmethod
    async def analyze(self) -> list[Signal]:
        """Run analysis and return signals."""

    async def run(self) -> list[Signal]:
        try:
            signals = await self.analyze()
            self.log.info("%s produced %d signal(s)", self.name, len(signals))
            return signals
        except Exception as e:
            self.log.error("%s error: %s", self.name, e)
            return []
