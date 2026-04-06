from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime


@dataclass
class TradeFeedback:
    event_query: str
    trader_id: str
    pnl: float
    outcome: str
    timestamp: datetime


class ClosedLearningLoop:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_query TEXT NOT NULL,
                    trader_id TEXT NOT NULL,
                    pnl REAL NOT NULL,
                    outcome TEXT NOT NULL,
                    ts TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_feedback(self, feedback: TradeFeedback) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO feedback (event_query, trader_id, pnl, outcome, ts)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    feedback.event_query,
                    feedback.trader_id,
                    feedback.pnl,
                    feedback.outcome,
                    feedback.timestamp.isoformat(),
                ),
            )
            conn.commit()

    def trader_adjustment_factor(self, trader_id: str) -> float:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT pnl FROM feedback WHERE trader_id = ?", (trader_id,)
            ).fetchall()
        if not rows:
            return 1.0
        avg_pnl = sum(x[0] for x in rows) / len(rows)
        # Keep adjustment bounded for score stability.
        return max(0.85, min(1.15, 1 + (avg_pnl / 100)))

