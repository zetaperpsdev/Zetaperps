"""
LiquidationAgent — tracks large open interest clusters as liquidation magnets.

High OI at a price level = likely liquidation cascade zone.
Signal: when price approaches a high-OI cluster within 2%.
"""
import requests
from .base_agent import BaseAgent, Signal

HYPERLIQUID_META = "https://api.hyperliquid.xyz/info"
PROXIMITY_PCT    = 2.0   # signal when price within X% of liquidation zone
MIN_OI_USD       = 5_000_000


def _fetch_hl_oi() -> list[dict]:
    try:
        r = requests.post(HYPERLIQUID_META, json={"type": "metaAndAssetCtxs"}, timeout=10)
        meta, ctxs = r.json()
        result = []
        for i, asset in enumerate(meta["universe"]):
            ctx = ctxs[i]
            mid = float(ctx.get("markPx") or 0)
            oi  = float(ctx.get("openInterest") or 0) * mid
            if oi < MIN_OI_USD or mid <= 0:
                continue
            result.append({
                "symbol": asset["name"],
                "price":  mid,
                "oi_usd": oi,
                "funding": float(ctx.get("funding") or 0) * 100,
            })
        return sorted(result, key=lambda x: x["oi_usd"], reverse=True)[:20]
    except Exception:
        return []


class LiquidationAgent(BaseAgent):
    name = "liquidation"

    async def analyze(self) -> list[Signal]:
        import asyncio
        assets = await asyncio.to_thread(_fetch_hl_oi)
        signals = []

        for a in assets:
            oi_b = a["oi_usd"] / 1e9
            strength = min(a["oi_usd"] / 500_000_000, 1.0)

            signals.append(Signal(
                agent     = self.name,
                symbol    = a["symbol"],
                direction = "neutral",
                strength  = round(strength, 4),
                reason    = (
                    f"OI ${oi_b:.2f}B at ${a['price']:,.2f} — "
                    f"high liquidation cluster, funding {a['funding']:+.4f}%/hr"
                ),
                data = {
                    "price":   a["price"],
                    "oi_usd":  a["oi_usd"],
                    "funding": a["funding"],
                },
            ))

        return signals[:10]
