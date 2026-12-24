import { type FormEvent, useState } from "react";
import { Link, Navigate } from "react-router";
import { z } from "zod";
import { useAuth } from "../hooks/useAuth";
import * as authService from "../services/auth-service";

const credentials = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(8, "Use at least 8 characters.").max(128, "Use at most 128 characters."),
});
const registration = credentials.extend({ full_name: z.string().trim().min(1, "Enter your name.").max(100) });

export default function AuthPage({ mode }: { mode: "login" | "register" }) {
  const { user, loading, setUser } = useAuth();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const isRegister = mode === "register";

  if (loading) return <p>Loading…</p>;
  if (user) return <Navigate to="/" replace />;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    const parsed = (isRegister ? registration : credentials).safeParse(values);
    if (!parsed.success) return setError(parsed.error.issues[0].message);
    setBusy(true);
    setError("");
    try {
      const data = parsed.data as z.infer<typeof registration>;
      setUser(isRegister ? await authService.register(data) : await authService.login(data.email, data.password));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Something went wrong. Try again.");
      setBusy(false);
    }
  }

  const title = isRegister ? "Create account" : "Log in";
  return (
    <>
      <h1>{title}</h1>
      <form onSubmit={submit} noValidate>
        {isRegister && (
          <label>
            Full name
            <input name="full_name" autoComplete="name" />
          </label>
        )}
        <label>
          Email
          <input name="email" type="email" autoComplete="email" />
        </label>
        <label>
          Password
          <input name="password" type="password" autoComplete={isRegister ? "new-password" : "current-password"} />
        </label>
        {error && <p role="alert">{error}</p>}
        <button disabled={busy}>{title}</button>
      </form>
      <p>
        {isRegister ? "Already registered? " : "New to NEXUS? "}
        <Link to={isRegister ? "/login" : "/register"}>{isRegister ? "Log in" : "Create account"}</Link>
      </p>
    </>
  );
}
