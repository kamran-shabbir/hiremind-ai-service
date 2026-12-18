"""Versioned prompt registry.

Prompts are stored as files named `<name>_v<N>.md` in this directory. Callers ask for a
specific version so outputs stay reproducible and every LLM call can log `name@version`.
"""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

PROMPTS_DIR = Path(__file__).parent


@dataclass(frozen=True)
class Prompt:
    name: str
    version: str
    template: str

    def render(self, **variables: str) -> str:
        return self.template.format(**variables)


@lru_cache
def load_prompt(name: str, version: str) -> Prompt:
    path = PROMPTS_DIR / f"{name}_{version}.md"
    if not path.is_file():
        raise FileNotFoundError(f"Prompt '{name}' version '{version}' not found")
    return Prompt(name=name, version=version, template=path.read_text(encoding="utf-8"))
