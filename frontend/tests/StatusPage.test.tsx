import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import StatusPage from "../src/pages/StatusPage";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const respond = (failing: string[]) =>
  vi.stubGlobal("fetch", async (path: string) => new Response("{}", { status: failing.includes(path) ? 503 : 200 }));

test("shows both services as connected", async () => {
  respond([]);
  render(<StatusPage />);
  expect(await screen.findAllByText("Connected")).toHaveLength(2);
});

test("shows the database as unavailable while the API is up", async () => {
  respond(["/ready"]);
  render(<StatusPage />);
  expect(await screen.findByText("Unavailable")).toBeTruthy();
  expect(await screen.findByText("Connected")).toBeTruthy();
});
