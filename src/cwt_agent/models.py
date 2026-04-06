from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class TraderProfile:
    source: str
    wallet_id: str
    niches: list[str]
    total_trades: int
    win_rate: float
    avg_roi: float
    recency_score: float
    consistency_score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class EventResearch:
    event_query: str
    snippets: list[str]
    source_urls: list[str]
    summary: str


@dataclass
class CopyTradeRecommendation:
    event_query: str
    top_traders: list[TraderProfile]
    rationale: str
    generated_at: datetime

