"""
Orchestrator — runs all agents concurrently, aggregates signals, dispatches alerts.
"""
import asyncio
import logging
from typing import Callable, Awaitable
from .base_agent import Signal
from .funding_agent import FundingAgent
from .momentum_agent import MomentumAgent
from .liquidation_agent import LiquidationAgent

log = logging.getLogger("zetaperps.orchestrator")

AlertCallback = Callable[[list[Signal]], Awaitable[None]]


class Orchestrator:
    def __init__(self, config: dict | None = None):
        self.config  = config or {}
        self.agents  = [
            FundingAgent(config),
            MomentumAgent(config),
            LiquidationAgent(config),
        ]
        self._callbacks: list[AlertCallback] = []

    def on_signals(self, cb: AlertCallback) -> None:
        self._callbacks.append(cb)

    async def run_once(self) -> list[Signal]:
        results = await asyncio.gather(*[a.run() for a in self.agents])
        all_signals: list[Signal] = []
        for batch in results:
            all_signals.extend(batch)

        all_signals.sort(key=lambda s: s.strength, reverse=True)
        log.info("Orchestrator: %d total signals", len(all_signals))

        if all_signals and self._callbacks:
            await asyncio.gather(*[cb(all_signals) for cb in self._callbacks])

        return all_signals

    async def run_loop(self, interval: int = 60) -> None:
        log.info("Orchestrator loop started (interval=%ds)", interval)
        while True:
            await self.run_once()
            await asyncio.sleep(interval)
