# Single-service reference

One full-stack product: a FastAPI backend, a React frontend, and the OpenAPI contract between them. One backend codebase, deployed as one or more images.

```
single-service/
  compose.yaml      # web + api + db
  contract/         # openapi.yaml: the API the frontend is built against, generated from the backend (see contract/README.md)
  backend/          # FastAPI app: pyproject.toml, src/app/, tests/ (see backend/README.md)
  frontend/         # React + TypeScript app: package.json, src/ (see frontend/README.md)
  docker/           # one Dockerfile (+ its .dockerignore) per deployable image (see docker/README.md)
  db/               # Postgres image: init/ and seeds/ (SQL), migrations/ (Alembic, to come)
```

## Run

With Docker, from `reference/single-service/`:

```bash
docker compose up --build   # app on http://localhost:3000, API docs on http://localhost:8000/docs, Postgres on :5432
```

Or without Docker, in two terminals:

```bash
# backend/   (first time: python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]")
uvicorn app.main:app --reload       # http://localhost:8000

# frontend/  (first time: npm install)
npm run dev                         # http://localhost:5173, forwards /api to :8000
```

## How the pieces talk

```
browser ── /api/greetings/Ada ──▶ web (Vite dev server, or nginx in Docker) ── /greetings/Ada ──▶ api (FastAPI)
```

The browser only ever calls its own origin under `/api`; the dev server (`frontend/vite.config.ts`) or nginx (`docker/web.nginx.conf`) forwards to the backend with the prefix stripped. Same setup in dev and Docker, and no CORS to configure.

The frontend's request and response types are generated from `contract/openapi.yaml`, which is generated from the backend. A backend change that breaks the frontend shows up as a TypeScript error, not a bug in production. See [contract/README.md](contract/README.md) for the workflow.
