# frontend

React + TypeScript single-page app, built with Vite. Talks to the backend only through the typed client generated from [`../contract/openapi.yaml`](../contract/).

## Quick start

```bash
# from reference/single-service/frontend/  (Node 24: see .nvmrc)
npm install
npm run dev            # http://localhost:5173; start the backend too, /api is forwarded to :8000
```

| Command | Does | Backend equivalent |
| --- | --- | --- |
| `npm run dev` | Dev server with hot reload | `uvicorn --reload` |
| `npm test` / `npm run test:watch` | Vitest + Testing Library | `pytest` |
| `npm run lint` | oxlint | `ruff check` |
| `npm run format` / `format:check` | Prettier | `ruff format` |
| `npm run typecheck` | `tsc` | `mypy` |
| `npm run build` | Type check + production bundle in `dist/` | building the image |
| `npm run gen:api` / `check:api` | Regenerate / verify types from the contract | `scripts/export_openapi.py` |

## Stack

| Concern | Choice | Why |
| --- | --- | --- |
| UI | React 19 | Component model; the de facto standard |
| Language | TypeScript (5.9, pinned until openapi-typescript supports 7) | Catches contract breaks at compile time |
| Build / dev server | Vite | Fast, minimal config; the default for new React apps |
| Server state | TanStack Query | Caching, loading/error state, retries, dedupe; no hand-written `useEffect` + `fetch` |
| API client | openapi-fetch + openapi-typescript | Types generated from the contract, ~6 kB runtime |
| Styling | CSS Modules | Built into Vite, scoped per component, no library to learn |
| Tests | Vitest, Testing Library, MSW | Test what the user sees; fake the backend at the network level |
| Lint / format | oxlint, Prettier | Fast, near zero config |

## Architecture

Organized by feature, like the backend: a feature folder holds everything for that feature, and shared infrastructure lives in `core/`.

```
src/
  main.tsx                 # entry: mounts <App/> into index.html's #root, wraps it in providers
  App.tsx                  # page layout: composes features, no logic of its own
  index.css                # global styles only: reset + design tokens (CSS variables)
  core/
    api/
      schema.d.ts          # GENERATED from ../contract/openapi.yaml: never edit
      client.ts            # typed client (`api`), ApiError, unwrap()
    query-client.ts        # TanStack Query defaults (cache time, retries)
  features/
    greetings/
      index.ts             # public surface: what other code may import
      useGreeting.ts       # server state: one hook per backend call
      GreetingForm.tsx     # UI: components, local state, events
      GreetingForm.module.css
      GreetingForm.test.tsx
  test/
    setup.ts               # jest-dom matchers, fake-backend lifecycle
    server.ts              # MSW fake backend
    render.tsx             # renderWithProviders(): same providers as main.tsx
```

| Layer | Backend file | Frontend file |
| --- | --- | --- |
| Talks to the outside | `repository.py` | `useGreeting.ts` (via `core/api/client.ts`) |
| Logic + presentation | `service.py` + `router.py` | `GreetingForm.tsx` |
| Shapes | `schemas.py` | generated `schema.d.ts` (`components["schemas"][...]`) |

Rules:
- Components never call `fetch` or `api` directly; they use a feature hook (`useGreeting`), which uses `api`.
- A feature imports another feature only through its `index.ts`, never a file inside it.
- Shared code goes in `core/` once a second feature needs it, not before.
- Types for API data come from `schema.d.ts`; don't redeclare them by hand.
- To add a feature: create `src/features/<name>/` with `index.ts`, a hook per backend call, components and tests, then use it in `App.tsx`.

## React basics, and where this code shows them

Read the files in this order:

1. **`main.tsx`**: the app is a tree of components rendered into one `<div id="root">`. Providers (`QueryClientProvider`) make something available to every component below them.
2. **`App.tsx`**: a component is a function that returns JSX (HTML-like syntax). Components compose: `<GreetingForm />` is used like a tag.
3. **`GreetingForm.tsx`**:
   - **State** (`useState`): values that, when changed with their setter, re-render the component. The inputs are *controlled*: their value comes from state, and `onChange` updates it.
   - **Events**: `onSubmit`, `onChange`; `event.preventDefault()` stops the browser's own form submit.
   - **Props**: `GreetingResult` receives `request` from its parent. Data flows down via props; changes flow up via callbacks.
   - **Conditional rendering**: return different JSX for loading / error / data.
4. **`useGreeting.ts`**: a **custom hook** (a function starting with `use` that calls other hooks). It hands the fetching to TanStack Query, which returns `{ data, error, isFetching }` and re-renders the component when they change.
5. **`GreetingForm.test.tsx`**: tests act like a user (type, click) and assert on what is on screen, with MSW answering in place of the backend.

Rules of hooks (enforced by `npm run lint`): call hooks only at the top level of a component or custom hook, never inside `if`, loops or callbacks.

Next topics, when the app needs them: routing (React Router or TanStack Router), forms with many fields (React Hook Form + Zod), auth, and sending the frontend's errors and traces to the same telemetry backend.
