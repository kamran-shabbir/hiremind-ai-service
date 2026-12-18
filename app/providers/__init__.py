"""LLM provider abstraction."""

from app.core.config import Settings
from app.providers.base import LLMProvider, LLMRequest, LLMResponse, TokenUsage
from app.providers.fake import FakeProvider

__all__ = ["FakeProvider", "LLMProvider", "LLMRequest", "LLMResponse", "TokenUsage", "get_provider"]


def get_provider(settings: Settings) -> LLMProvider:
    """Factory selecting the configured provider. Add real adapters per feature."""
    if settings.llm_provider == "fake":
        return FakeProvider(model=settings.llm_model)
    raise NotImplementedError(f"Provider '{settings.llm_provider}' is not implemented yet")
