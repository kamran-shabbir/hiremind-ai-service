# Architecture: hiremind-ai-service

```
app/
  main.py              App factory: logging, middleware, exception handlers, routers
  core/
    config.py          Settings (pydantic-settings, validated, secrets as SecretStr)
    logging.py         JSON structured logging
    middleware.py      X-Request-Id propagation
    errors.py          AppError hierarchy → error envelope
    security.py        Internal API key dependency (constant-time compare)
  api/v1/
    router.py          /health (public) + /api/v1 (internal key required)
    routes/            Thin HTTP handlers: validate input, call a service, return a schema
  schemas/             Pydantic request/response models (the API contract)
  services/            AI business logic (orchestrates prompts, providers, parsing, evaluation)
  providers/           LLMProvider interface + adapters (fake, openai, gemini, ...)
  prompts/             Versioned prompt templates + registry
tests/                 Pytest (TestClient for API, unit tests for services/providers)
```

## Call flow
`backend → POST /api/v1/<feature> (X-Internal-Api-Key) → route → service → load_prompt(name, version) → provider.generate() → parse into Pydantic → response`

## Observability
Each LLM call should log: `provider`, `model`, `prompt_name@version`, `input_tokens`, `output_tokens`, `latency_ms`, `cost_usd`, `requestId`.

## Security
- Not internet-facing: only the backend calls it, authenticated with a shared key.
- Uploaded documents: enforce `MAX_UPLOAD_MB` and a MIME allow-list, process in temp files, delete after use, never execute.
- Never log raw documents or secrets.
