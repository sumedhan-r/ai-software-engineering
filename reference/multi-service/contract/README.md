# contract

One OpenAPI file per service, `<service>.openapi.yaml`: the API between that service and `../frontend/`.

Works the same as in [single-service/contract](../../single-service/contract/README.md): generated from the service (code-first), committed, never edited by hand, and checked for drift on both sides.

| Step | Where | Command |
| --- | --- | --- |
| Regenerate after an API change | `../greetings_service/` | `python scripts/export_openapi.py` |
| Regenerate frontend types | `../frontend/` | `npm run gen:api` |
| Backend drift check | `../greetings_service/` | `pytest` (`tests/contract/test_openapi.py`) |
| Frontend drift check | `../frontend/` | `npm run check:api` |

Paths have no `/api/<service>` prefix; nginx and the dev server add it in front of each service.
