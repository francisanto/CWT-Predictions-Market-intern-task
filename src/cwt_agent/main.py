from __future__ import annotations

import logging
from datetime import datetime

import typer
from rich import print

from cwt_agent.config import load_settings
from cwt_agent.engine import PredictionResearchFlow
from cwt_agent.learning_loop import ClosedLearningLoop, TradeFeedback

app = typer.Typer(help="CrowdWisdomTrading Prediction AI Agent backend.")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)


@app.command()
def run(event: str = typer.Option(..., help="Event query, e.g. 'US election winner'")) -> None:
    settings = load_settings()
    flow = PredictionResearchFlow(settings)
    learning = ClosedLearningLoop(settings.database_path)

    rec = flow.build_recommendation(event)
    print(f"[bold]Event:[/bold] {rec.event_query}")
    print(f"[bold]Generated:[/bold] {rec.generated_at.isoformat()}Z")
    print("[bold]Top traders:[/bold]")
    for idx, trader in enumerate(rec.top_traders, start=1):
        adj = learning.trader_adjustment_factor(trader.wallet_id)
        adjusted_score = round(trader.consistency_score * adj, 4)
        print(
            f"{idx}. {trader.wallet_id} ({trader.source}) "
            f"niches={trader.niches} score={adjusted_score}"
        )
    print("\n[bold]Rationale:[/bold]")
    print(rec.rationale)


@app.command()
def feedback(
    event: str = typer.Option(..., help="Event query used in recommendation"),
    trader_id: str = typer.Option(..., help="Trader wallet/id"),
    pnl: float = typer.Option(..., help="Profit/loss percentage, e.g. 8.5 or -2.1"),
    outcome: str = typer.Option(..., help="Outcome label, e.g. win/loss"),
) -> None:
    settings = load_settings()
    learning = ClosedLearningLoop(settings.database_path)
    item = TradeFeedback(
        event_query=event,
        trader_id=trader_id,
        pnl=pnl,
        outcome=outcome,
        timestamp=datetime.utcnow(),
    )
    learning.save_feedback(item)
    print("[green]Feedback saved.[/green]")


if __name__ == "__main__":
    app()

