import { cleanup, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../src/App";

const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const math = { id: "m", slug: "mathematics", name: "Mathematics" };
const skill = (id: string, name: string) => ({ id, topic_id: "t1", slug: id, name, description: `About ${name}` });
const integers = skill("int", "Integer operations");
const variables = skill("var", "Variables");
const distribute = skill("dist", "Distributive property");

const routes: Record<string, unknown> = {
  "/api/v1/auth/refresh": { access_token: "token" },
  "/api/v1/auth/me": { id: "1", email: "ana@example.com", full_name: "Ana", role: "student" },
  "/api/v1/subjects": [math, { id: "p", slug: "physics", name: "Physics" }],
  "/api/v1/subjects/m": { ...math, topic_count: 2, skill_count: 3 },
  "/api/v1/subjects/m/topics": [
    { id: "t1", subject_id: "m", name: "Arithmetic" },
    { id: "t2", subject_id: "m", name: "Algebra" },
  ],
  "/api/v1/topics/t1/skills": [integers],
  "/api/v1/topics/t2/skills": [variables, distribute],
  "/api/v1/skills/dist": {
    ...distribute,
    topic: { id: "t2", name: "Algebra" },
    subject: math,
  },
  "/api/v1/skills/dist/prerequisites": [variables],
  "/api/v1/skills/dist/prerequisites?transitive=true": [integers, variables],
};

beforeEach(() => {
  vi.stubGlobal("fetch", async (path: string) => (path in routes ? reply(routes[path]) : reply({ detail: "Not found" }, 404)));
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("lists the subjects returned by the API", async () => {
  window.history.pushState({}, "", "/subjects");
  render(<App />);
  expect(await screen.findByRole("link", { name: "Mathematics" })).toBeTruthy();
  expect(screen.getByRole("link", { name: "Physics" })).toBeTruthy();
});

test("shows each topic with its own skills", async () => {
  window.history.pushState({}, "", "/subjects/m");
  render(<App />);
  expect(await screen.findByText("2 topics, 3 skills")).toBeTruthy();
  const algebra = (await screen.findByRole("heading", { name: "Algebra" })).closest("section")!;
  expect(await within(algebra).findByRole("link", { name: "Distributive property" })).toBeTruthy();
  expect(within(algebra).queryByRole("link", { name: "Integer operations" })).toBeNull();
});

test("shows a skill with its subject, topic and prerequisites in order", async () => {
  window.history.pushState({}, "", "/skills/dist");
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Distributive property" })).toBeTruthy();
  expect(screen.getByRole("link", { name: "Mathematics" })).toBeTruthy();
  expect(screen.getByText("Algebra", { exact: false })).toBeTruthy();
  const items = await screen.findAllByRole("listitem");
  expect(items.map((item) => item.textContent)).toEqual(["Integer operations", "Variables (required directly)"]);
});

test("shows an error for a skill that does not exist", async () => {
  window.history.pushState({}, "", "/skills/nope");
  render(<App />);
  expect((await screen.findByRole("alert")).textContent).toContain("Not found");
});
