# Multi-service reference

Several services, each deployed on its own, sharing telemetry code from `shared/`.

```
multi-service/
  compose.yaml            # runs all services locally
  db/                     # local Postgres: one database + role per service (see db/README.md)
  shared/                 # installable package "shared": telemetry today (see shared/README.md)
  service_a/              # example FastAPI service (see service_a/README.md)
    Dockerfile            # one image per service, so no docker/ folder
    Dockerfile.dockerignore   # what this image's build may see (allowlist: shared/ + this service)
    pyproject.toml        # depends on shared[fastapi]
    src/app/...           # every service uses the import name "app"
    tests/
  service_b/ ...          # each new service is another folder at this level
```

Rules:
- Every service has its own virtualenv, tests and CI job. Two packages named `app` can't be installed in one environment.
- Services import telemetry from `shared.telemetry`; nothing in `shared/` knows about a specific service.
- Docker build context is this folder, so a service's Dockerfile can `COPY shared/`.

## Run

```bash
# from reference/multi-service/
docker compose up --build          # service_a on http://localhost:8001, Postgres on localhost:5432
```

To add a service, copy `service_a/` (its README lists what to rename).
