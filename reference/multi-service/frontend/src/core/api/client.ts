import createClient from "openapi-fetch";

/**
 * Typed client for one backend service, reached through `/api/<service>/` on the page's own origin.
 * The dev server or nginx forwards that prefix to the service (see vite.config.ts and nginx.conf).
 * Each service gets its own client in core/api/<service>/, typed by its own contract.
 */
export function createServiceClient<Paths extends {}>(service: string) {
  return createClient<Paths>({
    // Absolute so it also works in tests, where there is no browser to resolve a relative URL.
    baseUrl: new URL(`/api/${service}`, window.location.origin).href,
    // Look fetch up on every call, not once at import, so mocks installed by tests (MSW) apply.
    fetch: (request) => globalThis.fetch(request),
  });
}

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

/** Every service returns errors as `{ detail: string }` (ErrorResponse in its contract). */
function errorMessage(error: unknown, status: number): string {
  if (typeof error === "object" && error !== null && "detail" in error) {
    const { detail } = error as { detail?: unknown };
    if (typeof detail === "string") return detail;
  }
  return `Request failed with status ${status}`;
}
