import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../src/App";

const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const choice = {
  id: "q1", skill_id: "s1", type: "multiple_choice", prompt: "Simplify \\(3(x+4)\\).", difficulty: 1,
  requires_unit: false,
  options: [{ id: "a", text: "\\(3x+12\\)" }, { id: "b", text: "\\(3x+4\\)" }],
};
const velocity = {
  id: "q2", skill_id: "s1", type: "numeric", prompt: "Calculate the velocity.", difficulty: 2,
  requires_unit: true, options: [],
};
let posted: { path: string; body: unknown }[];

beforeEach(() => {
  posted = [];
  window.history.pushState({}, "", "/skills/s1/questions");
  vi.stubGlobal("fetch", async (path: string, init?: RequestInit) => {
    if (path.endsWith("/refresh")) return reply({ access_token: "token" });
    if (path.endsWith("/auth/me")) return reply({ id: "1", email: "a@example.com", full_name: "Ana", role: "student" });
    if (path.endsWith("/questions")) return reply([choice, velocity]);
    if (init?.method === "POST") {
      const body = JSON.parse(String(init.body));
      posted.push({ path, body });
      return path.includes("q1")
        ? reply({
            is_correct: body.option_id === "a", message: null, feedback: "The 3 must multiply every term.",
            explanation: "Multiply each term.", correct_option_id: "a", correct_answer: null, unit: null,
          })
        : reply({ detail: "Enter a number" }, 422);
    }
    return reply({ detail: "Not found" }, 404);
  });
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("renders math, takes an answer and shows feedback", async () => {
  render(<App />);
  expect(await screen.findByText("Question 1 of 2")).toBeTruthy();
  expect(document.querySelectorAll(".katex").length).toBeGreaterThan(0);
  expect(document.body.textContent).not.toContain("\\(");

  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Choose an answer first.");
  expect(posted).toHaveLength(0);

  fireEvent.click(screen.getAllByRole("radio")[1]);
  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect(await screen.findByText("Not quite")).toBeTruthy();
  expect(screen.getByText("The 3 must multiply every term.")).toBeTruthy();
  expect(screen.getByText("✓ Correct answer", { exact: false })).toBeTruthy();
  expect(posted[0].body).toEqual({ option_id: "b" });
});

test("shows a numeric question with a unit field and validates it", async () => {
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Next" }));
  expect(await screen.findByText("Question 2 of 2")).toBeTruthy();
  expect(screen.getByText("Calculate the velocity.")).toBeTruthy();

  fireEvent.change(screen.getByLabelText("Number"), { target: { value: "abc" } });
  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect((await screen.findByRole("alert")).textContent).toContain("Enter a number");

  fireEvent.change(screen.getByLabelText("Number"), { target: { value: "20" } });
  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Enter the unit.");
  fireEvent.change(screen.getByLabelText("Unit"), { target: { value: "m/s" } });
  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Enter a number"); // the server's message is shown
  expect(posted[0].body).toEqual({ value: "20", unit: "m/s" });
});

test("keeps the result when going back to an answered question", async () => {
  render(<App />);
  fireEvent.click((await screen.findAllByRole("radio"))[0]);
  fireEvent.click(screen.getByRole("button", { name: "Check answer" }));
  expect(await screen.findByText("Correct")).toBeTruthy();
  fireEvent.click(screen.getByRole("button", { name: "Next" }));
  fireEvent.click(await screen.findByRole("button", { name: "Previous" }));
  expect(await screen.findByText("Correct")).toBeTruthy();
});
