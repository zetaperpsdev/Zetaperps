from core.data_feed import MarketSnapshot, hyperliquid_snapshot, dydx_snapshot


def test_snapshot_fields():
    s = MarketSnapshot(
        symbol="BTC", exchange="Hyperliquid",
        price=97000, funding=0.0082,
        oi_usd=1_800_000_000, vol24h=4_000_000_000, chg24h=1.2,
    )
    assert s.symbol == "BTC"
    assert s.price > 0


def test_hyperliquid_snapshot_structure():
    snaps = hyperliquid_snapshot()
    assert isinstance(snaps, list)
    for s in snaps:
        assert hasattr(s, "symbol")
        assert hasattr(s, "price")
        assert hasattr(s, "funding")
        assert hasattr(s, "oi_usd")
        assert s.exchange == "Hyperliquid"


def test_dydx_snapshot_structure():
    snaps = dydx_snapshot()
    assert isinstance(snaps, list)
    for s in snaps:
        assert s.exchange == "dYdX"
