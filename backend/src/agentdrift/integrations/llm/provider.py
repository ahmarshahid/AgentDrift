"""LLM provider abstraction supporting OpenAI-compatible endpoints."""

from crewai import LLM

from agentdrift.core.config import Settings, get_settings


class LLMProviderConfig:
    """Factory for creating framework-compatible LLM instances from settings."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    @property
    def is_configured(self) -> bool:
        """Return True if an LLM API key is available."""
        return bool(self._settings.openai_api_key.strip())

    def build_crewai_llm(
        self,
        model: str | None = None,
        temperature: float = 0.2,
    ) -> LLM:
        """Build a CrewAI LLM instance configured via environment settings."""
        selected_model = model or self._settings.default_llm_model
        return LLM(
            model=selected_model,
            api_key=self._settings.openai_api_key or "not-configured",
            base_url=self._settings.openai_api_base,
            temperature=temperature,
        )
