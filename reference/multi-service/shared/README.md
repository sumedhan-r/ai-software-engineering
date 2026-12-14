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
| Service name in logs from `SERVICE_NAME` env | Taken from `TelemetryConfig.service_name` at setup |
| All exporters imported up front | Exporters imported only when enabled, so Azure is an optional extra |
| `main.py` wires FastAPI by hand | `instrument_fastapi(app)` in `middleware.py`, behind the `[fastapi]` extra |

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
