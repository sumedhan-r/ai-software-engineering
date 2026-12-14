# docker

One Dockerfile per deployable image.

| File | Image | Built from | Runs |
| --- | --- | --- | --- |
| `api.Dockerfile` | HTTP API | `backend/` | `uvicorn app.main:app` |
| `web.Dockerfile` | Web app | `frontend/` (+ `web.nginx.conf`) | nginx serving the built React app, forwarding `/api/` to `api` |

Each Dockerfile has its own ignore file next to it, `<name>.Dockerfile.dockerignore`, so every image can leave out different files. Docker (BuildKit, the default builder) uses it instead of a `.dockerignore` at the context root. Each one is an allowlist: only the folders that image needs enter the build.

Build context is always `reference/single-service/` (set in `../compose.yaml`), so a Dockerfile can copy from `backend/`, `frontend/` and `docker/`.

`web.Dockerfile` has two stages: Node builds the static files, then only those files are copied into an nginx image. The final image has no Node and no `node_modules`.

## Adding an image

For a worker, cron job or CLI built from the same backend code:

1. Add its entrypoint to `backend/src/app/` (e.g. `backend/src/app/worker.py`). It calls `setup_telemetry` / `shutdown_telemetry` itself, since there is no FastAPI lifespan.
2. Copy `api.Dockerfile` and `api.Dockerfile.dockerignore` to `<name>.Dockerfile` and `<name>.Dockerfile.dockerignore`, then change `CMD` (e.g. `["python", "-m", "app.worker"]`) and `EXPOSE`.
3. Add a service to `../compose.yaml` with `dockerfile: docker/<name>.Dockerfile`.

The database image lives in `../db/`, not here: it is built from SQL and scripts, not from application code.
