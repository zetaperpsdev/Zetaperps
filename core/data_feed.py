"""Unified data feed — normalizes data from all supported exchanges."""
import requests
from dataclasses import dataclass


@dataclass
class MarketSnapshot:
    symbol:   str
    exchange: str
    price:    float
    funding:  float   # hourly %
    oi_usd:   float
    vol24h:   float
    chg24h:   float


def hyperliquid_snapshot() -> list[MarketSnapshot]:
    try:
        r = requests.post(
            "https://api.hyperliquid.xyz/info",
            json={"type": "metaAndAssetCtxs"},
            timeout=10,
        )
        meta, ctxs = r.json()
        out = []
        for i, a in enumerate(meta["universe"]):
            ctx  = ctxs[i]
            mid  = float(ctx.get("markPx") or 0)
            prev = float(ctx.get("prevDayPx") or mid or 1)
            chg  = ((mid - prev) / prev * 100) if prev else 0
            out.append(MarketSnapshot(
                symbol   = a["name"],
                exchange = "Hyperliquid",
                price    = mid,
                funding  = float(ctx.get("funding") or 0) * 100,
                oi_usd   = float(ctx.get("openInterest") or 0) * mid,
                vol24h   = float(ctx.get("dayNtlVlm") or 0),
                chg24h   = round(chg, 4),
            ))
        return out
    except Exception:
        return []


def dydx_snapshot() -> list[MarketSnapshot]:
    try:
        r = requests.get(
            "https://indexer.dydx.trade/v4/perpetualMarkets",
            timeout=10,
        )
        out = []
        for sym, m in r.json().get("markets", {}).items():
            price = float(m.get("oraclePrice") or 0)
            out.append(MarketSnapshot(
                symbol   = sym.replace("-USD", ""),
                exchange = "dYdX",
                price    = price,
                funding  = float(m.get("nextFundingRate") or 0) * 100,
                oi_usd   = float(m.get("openInterest") or 0) * price,
                vol24h   = float(m.get("volume24H") or 0),
                chg24h   = float(m.get("priceChange24H") or 0),
            ))
        return out
    except Exception:
        return []


def all_snapshots() -> list[MarketSnapshot]:
    hl = hyperliquid_snapshot()
    dy = dydx_snapshot()
    return hl + dy
