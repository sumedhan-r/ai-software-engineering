import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Where `npm run dev` forwards each service's API calls. Ports match compose.yaml; override to point elsewhere.
const services: Record<string, string> = {
  greetings_service: process.env.GREETINGS_SERVICE_URL ?? "http://localhost:8001",
};

// The browser calls /api/<service>/... on its own origin, so there is no CORS to configure.
// The dev server forwards each prefix to its service with the prefix removed,
// the same as nginx does in Docker (nginx.conf).
const proxy = Object.fromEntries(
  Object.entries(services).map(([service, target]) => [
    `/api/${service}`,
    {
      target,
      changeOrigin: true,
      rewrite: (path: string) => path.replace(new RegExp(`^/api/${service}`), ""),
    },
  ]),
);

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
  },
});
