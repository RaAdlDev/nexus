import { useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import AuthPage from "./pages/AuthPage";
import HomePage from "./pages/HomePage";
import StatusPage from "./pages/StatusPage";
import * as authService from "./services/auth-service";

function Navigation() {
  const { user, setUser } = useAuth();
  const [failed, setFailed] = useState(false);

  // Stay signed in on screen if the server could not end the session.
  const logout = () =>
    authService.logout().then(
      () => {
        setFailed(false);
        setUser(null);
      },
      () => setFailed(true),
    );

  return (
    <nav>
      <strong>NEXUS</strong>
      <Link to="/">Home</Link>
      <Link to="/status">Status</Link>
      {user && <button onClick={logout}>Log out</button>}
      {failed && <span role="alert">Could not log out. Try again.</span>}
    </nav>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navigation />
        <main>
          <Routes>
            <Route path="/login" element={<AuthPage key="login" mode="login" />} />
            <Route path="/register" element={<AuthPage key="register" mode="register" />} />
            <Route path="/status" element={<StatusPage />} />
            <Route element={<ProtectedRoute />}>
              <Route path="*" element={<HomePage />} />
            </Route>
          </Routes>
        </main>
      </BrowserRouter>
    </AuthProvider>
  );
}

