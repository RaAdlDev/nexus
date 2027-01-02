import { QueryClient, QueryClientProvider, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router";
import ProtectedRoute from "./components/ProtectedRoute";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import AuthPage from "./pages/AuthPage";
import DiagnosticPage from "./pages/DiagnosticPage";
import DiagnosticResultPage from "./pages/DiagnosticResultPage";
import HomePage from "./pages/HomePage";
import LearningPathPage from "./pages/LearningPathPage";
import QuestionsPage from "./pages/QuestionsPage";
import SkillPage from "./pages/SkillPage";
import StatusPage from "./pages/StatusPage";
import SubjectPage from "./pages/SubjectPage";
import SubjectsPage from "./pages/SubjectsPage";
import { ApiError } from "./services/api-client";
import * as authService from "./services/auth-service";

function Navigation() {
  const { user, setUser } = useAuth();
  const [failed, setFailed] = useState(false);
  const queryClient = useQueryClient();


  const logout = () =>
    authService.logout().then(
      () => {
        setFailed(false);
        queryClient.clear(); 
        setUser(null);
      },
      () => setFailed(true),
    );

  return (
    <nav>
      <Link to="/" className="brand">
        Nexus
      </Link>
      {user && <Link to="/subjects">Subjects</Link>}
      <Link to="/status">Status</Link>
      {user && (
        <button className="secondary small" onClick={logout}>
          Log out
        </button>
      )}
      {failed && <span role="alert">Could not log out. Try again.</span>}
    </nav>
  );
}

const createQueryClient = () =>
  new QueryClient({
    defaultOptions: {
      queries: { retry: (count, error) => !(error instanceof ApiError && error.status < 500) && count < 2 },
    },
  });

export default function App() {
  const [queryClient] = useState(createQueryClient);
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Navigation />
          <main>
            <Routes>
              <Route path="/login" element={<AuthPage key="login" mode="login" />} />
              <Route path="/register" element={<AuthPage key="register" mode="register" />} />
              <Route path="/status" element={<StatusPage />} />
              <Route element={<ProtectedRoute />}>
                <Route path="/subjects" element={<SubjectsPage />} />
                <Route path="/subjects/:subjectId" element={<SubjectPage />} />
                <Route path="/skills/:skillId" element={<SkillPage />} />
              <Route path="/diagnostics/:id" element={<DiagnosticPage />} />
              <Route path="/diagnostics/:id/result" element={<DiagnosticResultPage />} />
              <Route path="/skills/:skillId/questions" element={<QuestionsPage />} />
              <Route path="/skills/:skillId/path" element={<LearningPathPage />} />
                <Route path="*" element={<HomePage />} />
              </Route>
            </Routes>
          </main>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}
