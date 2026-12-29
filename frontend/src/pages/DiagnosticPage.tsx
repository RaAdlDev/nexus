import { useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router";
import QuestionCard from "../components/QuestionCard";
import QueryState from "../components/QueryState";
import { useCompleteDiagnostic, useDiagnostic, useSubmitDiagnosticAnswer } from "../hooks/useDiagnostic";

export default function DiagnosticPage() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const query = useDiagnostic(id);
  const answer = useSubmitDiagnosticAnswer(id);
  const complete = useCompleteDiagnostic(id);
  const [started, setStarted] = useState(false);

  return (
    <QueryState query={query}>
      {(state) => {
        const resultPath = `/diagnostics/${id}/result`;
        if (state.phase === "completed") return <Navigate to={resultPath} replace />;

        if (state.phase === "ready_to_complete") {
          return (
            <>
              <h1>All done</h1>
              <p>You have answered every question. Thank you for taking your time.</p>
              <button
                onClick={() => complete.mutate(undefined, { onSuccess: () => navigate(resultPath) })}
                disabled={complete.isPending}
              >
                See my results
              </button>
              {complete.isError && <p role="alert">{complete.error.message}</p>}
            </>
          );
        }

        if (!started && state.progress.questions_answered === 0) {
          return (
            <>
              <h1>Check what I know</h1>
              <p>These questions show what you already know, so NEXUS can suggest what to study next.</p>
              <ul>
                <li>This is not a test. Nothing is graded.</li>
                <li>Answer on your own, without help, so the result is useful.</li>
                <li>You will not see whether each answer is right until the end.</li>
                <li>You cannot go back to an earlier question.</li>
                <li>If you are not sure, choose the answer you think is best.</li>
              </ul>
              <button onClick={() => setStarted(true)}>Start</button>
            </>
          );
        }

        const { progress, question } = state;
        return (
          <>
            <p>
              Skill {progress.skill_position} of {progress.skills_total}
              {progress.current_skill && <>: {progress.current_skill.name}</>}
            </p>
            <progress
              aria-label="Assessment progress"
              value={progress.skill_position - 1}
              max={progress.skills_total}
            />
            <p>
              <small>{progress.questions_answered} questions answered</small>
            </p>
            {state.is_follow_up && <p>Here is one quick extra question.</p>}
            {question && (
              <QuestionCard
                key={question.id}
                question={question}
                busy={answer.isPending}
                serverError={answer.error?.message ?? null}
                submitLabel="Next"
                busyLabel="Saving…"
                onSubmit={(a) => answer.mutate({ questionId: question.id, answer: a })}
              />
            )}
            <p>
              <small>
                <Link to="/subjects">Leave for now</Link>. Your progress is saved.
              </small>
            </p>
          </>
        );
      }}
    </QueryState>
  );
}
