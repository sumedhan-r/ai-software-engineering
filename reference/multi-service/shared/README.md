# shared

Code every service depends on. One subpackage per concern; today that is `telemetry`.

```
shared/                   # this folder is the "shared" package (see package-dir in pyproject.toml)
  pyproject.toml
  __init__.py
  telemetry/
    __init__.py           # public API: import from here
    config.py             # TelemetryConfig models + load_config(path)
    setup.py              # TelemetryPublisher + exporter factory, setup/shutdown
    logs.py               # structlog config, trace context + service name in every log line
    tracing.py            # @instrument, create_span, add_span_attributes, add_span_event
    sampling.py           # SamplingStrategy contract + implementations
    middleware.py         # FastAPI only: request logging + instrument_fastapi(app)
    exporters/
      base.py             # TelemetryExporter contract
      azure_monitor.py, otlp.py, console.py
  tests/                  # not installed
```

A new concern (e.g. `messaging/`) goes next to `telemetry/` and must be added to `packages` in `pyproject.toml`.

Same structure as `reference/single-service/backend/src/app/core/telemetry/`. The differences are what sharing needs:

| Single-service | Shared |
| --- | --- |
| `settings.yaml` lives next to the loader | No settings file. Each service owns its `settings.yaml` and calls `load_config(path)` |
| All exporters imported up front | Exporters imported only when enabled, so Azure is an optional extra |
| `main.py` wires FastAPI by hand | `instrument_fastapi(app)` in `middleware.py`, behind the `[fastapi]` extra |

## What goes in shared

When two services need the same thing, what it is decides where it goes:

| Two services need... | Do | Why |
| --- | --- | --- |
| The same infrastructure: a client, connection management, retries, auth, telemetry | A subpackage here (`shared/storage/`), installed by each service | Written once; every service gets fixes at the same time |
| The same business logic or data | One service owns it; the others call its API through its contract | Shared domain code couples the services: a change to it forces them to change and redeploy together |
| A small helper whose uses may drift apart | Copy it into each service | A few duplicated lines cost less than a dependency every service must keep up with |

- Give a subpackage with heavy dependencies its own extra, as `[fastapi]` and `[azure]` do, so services that don't use it don't install it: `shared[storage]`.
- Each service still has its own contract for what it needs from a shared client, and wraps the client in it (see [Connectors](../../single-service/backend/README.md#architecture)). Only the plumbing is shared.
- A change here affects every service at once: run every service's tests before merging it.
- If services ever move to separate repos, publish `shared` as a versioned package and pin the version in each service.

## Using it from a service

Install it into the service's environment (locally, and in the service's Dockerfile with the build context at `reference/multi-service/`):

```bash
pip install -e "../shared[fastapi]"   # web service
pip install -e "../shared"            # worker / cron job
```

```python
# startup (lifespan or worker main)
from shared.telemetry import load_config, setup_telemetry, shutdown_telemetry

await setup_telemetry(load_config(Path(__file__).parent / "settings.yaml"))
...
await shutdown_telemetry()

# web services only, right after creating the app
from shared.telemetry.middleware import instrument_fastapi

instrument_fastapi(app)

# feature code
from shared.telemetry import get_logger, instrument
```

Rules:
- Services import from `shared.telemetry`, never its submodules (except `middleware` for FastAPI wiring).
- Nothing in `shared/` knows about a specific service.
- Workers and cron jobs install `shared` without the `[fastapi]` extra.

## Develop

```bash
# from reference/multi-service/shared/
python -m venv .venv && source .venv/bin/activate
pip install -e ".[fastapi,dev]"
pytest && ruff check . && mypy .
```
