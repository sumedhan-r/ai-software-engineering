import { screen } from "@testing-library/react";
import { http, HttpResponse } from "msw/http";
import { describe, expect, it } from "vitest";

import type { GreetingsServiceSchemas } from "../../core/api/greetings_service";
import { server } from "../../test/server";
import { renderWithProviders } from "../../test/render";
import { GreetingForm } from "./GreetingForm";
import type { Greeting } from "./useGreeting";

const GREETING_URL = "*/api/greetings_service/greetings/:name";

describe("GreetingForm", () => {
  it("shows the greeting the backend returns", async () => {
    server.use(
      http.get(GREETING_URL, ({ params, request }) => {
        const language = new URL(request.url).searchParams.get("language");
        return HttpResponse.json({
          message: `${language}: Hello, ${params.name}!`,
        } satisfies Greeting);
      }),
    );
    const { user } = renderWithProviders(<GreetingForm />);

    await user.type(screen.getByLabelText("Name"), "Ada");
    await user.click(screen.getByRole("button", { name: "Greet" }));

    expect(await screen.findByText("en: Hello, Ada!")).toBeInTheDocument();
  });

  it("shows the backend's error message", async () => {
    server.use(
      http.get(GREETING_URL, () =>
        HttpResponse.json(
          {
            detail: "No greeting for language 'xx'",
          } satisfies GreetingsServiceSchemas["ErrorResponse"],
          {
            status: 404,
          },
        ),
      ),
    );
    const { user } = renderWithProviders(<GreetingForm />);

    await user.type(screen.getByLabelText("Name"), "Ada");
    await user.clear(screen.getByLabelText("Language"));
    await user.type(screen.getByLabelText("Language"), "xx");
    await user.click(screen.getByRole("button", { name: "Greet" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("No greeting for language 'xx'");
  });

  it("can't be submitted without a name", () => {
    renderWithProviders(<GreetingForm />);

    expect(screen.getByRole("button", { name: "Greet" })).toBeDisabled();
  });
});
