# hiremind-ai-service

AI service for **HireMind AI**: AI-powered hiring, resume parsing and candidate evaluation platform.

Stateless FastAPI service that encapsulates all AI/ML logic (LLM calls, document processing, scoring). It is called by `hiremind-ai-backend` over HTTP with an internal API key; browsers never call it directly.

| Related repo | Role |
|---|---|
| [`hiremind-ai-backend`](https://github.com/kamran-shabbir/hiremind-ai-backend) | Orchestrates calls to this service |
| [`hiremind-ai-frontend`](https://github.com/kamran-shabbir/hiremind-ai-frontend) | React web client |
| [`hiremind-ai-docs`](https://github.com/kamran-shabbir/hiremind-ai-docs) | Architecture, API contracts, ADRs |

## Tech stack
Python 3.12 · FastAPI · Pydantic v2 + pydantic-settings · uv · Ruff · mypy (strict) · Pytest. Pandas, scikit-learn, LangChain and pgvector are added only when a feature justifies them.

## Getting started
```bash
cp .env.example .env
uv sync                                   # creates .venv with Python 3.12
uv run uvicorn app.main:app --reload --port 8000
```
- Health: `GET http://localhost:8000/health`
- OpenAPI docs: http://localhost:8000/docs

## Environment variables
| Name | Default | Description |
|---|---|---|
| `INTERNAL_API_KEY` | (none) | Required for `/api/v1/*`; sent by the backend as `X-Internal-Api-Key` |
| `LLM_PROVIDER` | `fake` | `fake` (offline) · `openai` · `gemini` (adapters added per feature) |
| `LLM_MODEL` / `LLM_API_KEY` | `fake-model` / (none) | Model ID and provider key |
| `LLM_TIMEOUT_SECONDS` | `30` | Upstream timeout |
| `MAX_UPLOAD_MB` | `10` | Document upload limit |
| `LOG_LEVEL` | `INFO` | JSON logs to stdout |

## Commands
| Command | Purpose |
|---|---|
| `uv run ruff check . && uv run ruff format --check .` | Lint + format check |
| `uv run mypy app` | Static types (strict) |
| `uv run pytest` | Tests |
| `uv run pip-audit` | Dependency vulnerabilities |

## API
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | none | Liveness check |
| * | `/api/v1/*` | `X-Internal-Api-Key` | Feature endpoints (see `hiremind-ai-docs/contracts/ai-service.openapi.yaml`) |

Errors use the shared envelope `{ "error": { "code", "message", "details?", "requestId" } }`.

## AI engineering conventions
- **Layering:** route → service → provider. Routes never call an LLM SDK directly.
- **Providers:** implement `app.providers.base.LLMProvider`; every response carries the model, token usage, latency and cost.
- **Prompts:** versioned files in `app/prompts/<name>_v<N>.md`, loaded via `load_prompt(name, version)`.
- **Structured outputs:** LLM output is parsed into Pydantic models; invalid output is a handled error.
- **Model docs:** record model, prompt version and eval results in `docs/MODELS.md` when a feature ships.

## Deployment
Not configured yet. A [Dockerfile](Dockerfile) is included. Planned: a container host (Render / Railway / Fly.io / Cloud Run).

## License
[MIT](LICENSE)
