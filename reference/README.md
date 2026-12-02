# References

Each folder is a complete, working backend. Copy the one that matches what you are building; don't mix them.

Inside every deployable, code is organized **by feature**: one folder per feature (`greetings/`: router, service, schemas), with shared infrastructure in `core/`. See [single-service/README.md](single-service/README.md#architecture).

| Reference | Use when building... | Shape |
| --- | --- | --- |
| [single-service/](single-service/) | One application, deployed as one or more images built from the same code | One `src/app/`; telemetry in `src/app/core/telemetry/` |
| [multi-service/](multi-service/) | Several independently deployed services, each with its own codebase | One `src/app/` per service; telemetry in `shared/` as an installable package |

Both use the same telemetry design: same modules, same public API (`setup_telemetry`, `shutdown_telemetry`, `instrument`, `get_logger`, ...). The only difference is where it lives. [multi-service/shared/README.md](multi-service/shared/README.md) lists the few changes sharing requires.

The copies are kept separate on purpose, so each reference can be copied on its own. When changing telemetry in one, make the same change in the other:

```bash
diff -r single-service/src/app/core/telemetry multi-service/shared/telemetry
```

Expect differences in import paths (`app.core.telemetry` vs `shared.telemetry`) and the changes listed in the shared README. Anything else is drift.
