import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../src/App";

const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const ref = (id: string, name: string) => ({ id, slug: id, name });
const integers = ref("int", "Integer operations");
const distribute = ref("dist", "Distributive property");
const multi = ref("multi", "Multi-step equations");
const noEvidence = { answered: 0, correct: 0, assessed_at: null, findings: [] };

const step = (skill: ReturnType<typeof ref>, order: number, status: string, extra: object = {}) => ({
  skill, order, status, locked: false, action: "none", blocked_by: [], reason: "", evidence: noEvidence, ...extra,
});

const inProgress = {
  target_skill: multi, state: "in_progress", recommended_skill: distribute,
  reason: "0 of 3 questions answered correctly in your last check. Possible pattern: Multiplies only one term.",
  steps: [
    step(integers, 0, "demonstrated", { reason: "You showed understanding of this skill." }),
    step(distribute, 1, "needs_attention", { action: "study", reason: "0 of 3 questions answered correctly in your last check." }),
    step(multi, 2, "not_assessed", { locked: true, action: "wait", blocked_by: [distribute], reason: "Learn Distributive property first." }),
  ],
  activities: [
    { type: "learn", skill: distribute, title: "Learn Distributive property", description: "Start with the basic idea, using plain numbers.", focus: ["Multiplies only one term."] },
    { type: "practice", skill: distribute, title: "Practise Distributive property", description: "Exercises that target the mistakes in your answers.", focus: [] },
  ],
};
const notStarted = {
  target_skill: multi, state: "not_started", recommended_skill: multi, reason: "You have not checked what you know yet.",
  steps: [step(integers, 0, "not_assessed", { action: "assess" }), step(multi, 1, "not_assessed", { locked: true, action: "wait", blocked_by: [integers] })],
  activities: [{ type: "assess", skill: multi, title: "Check what you know", description: "A short check shows which skills on this path you already know.", focus: [] }],
};
const complete = { ...inProgress, state: "complete", recommended_skill: null, reason: null, activities: [], steps: [step(integers, 0, "demonstrated"), step(multi, 1, "demonstrated")] };
const diagnostic = {
  id: "d1", target_skill_id: "multi", status: "in_progress", phase: "question", is_follow_up: false,
  progress: { skills_total: 2, skill_position: 1, questions_answered: 0, current_skill: integers },
  question: { id: "q1", skill_id: "int", type: "multiple_choice", prompt: "First question", difficulty: 1, requires_unit: false, options: [{ id: "a", text: "A" }, { id: "b", text: "B" }] },
};

let path: unknown;
let posts: string[];

beforeEach(() => {
  path = inProgress;
  posts = [];
  window.history.pushState({}, "", "/skills/multi/path");
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    if (url.endsWith("/auth/refresh")) return reply({ access_token: "token" });
    if (url.endsWith("/auth/me")) return reply({ id: "1", email: "a@example.com", full_name: "Ana", role: "student" });
    if (url === "/api/v1/learning-paths/multi") return reply(path);
    if (init?.method === "POST") {
      posts.push(url);
      return reply(diagnostic, 201);
    }
    if (url === "/api/v1/diagnostics/d1") return reply(diagnostic);
    return reply({ detail: "Not found" }, 404);
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows the next step with its activities and the whole path in order", async () => {
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Your path to Multi-step equations" })).toBeTruthy();
  const next = screen.getByRole("region", { name: "Next: Distributive property" });
  expect(within(next).getByText("Learn Distributive property")).toBeTruthy();
  expect(within(next).getByText("Multiplies only one term.", { selector: "li" })).toBeTruthy();
  expect(within(next).getByRole("link", { name: "Open the skill" }).getAttribute("href")).toBe("/skills/dist");
  expect(within(next).getByRole("link", { name: "Try the questions" }).getAttribute("href")).toBe("/skills/dist/questions");

  const items = screen.getAllByRole("listitem").filter((li) => li.closest("ol.path"));
  expect(items.map((li) => li.querySelector(".name")?.textContent)).toEqual([
    "Integer operations", "Distributive property", "Multi-step equations",
  ]);
  expect(within(items[0]).getByText("Understanding shown")).toBeTruthy();
  expect(within(items[1]).getByText("Needs attention")).toBeTruthy();
  expect(items[2].getAttribute("data-locked")).toBe("true");
  expect(within(items[2]).getByText("Learn Distributive property first.")).toBeTruthy();
});

test("a student with no results is asked to start a check, which opens the assessment", async () => {
  path = notStarted;
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Where to begin" })).toBeTruthy();
  expect(screen.getByText("does not know yet", { exact: false })).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Start the check" }));
  expect(await screen.findByText("This is not a test. Nothing is graded.")).toBeTruthy();
  expect(posts).toEqual(["/api/v1/diagnostics"]);
});

test("a finished path says so and recommends nothing", async () => {
  path = complete;
  render(<App />);
  expect(await screen.findByText("You have shown understanding of every skill on this path.", { exact: false })).toBeTruthy();
  expect(screen.queryByRole("region", { name: /Next/ })).toBeNull();
  expect(screen.queryByRole("button", { name: "Start the check" })).toBeNull();
});

test("shows the server's message when the path cannot be built", async () => {
  vi.stubGlobal("fetch", async (url: string) => {
    if (url.endsWith("/auth/refresh")) return reply({ access_token: "token" });
    if (url.endsWith("/auth/me")) return reply({ id: "1", email: "a@example.com", full_name: "Ana", role: "student" });
    return reply({ detail: "The curriculum for this skill contains a circular dependency" }, 409);
  });
  render(<App />);
  expect((await screen.findByRole("alert")).textContent).toContain("circular dependency");
});
