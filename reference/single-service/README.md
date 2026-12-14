# Single-service reference

Sample FastAPI project (one `src/`, one application) demonstrating OpenTelemetry implementation with cloud-agnostic exporter support.

## Features

- Cloud-agnostic design (Azure, AWS, GCP, self-hosted)
- Multiple simultaneous exporters
- `@instrument` decorator for automatic tracing
- Structured logging with OpenTelemetry context
- Flexible sampling strategies
- Clean architecture patterns

## Quick Start

```bash
# Setup (run from reference/single-service/)
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Configure src/app/core/settings.yaml
# Set AZURE_MONITOR_CONNECTION_STRING if needed

# Run
uvicorn app.main:app --reload
```

Visit http://localhost:8000/docs for API documentation.

Or with Docker, from `reference/single-service/`: `docker compose up --build` (API on :8000, Postgres on :5432).

```
single-service/
  compose.yaml      # api + db
  docker/           # one Dockerfile (+ its .dockerignore) per deployable built from src/ (see docker/README.md)
  db/               # Postgres image: init/ and seeds/ (SQL), migrations/ (Alembic, to come)
  src/app/          # the application
  tests/
```

## Architecture

One `src/app/` is the whole application. Cross-cutting infrastructure lives in `core/`, grouped by concern; each feature has its own folder and uses `core/` but never changes it.

```
src/app/
  main.py                 # creates the FastAPI app, adds middleware, instruments FastAPI
  core/
    config_loader.py      # loads settings.yaml (+ env overrides)
    settings.yaml
    lifespan.py           # calls setup_telemetry / shutdown_telemetry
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
