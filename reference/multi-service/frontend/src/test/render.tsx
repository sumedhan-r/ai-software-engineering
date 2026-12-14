import { QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactElement } from "react";

import { createQueryClient } from "../core/query-client";

/** Render with the same providers as main.tsx, a fresh cache, and a user to type and click. */
export function renderWithProviders(ui: ReactElement) {
  const user = userEvent.setup();
  const result = render(
    <QueryClientProvider client={createQueryClient()}>{ui}</QueryClientProvider>,
  );
  return { user, ...result };
}
