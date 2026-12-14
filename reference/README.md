# References

Each folder is a complete, working full-stack product: FastAPI backend, React frontend, and the OpenAPI contract between them. Copy the one that matches what you are building; don't mix them.

| Reference | Use when building... | Shape |
| --- | --- | --- |
| [single-service/](single-service/) | One application: one backend (deployed as one or more images built from the same code) and its frontend | `backend/src/app/`, `frontend/src/`, `contract/openapi.yaml`; telemetry in `backend/src/app/core/telemetry/` |
| [multi-service/](multi-service/) | Several independently deployed backend services, each with its own codebase, and one frontend calling them | One `src/app/` per service, `frontend/src/`, one `contract/<service>.openapi.yaml` per service; telemetry in `shared/` as an installable package |

## What both have in common

- **Organized by feature**, on both sides: one folder per feature (`greetings/`), shared infrastructure in `core/`. Backend: [single-service/backend/README.md](single-service/backend/README.md#architecture). Frontend: [single-service/frontend/README.md](single-service/frontend/README.md#architecture).
- **Contract-checked API.** The backend generates its OpenAPI file into `contract/`; the frontend generates its TypeScript types from it. Tests on both sides fail when they drift apart. See [single-service/contract/README.md](single-service/contract/README.md).
- **One origin.** The browser calls `/api/...` on the frontend's origin; Vite (dev) or nginx (Docker) forwards to the backend. No CORS.
- **Same telemetry design**: same modules, same public API (`setup_telemetry`, `shutdown_telemetry`, `instrument`, `get_logger`, ...). The only difference is where it lives. [multi-service/shared/README.md](multi-service/shared/README.md) lists the few changes sharing requires.

## Keeping the copies in step

The copies are kept separate on purpose, so each reference can be copied on its own. When changing shared code in one, make the same change in the other:

```bash
diff -r single-service/backend/src/app/core/telemetry multi-service/shared/telemetry
diff -r single-service/frontend/src multi-service/frontend/src
```

Expect differences in import paths (`app.core.telemetry` vs `shared.telemetry`), the changes listed in the shared README, and the per-service API client in `multi-service/frontend/src/core/api/`. Anything else is drift.
