from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from cwt_agent.config import Settings

logger = logging.getLogger(__name__)


class OpenRouterClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"

    def chat(self, prompt: str, system_prompt: str = "") -> str:
        if not self.settings.has_openrouter:
            return (
                "OpenRouter key not configured. Fallback reasoning: prioritize traders "
                "with higher consistency and niche match."
            )

        payload = {
            "model": self.settings.openrouter_model,
            "messages": [
                {"role": "system", "content": system_prompt or "You are a trading analyst."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=60.0) as client:
            try:
                resp = client.post(self.base_url, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
            except Exception as exc:
                logger.warning("OpenRouter request failed: %s", exc)
                return "LLM request failed; fallback to score-based recommendation only."


class ApifyClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = "https://api.apify.com/v2"

    def research_event(self, query: str, limit: int = 5) -> dict[str, Any]:
        if not self.settings.has_apify:
            return {
                "snippets": [
                    f"APIFY token missing; offline summary for event '{query}'.",
                    "Use APIFY actor output in production to enrich context.",
                ],
                "urls": [],
            }

        actor_input = {
            "queries": query,
            "resultsPerPage": limit,
            "maxPagesPerQuery": 1,
            "languageCode": "en",
        }
        run_url = (
            f"{self.base_url}/acts/{self.settings.apify_actor_id}/runs"
            f"?token={self.settings.apify_token}"
        )
        with httpx.Client(timeout=90.0) as client:
            try:
                run_resp = client.post(
                    run_url,
                    headers={"Content-Type": "application/json"},
                    content=json.dumps(actor_input),
                )
                run_resp.raise_for_status()
                run_data = run_resp.json()["data"]
                dataset_id = run_data["defaultDatasetId"]
                dataset_url = (
                    f"{self.base_url}/datasets/{dataset_id}/items"
                    f"?clean=true&token={self.settings.apify_token}"
                )
                items_resp = client.get(dataset_url)
                items_resp.raise_for_status()
                items = items_resp.json()
            except Exception as exc:
                logger.warning("APIFY request failed: %s", exc)
                return {
                    "snippets": [f"APIFY call failed for '{query}'.", "Using offline backup context."],
                    "urls": [],
                }

        snippets: list[str] = []
        urls: list[str] = []
        for item in items[:limit]:
            snippet = (
                item.get("description")
                or item.get("snippet")
                or item.get("title")
                or "No snippet"
            )
            url = item.get("url", "")
            snippets.append(snippet)
            if url:
                urls.append(url)
        return {"snippets": snippets, "urls": urls}

