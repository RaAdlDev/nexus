import { Link } from "react-router";
import { useAuth } from "../hooks/useAuth";

export default function HomePage() {
  const { user } = useAuth();
  return (
    <>
      <h1>Welcome, {user?.full_name}</h1>
      <p>You are signed in as a {user?.role}.</p>
      <p>
        <Link to="/subjects">Browse subjects and skills</Link>
      </p>
    </>
  );
}
