from __future__ import annotations

from cwt_agent.models import TraderProfile


def get_polymarket_traders() -> list[TraderProfile]:
    # Seed data that can be replaced with live extraction later.
    return [
        TraderProfile(
            source="polymarket",
            wallet_id="0xA91...2f3",
            niches=["Politics", "Macro"],
            total_trades=124,
            win_rate=0.63,
            avg_roi=0.19,
            recency_score=0.82,
        ),
        TraderProfile(
            source="polymarket",
            wallet_id="0xB72...aa1",
            niches=["NBA", "Sports"],
            total_trades=95,
            win_rate=0.67,
            avg_roi=0.14,
            recency_score=0.75,
        ),
    ]


def get_kalshi_traders() -> list[TraderProfile]:
    return [
        TraderProfile(
            source="kalshi",
            wallet_id="KALSHI_TRADER_001",
            niches=["Weather", "Politics"],
            total_trades=141,
            win_rate=0.61,
            avg_roi=0.17,
            recency_score=0.91,
        ),
        TraderProfile(
            source="kalshi",
            wallet_id="KALSHI_TRADER_007",
            niches=["NBA", "Elections"],
            total_trades=88,
            win_rate=0.58,
            avg_roi=0.12,
            recency_score=0.72,
        ),
    ]

