import { useState } from "react";
import { Link, useParams } from "react-router";
import QuestionCard from "../components/QuestionCard";
import QueryState from "../components/QueryState";
import { useCheckAnswer, useSkillQuestions } from "../hooks/useQuestions";
import type { Answer, AnswerCheck } from "../types/question";

export default function QuestionsPage() {
  const { skillId = "" } = useParams();
  const [index, setIndex] = useState(0);
  const [saved, setSaved] = useState<Record<string, { answer: Answer; check: AnswerCheck }>>({});
  const mutation = useCheckAnswer();

  return (
    <>
      <p>
        <Link to={`/skills/${skillId}`}>‹ Back to skill</Link>
      </p>
      <h1>Sample questions</h1>
      <QueryState query={useSkillQuestions(skillId)}>
        {(questions) => {
          if (questions.length === 0) return <p>There are no questions for this skill yet.</p>;
          const question = questions[Math.min(index, questions.length - 1)];
          const go = (to: number) => {
            mutation.reset();
            setIndex(to);
          };
          return (
            <>
              <p>
                Question {index + 1} of {questions.length}
              </p>
              <QuestionCard
                key={question.id}
                question={question}
                saved={saved[question.id]}
                busy={mutation.isPending}
                serverError={mutation.error?.message ?? null}
                onSubmit={(answer) =>
                  mutation.mutate(
                    { questionId: question.id, answer },
                    { onSuccess: (check) => setSaved((s) => ({ ...s, [question.id]: { answer, check } })) },
                  )
                }
              />
              <div className="pager">
                <button onClick={() => go(index - 1)} disabled={index === 0}>
                  Previous
                </button>
                <button onClick={() => go(index + 1)} disabled={index >= questions.length - 1}>
                  Next
                </button>
              </div>
            </>
          );
        }}
      </QueryState>
    </>
  );
}
