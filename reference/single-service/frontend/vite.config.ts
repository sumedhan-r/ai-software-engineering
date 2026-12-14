import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// Where `npm run dev` forwards API calls. Override to point at another backend.
const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";

// The browser calls /api/... on its own origin, so there is no CORS to configure.
// The dev server forwards those calls to the backend without the /api prefix,
// the same as nginx does in Docker (../docker/web.nginx.conf).
const proxy = {
  "/api": {
    target: backendUrl,
    changeOrigin: true,
    rewrite: (path: string) => path.replace(/^\/api/, ""),
  },
};

export default defineConfig({
  plugins: [react()],
  server: { proxy },
  preview: { proxy },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
  },
});
