# contract

`openapi.yaml` is the API between `../backend/` and `../frontend/`: every path, parameter, request and response body.

```
backend (FastAPI routers + Pydantic schemas)
   │  python scripts/export_openapi.py
   ▼
contract/openapi.yaml          ◀── reviewed in PRs: an API change is visible here
   │  npm run gen:api
   ▼
frontend/src/core/api/schema.d.ts  ──▶  typed client (openapi-fetch): wrong path, param or field = compile error
```

**Code-first.** The backend is the source of truth; this file is generated from it and committed. Don't edit it by hand: change the backend and regenerate.

## Workflow

When you change the API:

```bash
# backend/
python scripts/export_openapi.py      # rewrite contract/openapi.yaml

# frontend/
npm run gen:api                       # regenerate src/core/api/schema.d.ts
npm run typecheck                     # shows every frontend call the change broke
```

Commit backend, contract and frontend changes together.

## Drift checks

Both sides fail if they disagree with the committed contract:

| Check | Fails when |
| --- | --- |
| `pytest` in `backend/` (`tests/contract/test_openapi.py`) | the backend changed but `openapi.yaml` wasn't regenerated |
| `npm run check:api` in `frontend/` | `openapi.yaml` changed but `schema.d.ts` wasn't regenerated |

Run both in CI.

## Rules

- Every error a route can return is declared on it (`responses={404: {"model": ErrorResponse}}`), so the frontend knows its shape.
- Breaking changes (removing a field, renaming a path, making a field required) need the frontend updated in the same PR. Once other clients depend on the API, add instead of change: new field, new path, then remove the old one later.
- Paths here have no `/api` prefix; that is added by the proxy in front of the backend, not part of the API.
