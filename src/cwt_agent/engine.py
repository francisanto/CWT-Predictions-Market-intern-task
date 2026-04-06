from __future__ import annotations

from datetime import datetime

from cwt_agent.collectors import get_kalshi_traders, get_polymarket_traders
from cwt_agent.config import Settings
from cwt_agent.hermes_adapter import HermesOrFallbackAgent
from cwt_agent.models import CopyTradeRecommendation, EventResearch, TraderProfile
from cwt_agent.providers import ApifyClient, OpenRouterClient


def score_trader(trader: TraderProfile) -> float:
    # Weighted stability score for copy-trading selection.
    return round(
        (trader.win_rate * 0.45)
        + (trader.avg_roi * 0.30)
        + (trader.recency_score * 0.25),
        4,
    )


def map_niche(event_query: str) -> str:
    q = event_query.lower()
    if "nba" in q or "sport" in q:
        return "NBA"
    if "election" in q or "president" in q or "politic" in q:
        return "Politics"
    if "weather" in q or "rain" in q or "temperature" in q:
        return "Weather"
    return "General"


class PredictionResearchFlow:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.apify = ApifyClient(settings)
        self.llm = OpenRouterClient(settings)
        self.hermes = HermesOrFallbackAgent(settings)

    def collect_and_rank(self, target_niche: str) -> list[TraderProfile]:
        all_traders = get_polymarket_traders() + get_kalshi_traders()
        for trader in all_traders:
            trader.consistency_score = score_trader(trader)
        niche_traders = [
            t
            for t in all_traders
            if target_niche in t.niches or target_niche == "General"
        ]
        return sorted(niche_traders, key=lambda t: t.consistency_score, reverse=True)

    def enrich_event_research(self, event_query: str) -> EventResearch:
        data = self.apify.research_event(event_query)
        snippets = data["snippets"]
        urls = data["urls"]
        summary_prompt = (
            f"Summarize this event context in 4 bullet points.\n"
            f"Event: {event_query}\n"
            f"Evidence snippets: {snippets}"
        )
        summary = self.llm.chat(summary_prompt)
        return EventResearch(
            event_query=event_query,
            snippets=snippets,
            source_urls=urls,
            summary=summary,
        )

    def build_recommendation(self, event_query: str) -> CopyTradeRecommendation:
        niche = map_niche(event_query)
        ranked = self.collect_and_rank(niche)
        top = ranked[:3]
        research = self.enrich_event_research(event_query)

        rationale_prompt = (
            "You are advising copy trading in prediction markets.\n"
            f"Event: {event_query}\n"
            f"Niche: {niche}\n"
            f"Top traders: {[t.wallet_id + ' score=' + str(t.consistency_score) for t in top]}\n"
            f"Research summary: {research.summary}\n"
            "Provide a concise recommendation with risk warning."
        )
        rationale = (
            self.hermes.chat(rationale_prompt)
            if self.hermes.using_hermes
            else self.llm.chat(rationale_prompt)
        )
        return CopyTradeRecommendation(
            event_query=event_query,
            top_traders=top,
            rationale=rationale,
            generated_at=datetime.utcnow(),
        )

