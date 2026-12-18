"""Provider-agnostic contracts for LLM calls, with usage/cost tracking."""

from abc import ABC, abstractmethod

from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class LLMRequest(BaseModel):
    prompt_name: str
    prompt_version: str
    system: str | None = None
    user: str
    temperature: float = Field(default=0.0, ge=0, le=2)
    max_output_tokens: int = Field(default=1024, gt=0)
    json_mode: bool = False


class LLMResponse(BaseModel):
    text: str
    model: str
    provider: str
    usage: TokenUsage
    latency_ms: float
    cost_usd: float = 0.0


class LLMProvider(ABC):
    """Every concrete provider (OpenAI, Gemini, ...) implements this interface."""

    name: str

    def __init__(self, model: str) -> None:
        self.model = model

    @abstractmethod
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Run a completion. Must raise app.core.errors.ProviderError on upstream failure."""
