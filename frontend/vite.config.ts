import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const target = process.env.API_PROXY_TARGET ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  // The browser calls the same origin; Vite forwards to FastAPI, so no CORS setup is needed.
  server: { proxy: { "/api": target, "/health": target, "/ready": target } },
  test: { environment: "jsdom" },
});

