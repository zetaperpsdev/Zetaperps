"""
FundingAgent — detects cross-exchange funding rate arbitrage opportunities.

Sources: Hyperliquid, dYdX public APIs (no key required).
Signal: when spread between two exchanges exceeds threshold.
"""
import asyncio
import requests
from .base_agent import BaseAgent, Signal

HYPERLIQUID_META = "https://api.hyperliquid.xyz/info"
DYDX_MARKETS     = "https://indexer.dydx.trade/v4/perpetualMarkets"

SPREAD_THRESHOLD = 0.02   # % per hour — arb opportunity above this


def _hl_funding() -> dict[str, float]:
    """Fetch Hyperliquid hourly funding rates. Returns {symbol: rate_%}"""
    try:
        r = requests.post(HYPERLIQUID_META, json={"type": "metaAndAssetCtxs"}, timeout=10)
        meta, ctxs = r.json()
        return {
            a["name"]: round(float(ctxs[i].get("funding", 0)) * 100, 6)
            for i, a in enumerate(meta["universe"])
        }
    except Exception:
        return {}


def _dydx_funding() -> dict[str, float]:
    """Fetch dYdX hourly funding rates. Returns {symbol: rate_%}"""
    try:
        r = requests.get(DYDX_MARKETS, timeout=10)
        markets = r.json().get("markets", {})
        return {
            k.replace("-USD", ""): round(float(v.get("nextFundingRate", 0)) * 100, 6)
            for k, v in markets.items()
        }
    except Exception:
        return {}


class FundingAgent(BaseAgent):
    name = "funding"

    async def analyze(self) -> list[Signal]:
        hl, dy = await asyncio.gather(
            asyncio.to_thread(_hl_funding),
            asyncio.to_thread(_dydx_funding),
        )

        signals: list[Signal] = []
        common = set(hl) & set(dy)

        for sym in common:
            spread = abs(hl[sym] - dy[sym])
            if spread < SPREAD_THRESHOLD:
                continue

            long_ex  = "Hyperliquid" if hl[sym] < dy[sym] else "dYdX"
            short_ex = "dYdX"        if hl[sym] < dy[sym] else "Hyperliquid"
            direction = "long" if hl[sym] < 0 and dy[sym] < 0 else "neutral"

            signals.append(Signal(
                agent     = self.name,
                symbol    = sym,
                direction = direction,
                strength  = min(spread / 0.10, 1.0),
                reason    = (
                    f"Funding spread {spread:.4f}%/hr — "
                    f"long {long_ex} ({hl[sym]:+.4f}%) / "
                    f"short {short_ex} ({dy[sym]:+.4f}%)"
                ),
                data = {
                    "hl_rate":  hl[sym],
                    "dy_rate":  dy[sym],
                    "spread":   spread,
                    "long_ex":  long_ex,
                    "short_ex": short_ex,
                },
            ))

        signals.sort(key=lambda s: s.strength, reverse=True)
        return signals[:10]
