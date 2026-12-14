# service_a

Example FastAPI service. Telemetry comes from [`shared`](../shared/); this service only configures it and uses it.

```
service_a/
  Dockerfile              # built with reference/multi-service/ as context
  Dockerfile.dockerignore # allowlist: only shared/ and service_a/ enter the build
  pyproject.toml          # depends on shared[fastapi]
  src/app/
    main.py               # creates the app, instrument_fastapi(app)
    core/
      settings.yaml       # this service's telemetry settings (service_name: service-a)
      lifespan.py         # load_config + setup_telemetry / shutdown_telemetry
    greetings/            # example feature: router.py, service.py, repository.py, schemas.py
    health/               # liveness endpoints (router.py)
  tests/unit/<feature>/, tests/integration/
```

Organized by feature, same as [single-service](../../single-service/README.md#architecture): one folder per feature with its router, service, repository and schemas (plus ORM models once it has a database).

## Run locally

```bash
# from reference/multi-service/service_a/
python -m venv .venv && source .venv/bin/activate
pip install -e "../shared[fastapi]" -e ".[dev]"
uvicorn app.main:app --reload
pytest && ruff check . && mypy src
```

Or with Docker, from `reference/multi-service/`: `docker compose up --build service_a`.

## Adding a service

Copy this folder, rename it, then change `name` in `pyproject.toml`, `service_name` in `settings.yaml`, the `COPY service_a/` line in `Dockerfile` and the `!service_a/` line in `Dockerfile.dockerignore`, and add it to `compose.yaml`. A worker with no HTTP server installs `shared` without `[fastapi]` and skips `instrument_fastapi`.
