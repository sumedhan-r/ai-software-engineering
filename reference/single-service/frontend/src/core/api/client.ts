import createClient from "openapi-fetch";

import type { components, paths } from "./schema";

/** Typed backend client: paths, parameters and bodies are checked against ../contract/openapi.yaml. */
export const api = createClient<paths>({
  // Same origin as the page; the dev server or nginx forwards /api to the backend (see vite.config.ts).
  // Absolute so it also works in tests, where there is no browser to resolve a relative URL.
  baseUrl: new URL("/api", window.location.origin).href,
  // Look fetch up on every call, not once at import, so mocks installed by tests (MSW) apply.
  fetch: (request) => globalThis.fetch(request),
});

/** Body of a backend error, as declared in the contract. */
export type ErrorResponse = components["schemas"]["ErrorResponse"];

/** A request the backend answered with a non-2xx status. */
export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/**
 * Return the body of a successful response, or throw ApiError carrying the backend's `detail` message.
 * openapi-fetch returns errors instead of throwing them; data-fetching hooks need a throw to enter
 * their error state, so every call goes through this.
 */
export async function unwrap<T>(
  call: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  const { data, error, response } = await call;
  if (!response.ok) {
    throw new ApiError(response.status, errorMessage(error, response.status));
  }
  return data as T;
}

function errorMessage(error: unknown, status: number): string {
  if (typeof error === "object" && error !== null && "detail" in error) {
    const { detail } = error as Partial<ErrorResponse>;
    if (typeof detail === "string") return detail;
  }
  return `Request failed with status ${status}`;
}
