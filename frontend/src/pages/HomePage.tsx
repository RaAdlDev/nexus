import { useAuth } from "../hooks/useAuth";

export default function HomePage() {
  const { user } = useAuth();
  return (
    <>
      <h1>Welcome, {user?.full_name}</h1>
      <p>You are signed in as a {user?.role}.</p>
      <p>Subjects and skills arrive in Stage 3.</p>
    </>
  );
}
