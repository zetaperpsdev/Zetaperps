from fastapi import APIRouter
from core.data_feed import all_snapshots

router = APIRouter()


@router.get("/status")
def agent_status():
    return {
        "agents": [
            {"name": "funding",     "description": "Cross-exchange funding rate arbitrage"},
            {"name": "momentum",    "description": "Solana DEX price momentum detector"},
            {"name": "liquidation", "description": "High OI liquidation cluster tracker"},
        ]
    }


@router.get("/markets")
async def market_data():
    """Raw market snapshots from all supported exchanges."""
    import asyncio
    snapshots = await asyncio.to_thread(all_snapshots)
    return {
        "count": len(snapshots),
        "markets": [
            {
                "symbol":   s.symbol,
                "exchange": s.exchange,
                "price":    s.price,
                "funding":  s.funding,
                "oi_usd":   s.oi_usd,
                "vol24h":   s.vol24h,
                "chg24h":   s.chg24h,
            }
            for s in snapshots
        ],
    }
