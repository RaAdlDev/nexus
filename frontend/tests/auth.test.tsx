import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../src/App";

const user = { id: "1", email: "ana@example.com", full_name: "Ana", role: "student" };
const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
let calls: string[];

function server(loginStatus: number) {
  calls = [];
  vi.stubGlobal("fetch", async (path: string) => {
    calls.push(path);
    if (path.endsWith("/refresh")) return reply({ detail: "Session expired" }, 401);
    if (path.endsWith("/login")) {
      return loginStatus === 200
        ? reply({ access_token: "token" })
        : reply({ detail: "Incorrect email or password" }, loginStatus);
    }
    return reply(user);
  });
}

beforeEach(() => window.history.pushState({}, "", "/"));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function submit(email: string, password: string) {
  fireEvent.change(await screen.findByLabelText("Email"), { target: { value: email } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: password } });
  fireEvent.click(screen.getByRole("button", { name: "Log in" }));
}

test("redirects to login, validates, then signs in", async () => {
  server(200);
  render(<App />);
  await submit("nonsense", "correct-horse");
  expect(screen.getByRole("alert").textContent).toBe("Enter a valid email address.");
  expect(calls.some((path) => path.endsWith("/login"))).toBe(false);
  await submit("ana@example.com", "correct-horse");
  expect(await screen.findByText("Welcome, Ana")).toBeTruthy();
});

test("shows the server message for wrong credentials", async () => {
  server(401);
  render(<App />);
  await submit("ana@example.com", "wrong-password");
  expect((await screen.findByRole("alert")).textContent).toBe("Incorrect email or password");
});
