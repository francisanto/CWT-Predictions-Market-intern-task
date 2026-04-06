from __future__ import annotations

from cwt_agent.config import Settings


class HermesOrFallbackAgent:
    """
    Adapter for Hermes Agent framework.
    If Hermes isn't available in environment, fallback uses OpenRouter-backed prompts.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._agent = None
        self._using_hermes = False
        self._try_init_hermes()

    def _try_init_hermes(self) -> None:
        try:
            from run_agent import AIAgent  # type: ignore

            self._agent = AIAgent(
                model=self.settings.openrouter_model,
                quiet_mode=True,
            )
            self._using_hermes = True
        except Exception:
            self._agent = None
            self._using_hermes = False

    @property
    def using_hermes(self) -> bool:
        return self._using_hermes

    def chat(self, prompt: str) -> str:
        if self._agent is None:
            return "Hermes agent unavailable in this env. Use OpenRouter flow fallback."
        try:
            return str(self._agent.chat(prompt))
        except Exception as exc:
            return f"Hermes runtime error: {exc}"

