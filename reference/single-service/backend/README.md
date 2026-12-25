# backend

FastAPI application demonstrating OpenTelemetry with cloud-agnostic exporter support. Its OpenAPI schema is the [contract](../contract/) the frontend is built against.

## Features

- Cloud-agnostic design (Azure, AWS, GCP, self-hosted)
- Multiple simultaneous exporters
- `@instrument` decorator for automatic tracing
- Structured logging with OpenTelemetry context
- Flexible sampling strategies
- Clean architecture patterns

## Quick Start

```bash
# from reference/single-service/backend/
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Configure src/app/core/settings.yaml
# Set AZURE_MONITOR_CONNECTION_STRING if needed

uvicorn app.main:app --reload          # http://localhost:8000/docs
pytest && ruff check . && mypy src scripts
```

```
backend/
  pyproject.toml
  src/app/          # the application
  scripts/
    export_openapi.py   # writes ../contract/openapi.yaml from the app
  tests/
    unit/<feature>/, integration/
    contract/       # fails if ../contract/openapi.yaml is out of date
```

## Changing the API

The contract is generated from this code, so a change to a router or schema is a change to the contract:

1. Change the router / schema.
2. `python scripts/export_openapi.py` (rewrites `../contract/openapi.yaml`).
3. In `../frontend/`: `npm run gen:api`, then fix whatever TypeScript now flags.
4. Commit all three together.

Errors raised with `HTTPException` must be listed on the route with `responses={404: {"model": ErrorResponse}}` (`app/core/schemas.py`), otherwise the frontend can't see their shape.

## Architecture

One `src/app/` is the whole application. Cross-cutting infrastructure lives in `core/`, grouped by concern; each feature has its own folder and uses `core/` but never changes it.

```
src/app/
  main.py                 # creates the FastAPI app, adds middleware, instruments FastAPI
  core/
    config_loader.py      # loads settings.yaml (+ env overrides)
    settings.yaml
    lifespan.py           # calls setup_telemetry / shutdown_telemetry
    schemas.py            # ErrorResponse: body of every HTTPException, shared by all features
    telemetry/
      __init__.py         # public API: import from here
      config.py           # TelemetryConfig models
      setup.py            # TelemetryPublisher + exporter factory, setup/shutdown
      logs.py             # structlog config, trace context in every log line
      tracing.py          # @instrument, create_span, add_span_attributes, add_span_event
      sampling.py         # SamplingStrategy contract + implementations
      middleware.py       # FastAPI request logging: one wide event per request
      exporters/
        base.py           # TelemetryExporter contract
        azure_monitor.py, otlp.py, console.py
  greetings/              # example feature: router.py, service.py, repository.py, schemas.py
  demo/                   # telemetry showcase endpoints (router.py)
  health/                 # liveness endpoints (router.py)
```

**Organized by feature.** Each feature is one folder holding everything it needs, so a change to a feature stays inside that folder:

| File | Holds |
| --- | --- |
| `router.py` | HTTP endpoints. Thin: parse the request, call the service, shape the response |
| `service.py` | Business logic, instrumented with `@instrument`. Depends on the repository *contract*, never a concrete client |
| `repository.py` | Data access: the contract (`GreetingRepository`, an abstract base class), its implementations, and the provider that picks one (`get_greeting_repository`, used with `Depends`) |
| `schemas.py` | Request/response models |
| `models.py` | ORM tables, added when the feature needs a database |

A feature only has the files it needs (`health/` is just a router). Rules:
- A feature may call another feature's `service.py`, never its router or repository.
- Shared infrastructure goes in `core/`, not in a feature.
- To add a feature: create the folder, add its router to `main.py`, add tests under `tests/unit/<feature>/`.

**Connectors (DBs, storage accounts, queues).** Swappable connectors come from contracts plus one place that wires them up, not from the folder layout:

| What | Where |
| --- | --- |
| Shared clients: DB engine/session, storage or queue SDK clients | `core/` (e.g. `core/db/`, `core/storage/`), created once |
| What a feature needs from them | a contract in the feature (`greetings/repository.py: GreetingRepository`) |
| Implementations | next to the contract (`InMemoryGreetingRepository`; later `PostgresGreetingRepository` using `core/db/`) |
| Which implementation runs | the feature's provider function, chosen from settings; tests pass their own |

**Where code a feature relies on goes.** Decided by who uses it and what it is:

| It is... | Goes in |
| --- | --- |
| Infrastructure used by one feature (e.g. a vendor API client only `documents/` calls) | that feature's folder (`documents/ocr.py`), or a sub-folder (`documents/ocr/`) once it grows |
| Infrastructure used by two or more features | `core/<concern>/`, named after what it does (`core/storage/`). Move it there when the second feature needs it, not before |
| Its own business rules and data | a feature of its own; other features call its `service.py` |

There is no `components/` folder: shared infrastructure is `core/`, and in the frontend "components" means UI pieces. Code that several *services* need is covered in [multi-service/shared/README.md](../../multi-service/shared/README.md#what-goes-in-shared).

**Machinery vs usage.** `core/telemetry/` holds the machinery: providers, exporters, sampling, log setup. Feature code only *uses* it, next to the code it measures:

```python
# app/greetings/service.py
from app.core.telemetry import add_span_attributes, get_logger, instrument


@instrument(span_name="greetings.build")
async def build_greeting(name: str) -> str: ...
```

Import from `app.core.telemetry`, not its submodules. The one exception is `main.py`, which imports the FastAPI middleware directly, so the rest of the package stays framework-agnostic.

**Design patterns**: Factory (exporter registry), Observer (publisher fans out to exporters), Strategy (sampling), Decorator (`@instrument`), Adapter (exporters).

## Configuration Examples

Edit `src/app/core/settings.yaml`:

```yaml
# Console (local dev)
- provider: "console"
  enabled: true

# Azure Monitor
- provider: "azure_monitor"
  enabled: true
  azure_monitor:
    connection_string: "${AZURE_MONITOR_CONNECTION_STRING}"

# OTLP (AWS/GCP/Jaeger)
- provider: "otlp"
  enabled: true
  otlp:
    endpoint: "http://localhost:4317"

# Sampling
telemetry:
  sampling_ratio: 0.1
  exclude_endpoints: ["/health", "/metrics"]
```
