# Frontend

Agent: read this before writing or reviewing frontend (React + TypeScript) code.

The worked example is [reference/single-service/frontend/](../../reference/single-service/frontend/): its README gives the stack, folder layout and how to add a feature. This guide gives the rules that code follows, and why.

---

## Rules

**FE-1 — Server data is fetched by a feature hook, never by a component.**
Rule: every backend call lives in a hook in the feature folder (`useGreeting`), built on TanStack Query (`useQuery` for reads, `useMutation` for writes). Components call the hook.
Why: hand-written `useEffect` + `fetch` gets loading, errors, caching, retries, race conditions and request cancellation wrong in different ways each time. The hook keeps one way of doing it and gives components a plain `{ data, error, isFetching }`.
In code: `fetch(`, `api.GET(` or `useEffect` that loads data inside a component file is a violation.

**FE-2 — Types for API data come from the contract.**
Rule: request and response types are taken from the generated `schema.d.ts` (`components["schemas"]["X"]`). Never declare them by hand, and never edit the generated file.
Why: a hand-written type keeps compiling after the backend changes, so the break shows up in production instead of in `tsc`.
In code: an `interface` or `type` that repeats the fields of a backend schema is a violation. Changing the API follows [contract/README.md](../../reference/single-service/contract/README.md#workflow): backend → `export_openapi.py` → `npm run gen:api` → fix type errors, all in one PR.

**FE-3 — Keep server data in the query cache; don't copy it into state.**
Rule: use the hook's `data` directly. Do not `useState` + `useEffect` to copy it.
Why: the copy goes stale when the cache refetches, and the two disagree.
In code: `const [x, setX] = useState(data)` or a `useEffect` that calls a setter with query data is a violation.

**FE-4 — Put state in the smallest place that works, and don't store what you can compute.**
Rule, in order of preference:
1. Computed from props or other state during render (`const fullName = first + " " + last`): not state at all.
2. `useState` in the one component that uses it.
3. Lifted to the nearest common parent and passed down as props, when siblings need it.
4. Context, only for app-wide values that change rarely (theme, signed-in user).

Why: every extra copy of a value is something that can get out of sync, and state higher than needed re-renders more of the tree.
In code: state that is always derivable from other state, or context used to avoid passing a prop one or two levels, is a violation.

**FE-5 — `useEffect` is only for syncing with something outside React.**
Rule: use effects for subscriptions, timers, browser APIs and third-party widgets. Respond to user actions in event handlers; compute values during render.
Why: effects run after render, so using them for logic causes extra renders, flicker and loops. Most `useEffect`s written by beginners (and agents) are not needed.
In code: an effect whose only job is to set state from props or other state, or to react to a click or submit, is a violation. Effects that subscribe must return a cleanup function.

**FE-6 — Features talk to each other through `index.ts`.**
Rule: a feature imports another feature only through its `index.ts`. Code moves to `core/` only when a second feature needs it (see [DP-4](../principles/design-philosophy.md)).
Why: the same boundary as the backend's "call another feature's service, never its router". A feature can then change its internals without breaking others.
In code: an import like `features/other/SomeFile` from outside `features/other/` is a violation.

**FE-7 — Use semantic HTML, so the page works for everyone and is easy to test.**
Rule: use `<button>` for actions, `<a href>` for navigation, `<form onSubmit>` for forms, a `<label>` for every input, and `role="alert"` for error messages.
Why: screen readers, the keyboard and the browser's own behaviour (Enter submits, Tab moves focus) work for free. Tests find elements the same way users do (FE-8).
In code: `<div onClick>` or `<span onClick>`, an input without a label, or a clickable element that can't be reached with Tab is a violation.

**FE-8 — Test what the user sees, with the network faked.**
Rule: render the component, act with `userEvent` (type, click), and assert on what is on screen. Find elements by role or label (`getByRole`, `getByLabelText`). Fake the backend with MSW handlers whose bodies `satisfies` the contract types.
Why: tests that check behaviour survive refactors; tests that check state, hooks or class names break on every change while missing real bugs. Faking at the network level exercises the real client, hook and cache.
In code: mocking your own hooks or modules (`vi.mock("./useX")`), `getByTestId` where a role or label exists, or asserting on CSS class names is a violation.

**FE-9 — Lists get a stable `key` from the data.**
Rule: `items.map((item) => <Row key={item.id} ... />)`. Use the id the backend returns.
Why: React uses the key to match rows between renders. An array index as key mixes up rows (and their input values) when the list is reordered, filtered or inserted into.
In code: `key={index}` on a list that can change order or length is a violation.

**FE-10 — Nothing secret goes into the frontend.**
Rule: anything the frontend can read, including `VITE_*` environment variables, is shipped to every user's browser. Secrets, API keys and connection strings stay in the backend.
Why: the built JavaScript is public; anyone can open it in dev tools.
In code: a key, token or password in frontend source or in a `VITE_*` variable is a violation. If the frontend needs a third-party API with a secret, the backend calls it instead.

**FE-11 — The browser only calls its own origin.**
Rule: API calls use the relative `/api` prefix through the generated client. The dev server or nginx forwards to the backend.
Why: no hosts hard-coded per environment, and no CORS to configure or get wrong.
In code: a hard-coded `http://localhost:8000` or production hostname in frontend source, or CORS middleware added to the backend for the app's own frontend, is a violation.

**FE-12 — Styles live next to their component.**
Rule: component styles go in `Component.module.css` next to `Component.tsx`. `index.css` holds only the reset and design tokens (CSS variables such as colours and spacing).
Why: CSS Modules scope class names to the component, so styles from one feature can't break another, and deleting a component deletes its styles.
In code: component-specific classes in `index.css`, or a colour (or any value used across components) written as a literal instead of a token, is a violation.

---

## Don't

- Do not fetch data in `useEffect`; use a feature query hook (FE-1).
- Do not edit `schema.d.ts` or hand-write types for API data (FE-2).
- Do not add `any`, `as` casts or `!` to silence a type error from the API types; the error usually means the contract changed.
- Do not add a library for something React, the browser or the existing stack already does (state management, HTTP client, CSS framework) without a decision recorded in the project.
- Do not disable a lint rule (`rules-of-hooks`, `exhaustive-deps`) to make code pass; fix the code.

## Before opening a PR

From the frontend folder, all must pass:

```bash
npm run lint && npm run typecheck && npm test && npm run check:api && npm run format:check
```
