import { setupServer } from "msw/node";

/** Fake backend for tests. Starts with no routes: each test adds the responses it needs with server.use(). */
export const server = setupServer();
