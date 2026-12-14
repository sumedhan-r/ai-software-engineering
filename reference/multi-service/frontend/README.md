# frontend

React + TypeScript single-page app that calls every backend service through a typed client generated from that service's contract in [`../contract/`](../contract/).

Same stack, layout and rules as [single-service/frontend](../../single-service/frontend/README.md), which also explains the React basics shown in the code. Read that first; this file lists only what differs.

```bash
# from reference/multi-service/frontend/  (Node 24: see .nvmrc)
npm install
npm run dev     # http://localhost:5173; forwards /api/greetings_service to :8001 (start greetings_service too)
npm test && npm run lint && npm run typecheck && npm run check:api
```

## One client per service

```
src/core/api/
  client.ts               # createServiceClient(), ApiError, unwrap(): shared by every service
  greetings_service/
    schema.d.ts           # GENERATED from ../contract/greetings_service.openapi.yaml: never edit
    index.ts              # greetingsService client + GreetingsServiceSchemas type
```

Each service gets its own client and types, so two services can both have a `/health` path or a `GreetingResponse` schema without clashing. Feature hooks import the client of the service they call (`useGreeting.ts` uses `greetingsService`).

## Adding a service

1. `src/core/api/<service>/index.ts`: copy `greetings_service/index.ts` and rename.
2. `package.json`: append the service to `gen:api` and `check:api`: `&& openapi-typescript ../contract/<service>.openapi.yaml -o src/core/api/<service>/schema.d.ts` (add `--check` for `check:api`). Then `npm run gen:api`.
3. `vite.config.ts`: add it to `services` (local URL).
4. `nginx.conf`: copy the `location /api/greetings_service/` block.
5. `../compose.yaml`: add it to `web`'s `depends_on`.
