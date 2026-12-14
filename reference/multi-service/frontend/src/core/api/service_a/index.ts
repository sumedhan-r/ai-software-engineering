import { createServiceClient } from "../client";
import type { components, paths } from "./schema";

/** service_a's API, typed by ../../../../../contract/service_a.openapi.yaml. */
export const serviceA = createServiceClient<paths>("service_a");

export type ServiceASchemas = components["schemas"];
