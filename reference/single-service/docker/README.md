# docker

One Dockerfile per deployable. Every image is built from the same `src/app/`; only the entrypoint differs.

| File | Image | Entrypoint |
| --- | --- | --- |
| `api.Dockerfile` | HTTP API | `uvicorn app.main:app` |

Each Dockerfile has its own ignore file next to it, `<name>.Dockerfile.dockerignore`, so every image can leave out different files. Docker (BuildKit, the default builder) uses it instead of a `.dockerignore` at the context root.

Build context is always `reference/single-service/` (set in `../compose.yaml`), so each Dockerfile can copy `pyproject.toml` and `src/`.

## Adding an image

For a worker, cron job or CLI built from the same code:

1. Add its entrypoint to `src/app/` (e.g. `src/app/worker.py`). It calls `setup_telemetry` / `shutdown_telemetry` itself, since there is no FastAPI lifespan.
2. Copy `api.Dockerfile` and `api.Dockerfile.dockerignore` to `<name>.Dockerfile` and `<name>.Dockerfile.dockerignore`, then change `CMD` (e.g. `["python", "-m", "app.worker"]`) and `EXPOSE`.
3. Add a service to `../compose.yaml` with `dockerfile: docker/<name>.Dockerfile`.

The database image lives in `../db/`, not here: it is built from SQL and scripts, not from `src/`.
