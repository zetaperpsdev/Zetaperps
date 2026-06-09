from fastapi import APIRouter, Query
from agents import Orchestrator, FundingAgent, MomentumAgent, LiquidationAgent

router = APIRouter()


@router.get("/")
async def get_all_signals(
    min_strength: float = Query(0.0, ge=0.0, le=1.0),
    direction: str | None = Query(None, pattern="^(long|short|neutral)$"),
    limit: int = Query(20, ge=1, le=100),
):
    """Run all agents and return aggregated signals."""
    orc = Orchestrator()
    signals = await orc.run_once()
    if direction:
        signals = [s for s in signals if s.direction == direction]
    signals = [s for s in signals if s.strength >= min_strength]
    return {"count": len(signals[:limit]), "signals": [s.to_dict() for s in signals[:limit]]}


@router.get("/funding")
async def get_funding_signals():
    """Funding rate arb signals only."""
    agent = FundingAgent()
    signals = await agent.run()
    return {"count": len(signals), "signals": [s.to_dict() for s in signals]}


@router.get("/momentum")
async def get_momentum_signals():
    """Price momentum signals only."""
    agent = MomentumAgent()
    signals = await agent.run()
    return {"count": len(signals), "signals": [s.to_dict() for s in signals]}


@router.get("/liquidation")
async def get_liquidation_signals():
    """Liquidation cluster signals only."""
    agent = LiquidationAgent()
    signals = await agent.run()
    return {"count": len(signals), "signals": [s.to_dict() for s in signals]}
