import { QueryClient } from "@tanstack/react-query";

import { ApiError } from "./api/client";

/** One cache for all server data in the app. Tests create their own so no state leaks between them. */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Reuse a fetched result for 30s before refetching it in the background.
        staleTime: 30_000,
        // A 4xx will fail the same way again; only retry network errors and 5xx.
        retry: (failureCount, error) =>
          !(error instanceof ApiError && error.status < 500) && failureCount < 2,
      },
    },
  });
}
