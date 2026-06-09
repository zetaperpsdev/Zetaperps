"""
MomentumAgent — detects strong price momentum on Solana DEX tokens.

Uses DexScreener data: volume surge, buy/sell ratio, price change velocity.
"""
import requests
from .base_agent import BaseAgent, Signal

DEXSCREENER_TRENDING = "https://api.dexscreener.com/token-boosts/top/v1"
DEXSCREENER_SEARCH   = "https://api.dexscreener.com/latest/dex/search?q=solana"

VOL_SURGE_THRESHOLD  = 3.0    # vol5m must be 3x average
BUY_RATIO_THRESHOLD  = 0.65   # buys / (buys + sells) > 65%
MIN_LIQUIDITY        = 10_000


def _fetch_solana_tokens() -> list[dict]:
    try:
        r = requests.get(
            "https://api.dexscreener.com/latest/dex/search?q=SOL",
            timeout=12,
        )
        pairs = r.json().get("pairs", [])
        return [p for p in pairs if p.get("chainId") == "solana"][:60]
    except Exception:
        return []


def _buy_ratio(txns: dict, window: str) -> float:
    w = txns.get(window, {})
    b, s = w.get("buys", 0), w.get("sells", 0)
    total = b + s
    return b / total if total > 0 else 0.5


def _parse_token(pair: dict) -> Signal | None:
    liq  = float(pair.get("liquidity", {}).get("usd", 0) or 0)
    if liq < MIN_LIQUIDITY:
        return None

    sym    = pair.get("baseToken", {}).get("symbol", "?")
    price  = float(pair.get("priceUsd") or 0)
    chg1h  = float((pair.get("priceChange") or {}).get("h1", 0) or 0)
    chg24  = float((pair.get("priceChange") or {}).get("h24", 0) or 0)
    txns   = pair.get("txns", {})
    br5m   = _buy_ratio(txns, "m5")
    br1h   = _buy_ratio(txns, "h1")

    if chg1h < 5 and br1h < BUY_RATIO_THRESHOLD:
        return None

    strength = min((abs(chg1h) / 20) * 0.5 + (br1h - 0.5) * 2 * 0.5, 1.0)
    direction = "long" if chg1h > 0 and br1h > 0.55 else \
                "short" if chg1h < -5 and br1h < 0.45 else "neutral"

    return Signal(
        agent     = "momentum",
        symbol    = sym,
        direction = direction,
        strength  = round(strength, 4),
        reason    = (
            f"1h change {chg1h:+.1f}%, buy ratio {br1h:.0%} (1h) / {br5m:.0%} (5m)"
        ),
        data = {
            "price":   price,
            "chg1h":   chg1h,
            "chg24h":  chg24,
            "buy_ratio_1h": br1h,
            "buy_ratio_5m": br5m,
            "liquidity":    liq,
            "pair_url":     pair.get("url", ""),
        },
    )


class MomentumAgent(BaseAgent):
    name = "momentum"

    async def analyze(self) -> list[Signal]:
        import asyncio
        pairs = await asyncio.to_thread(_fetch_solana_tokens)
        signals = [s for p in pairs if (s := _parse_token(p)) is not None]
        signals.sort(key=lambda s: s.strength, reverse=True)
        return signals[:10]
