"""Deterministic offline provider for local development and tests."""

import json
import time

from app.providers.base import LLMProvider, LLMRequest, LLMResponse, TokenUsage


class FakeProvider(LLMProvider):
    name = "fake"

    async def generate(self, request: LLMRequest) -> LLMResponse:
        start = time.perf_counter()
        if request.json_mode:
            text = json.dumps({"echo": request.user[:200], "prompt": request.prompt_name})
        else:
            text = f"[fake:{request.prompt_name}@{request.prompt_version}] {request.user[:200]}"
        return LLMResponse(
            text=text,
            model=self.model,
            provider=self.name,
            usage=TokenUsage(
                input_tokens=len(request.user.split()),
                output_tokens=len(text.split()),
            ),
            latency_ms=(time.perf_counter() - start) * 1000,
        )
