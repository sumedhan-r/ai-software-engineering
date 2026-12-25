# Multi-service reference

Several backend services, each deployed on its own, sharing telemetry code from `shared/`, plus one React frontend that calls them through their OpenAPI contracts.

```
multi-service/
  compose.yaml            # runs web + all services locally
  contract/               # one <service>.openapi.yaml per service, generated from it (see contract/README.md)
  frontend/               # React + TypeScript app calling every service (see frontend/README.md)
    Dockerfile            # node build stage + nginx serving stage
    nginx.conf            # forwards /api/<service>/ to each service
  db/                     # local Postgres: one database + role per service (see db/README.md)
  shared/                 # installable package "shared": telemetry today (see shared/README.md)
  greetings_service/      # example FastAPI service (see greetings_service/README.md)
    Dockerfile            # one image per service, so no docker/ folder
    Dockerfile.dockerignore   # what this image's build may see (allowlist: shared/ + this service)
    pyproject.toml        # depends on shared[fastapi]
    scripts/export_openapi.py # writes ../contract/greetings_service.openapi.yaml
    src/app/...           # every service uses the import name "app"
    tests/
  orders_service/ ...     # each new service is another folder at this level
```

Rules:
- Every service folder is named `<name>_service`, in snake_case, where `<name>` is what the service owns: `greetings_service/`, `orders_service/`. The suffix tells a service apart from the other folders here (`shared/`, `frontend/`, `db/`, `contract/`). The same name is used everywhere the service appears: compose service and hostname, database and role, `contract/<name>_service.openapi.yaml`, the frontend's `/api/<name>_service/` prefix and `src/core/api/<name>_service/` client. In names that don't allow underscores, such as the Python package name and telemetry `service_name`, it becomes `<name>-service`.
- Every service has its own virtualenv, tests and CI job. Two packages named `app` can't be installed in one environment.
- Services import telemetry from `shared.telemetry`; nothing in `shared/` knows about a specific service.
- Docker build context is this folder, so a service's Dockerfile can `COPY shared/`.
- The frontend reaches service `x` at `/api/x/` on its own origin; the dev server or nginx forwards it. Services never need CORS.
- Code more than one service needs: infrastructure goes in `shared/`, business logic gets one service that owns it, small helpers are copied. See [shared/README.md](shared/README.md#what-goes-in-shared).

## Run

```bash
# from reference/multi-service/
docker compose up --build          # web on http://localhost:3000, greetings_service on :8001, Postgres on :5432
```

Without Docker: run each service as its README says, then `npm install && npm run dev` in `frontend/` (http://localhost:5173).

To add a service, copy `greetings_service/` (its README lists what to rename).
