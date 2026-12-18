import json

import pytest

from app.core.config import Settings
from app.prompts import load_prompt
from app.providers import FakeProvider, LLMRequest, get_provider


async def test_fake_provider_returns_usage() -> None:
    provider = FakeProvider(model="fake-model")
    res = await provider.generate(
        LLMRequest(prompt_name="example", prompt_version="v1", user="hello world")
    )
    assert res.provider == "fake"
    assert res.usage.input_tokens == 2
    assert "example@v1" in res.text


async def test_fake_provider_json_mode() -> None:
    res = await FakeProvider(model="m").generate(
        LLMRequest(prompt_name="p", prompt_version="v1", user="x", json_mode=True)
    )
    assert json.loads(res.text) == {"echo": "x", "prompt": "p"}


def test_provider_factory() -> None:
    assert isinstance(get_provider(Settings(llm_provider="fake")), FakeProvider)
    with pytest.raises(NotImplementedError):
        get_provider(Settings(llm_provider="openai"))


def test_prompt_registry() -> None:
    prompt = load_prompt("example", "v1")
    assert "hi there" in prompt.render(input="hi there")
    with pytest.raises(FileNotFoundError):
        load_prompt("example", "v999")
