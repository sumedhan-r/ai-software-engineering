import { createServiceClient } from "../client";
import type { components, paths } from "./schema";

/** greetings_service's API, typed by ../../../../../contract/greetings_service.openapi.yaml. */
export const greetingsService = createServiceClient<paths>("greetings_service");

export type GreetingsServiceSchemas = components["schemas"];
