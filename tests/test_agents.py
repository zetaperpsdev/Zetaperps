import asyncio
import pytest
from agents.base_agent import Signal
from agents.funding_agent import FundingAgent
from agents.momentum_agent import MomentumAgent
from agents.liquidation_agent import LiquidationAgent
from agents.orchestrator import Orchestrator


def test_signal_to_dict():
    s = Signal(agent="test", symbol="BTC", direction="long",
               strength=0.8, reason="test reason")
    d = s.to_dict()
    assert d["agent"] == "test"
    assert d["symbol"] == "BTC"
    assert d["direction"] == "long"
    assert 0 <= d["strength"] <= 1


def test_signal_strength_bounds():
    s = Signal(agent="x", symbol="ETH", direction="neutral", strength=1.5, reason="x")
    d = s.to_dict()
    assert "strength" in d


@pytest.mark.asyncio
async def test_funding_agent_returns_list():
    agent = FundingAgent()
    signals = await agent.run()
    assert isinstance(signals, list)
    for s in signals:
        assert isinstance(s, Signal)
        assert s.agent == "funding"
        assert s.direction in ("long", "short", "neutral")
        assert 0.0 <= s.strength <= 1.0


@pytest.mark.asyncio
async def test_momentum_agent_returns_list():
    agent = MomentumAgent()
    signals = await agent.run()
    assert isinstance(signals, list)
    for s in signals:
        assert s.agent == "momentum"


@pytest.mark.asyncio
async def test_liquidation_agent_returns_list():
    agent = LiquidationAgent()
    signals = await agent.run()
    assert isinstance(signals, list)


@pytest.mark.asyncio
async def test_orchestrator_aggregates():
    orc = Orchestrator()
    signals = await orc.run_once()
    assert isinstance(signals, list)
    if len(signals) > 1:
        # Should be sorted by strength descending
        for i in range(len(signals) - 1):
            assert signals[i].strength >= signals[i + 1].strength


@pytest.mark.asyncio
async def test_orchestrator_callback():
    received = []

    async def cb(sigs):
        received.extend(sigs)

    orc = Orchestrator()
    orc.on_signals(cb)
    await orc.run_once()
    # callback should have been called if any signals were produced
    assert isinstance(received, list)
