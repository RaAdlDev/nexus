import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import App from "../src/App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const respond = (failing: string[]) =>
  vi.stubGlobal("fetch", async (path: string) => new Response("{}", { status: failing.includes(path) ? 503 : 200 }));

test("shows both services as connected", async () => {
  respond([]);
  render(<App />);
  expect(await screen.findAllByText("Connected")).toHaveLength(2);
});

test("shows the database as unavailable while the API is up", async () => {
  respond(["/ready"]);
  render(<App />);
  expect(await screen.findByText("Unavailable")).toBeTruthy();
  expect(await screen.findByText("Connected")).toBeTruthy();
});
