import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../src/App";

const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const math = { id: "m", slug: "mathematics", name: "Mathematics" };
const skill = { id: "s1", topic_id: "t", slug: "variables", name: "Variables", description: "Letters stand for numbers." };
const question = (id: string, text: string) => ({
  id, skill_id: "s1", type: "multiple_choice", prompt: text, difficulty: 1, requires_unit: false,
  options: [{ id: `${id}a`, text: "Option A" }, { id: `${id}b`, text: "Option B" }],
});
const progress = (position: number, answered: number) => ({
  skills_total: 2, skill_position: position, questions_answered: answered,
  current_skill: { id: "s1", name: position === 1 ? "Integers" : "Variables" },
});
const base = { id: "d1", target_skill_id: "s1", status: "in_progress", is_follow_up: false };
const first = { ...base, phase: "question", progress: progress(1, 0), question: question("q1", "First question") };
const second = { ...base, phase: "question", progress: progress(2, 1), question: question("q2", "Second question") };
const ready = { ...base, phase: "ready_to_complete", progress: progress(2, 2), question: null };
const result = {
  session_id: "d1", target_skill_id: "s1", completed_at: "2026-12-23T12:00:00Z",
  summary: { demonstrated: 1, developing: 0, needs_attention: 1, not_assessed: 1 },
  skills: [
    { skill_id: "s0", slug: "integers", name: "Integers", status: "demonstrated", reason: null, answered: 3, correct: 3, accuracy: 1, signals: [], suspected: [] },
    {
      skill_id: "s1", slug: "variables", name: "Variables", status: "needs_attention", reason: null, answered: 3, correct: 0,
      accuracy: 0, signals: [],
      suspected: [{ family: "f", count: 3, codes: ["c"], descriptions: ["Multiplies only one term."],
        follow_up: { question_id: "p", is_correct: true, finding: "expression_specific" } }],
    },
    { skill_id: "s2", slug: "fractions", name: "Fractions", status: "not_assessed", reason: "too_few_questions", answered: 0, correct: 0, accuracy: null, signals: [], suspected: [] },
  ],
};

let current: unknown;
let posts: string[];

beforeEach(() => {
  current = first;
  posts = [];
  vi.stubGlobal("fetch", async (path: string, init?: RequestInit) => {
    if (path.endsWith("/auth/refresh")) return reply({ access_token: "token" });
    if (path.endsWith("/auth/me")) return reply({ id: "1", email: "a@example.com", full_name: "Ana", role: "student" });
    if (path === "/api/v1/skills/s1") return reply({ ...skill, topic: { id: "t", name: "Algebra" }, subject: math });
    if (path.includes("/prerequisites")) return reply([]);
    if (init?.method === "POST") {
      posts.push(path);
      if (path === "/api/v1/diagnostics") return reply(first, 201);
      if (path.endsWith("/answers")) {
        const body = JSON.parse(String(init.body));
        if (body.question_id === "boom") return reply({ detail: "That is not the current question" }, 409);
        current = body.question_id === "q1" ? second : ready;
        return reply(current);
      }
      if (path.endsWith("/complete")) return reply(result);
    }
    if (path === "/api/v1/diagnostics/d1") return reply(current);
    if (path === "/api/v1/diagnostics/d1/result") return reply(result);
    return reply({ detail: "Not found" }, 404);
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const pick = (index: number) => fireEvent.click(screen.getAllByRole("radio")[index]);
const next = () => fireEvent.click(screen.getByRole("button", { name: "Next" }));

test("the whole assessment: instructions, questions, completion and results", async () => {
  window.history.pushState({}, "", "/skills/s1");
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Check what I know" }));

  expect(await screen.findByText("This is not a test. Nothing is graded.")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Start" }));

  expect(await screen.findByText("First question")).toBeTruthy();
  expect(screen.getByText("Skill 1 of 2", { exact: false })).toBeTruthy();
  next();
  expect((await screen.findByRole("alert")).textContent).toBe("Choose an answer first.");

  pick(0);
  next();
  expect(await screen.findByText("Second question")).toBeTruthy();
  expect(screen.getByText("Skill 2 of 2", { exact: false })).toBeTruthy();
  expect(screen.queryByText("Correct")).toBeNull();// zero feedback during the assessment
  expect(screen.queryByText("Not quite")).toBeNull();

  pick(1);
  next();
  fireEvent.click(await screen.findByRole("button", { name: "See my results" }));

  expect(await screen.findByRole("heading", { name: "Your results" })).toBeTruthy();
  expect(screen.getByText("You showed understanding in 1 of 2 assessed skills.", { exact: false })).toBeTruthy();
  expect(screen.getByText("Needs attention")).toBeTruthy();
  expect(screen.getByText("Understanding shown")).toBeTruthy();
  expect(screen.getByText("There are not enough questions for this skill yet.")).toBeTruthy();
  expect(screen.getByText("Possible pattern: Multiplies only one term.", { exact: false })).toBeTruthy();
  expect(screen.getByText("seems to be with algebraic expressions", { exact: false })).toBeTruthy();
  expect(posts.filter((p) => p.endsWith("/answers"))).toHaveLength(2);
});

test("an assessment already under way resumes without the instructions", async () => {
  current = second;
  window.history.pushState({}, "", "/diagnostics/d1");
  render(<App />);
  expect(await screen.findByText("Second question")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Start" })).toBeNull();
});

test("a finished assessment goes straight to its results", async () => {
  current = { ...base, status: "completed", phase: "completed", progress: progress(2, 5), question: null };
  window.history.pushState({}, "", "/diagnostics/d1");
  render(<App />);
  expect(await screen.findByRole("heading", { name: "Your results" })).toBeTruthy();
});

test("shows the server's message when an answer is refused", async () => {
  current = { ...second, question: question("boom", "Stale question") };
  window.history.pushState({}, "", "/diagnostics/d1");
  render(<App />);
  expect(await screen.findByText("Stale question")).toBeTruthy();
  pick(0);
  next();
  expect((await screen.findByRole("alert")).textContent).toBe("That is not the current question");
});
