from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    openrouter_api_key: str
    openrouter_model: str
    apify_token: str
    apify_actor_id: str
    database_path: str

    @property
    def has_openrouter(self) -> bool:
        return bool(self.openrouter_api_key.strip())

    @property
    def has_apify(self) -> bool:
        return bool(self.apify_token.strip())


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
        openrouter_model=os.getenv(
            "OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"
        ),
        apify_token=os.getenv("APIFY_TOKEN", ""),
        apify_actor_id=os.getenv("APIFY_ACTOR_ID", "apify/google-search-scraper"),
        database_path=os.getenv("DATABASE_PATH", "./cwt_learning_loop.db"),
    )

