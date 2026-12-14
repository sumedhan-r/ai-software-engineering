import { skipToken, useQuery } from "@tanstack/react-query";

import { unwrap } from "../../core/api/client";
import { serviceA, type ServiceASchemas } from "../../core/api/service_a";

export type Greeting = ServiceASchemas["GreetingResponse"];

export interface GreetingRequest {
  name: string;
  language: string;
}

/**
 * Server state for one greeting. React Query caches it by `queryKey`, tracks loading and error,
 * and dedupes requests. Pass null to fetch nothing yet.
 */
export function useGreeting(request: GreetingRequest | null) {
  return useQuery({
    queryKey: ["greetings", request],
    queryFn: request
      ? () =>
          unwrap(
            serviceA.GET("/greetings/{name}", {
              params: { path: { name: request.name }, query: { language: request.language } },
            }),
          )
      : skipToken,
  });
}
