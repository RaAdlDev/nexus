import { useState } from "react";
import { z } from "zod";
import type { Answer, AnswerCheck, Question } from "../types/question";
import MathText from "./MathText";
import MultipleChoice from "./MultipleChoice";
import NumericInput from "./NumericInput";

const decimal = z.string().trim().regex(/^-?\d+(\.\d+)?$/, "Enter a number, such as 12 or -3.5.");

interface Props {
  question: Question;
  saved?: { answer: Answer; check: AnswerCheck };
  busy: boolean;
  serverError: string | null;
  onSubmit: (answer: Answer) => void;
  submitLabel?: string;
  busyLabel?: string;
}

/** Remount with key={question.id} so each question starts with its own state. */
export default function QuestionCard({
  question,
  saved,
  busy,
  serverError,
  onSubmit,
  submitLabel = "Check answer",
  busyLabel = "Checking…",
}: Props) {
  const [option, setOption] = useState<string | null>(saved?.answer.option_id ?? null);
  const [value, setValue] = useState(saved?.answer.value ?? "");
  const [unit, setUnit] = useState(saved?.answer.unit ?? "");
  const [problem, setProblem] = useState("");
  const check = saved?.check;

  function submit() {
    if (question.type === "multiple_choice") {
      if (!option) return setProblem("Choose an answer first.");
      setProblem("");
      return onSubmit({ option_id: option });
    }
    const parsed = decimal.safeParse(value);
    if (!parsed.success) return setProblem(parsed.error.issues[0].message);
    if (question.requires_unit && !unit.trim()) return setProblem("Enter the unit.");
    setProblem("");
    onSubmit({ value: parsed.data, unit: question.requires_unit ? unit.trim() : undefined });
  }

  return (
    <article>
      <p className="prompt">
        <MathText text={question.prompt} />
      </p>
      {question.type === "multiple_choice" ? (
        <MultipleChoice
          options={question.options}
          selected={option}
          onSelect={setOption}
          locked={!!check}
          correctId={check?.correct_option_id ?? null}
        />
      ) : (
        <NumericInput
          value={value}
          unit={unit}
          requiresUnit={question.requires_unit}
          onChange={(v, u) => (setValue(v), setUnit(u))}
          locked={!!check}
        />
      )}

      {!check && <button onClick={submit} disabled={busy}>{busy ? busyLabel : submitLabel}</button>}
      {(problem || serverError) && <p role="alert">{problem || serverError}</p>}

      {check && (
        <section className="result" data-correct={check.is_correct} aria-live="polite">
          <h2>{check.is_correct ? "Correct" : "Not quite"}</h2>
          {check.message && <p>{check.message}</p>}
          {check.feedback && (
            <p>
              <MathText text={check.feedback} />
            </p>
          )}
          {!check.is_correct && check.correct_answer && (
            <p>
              Correct answer: {check.correct_answer} {check.unit}
            </p>
          )}
          <p>
            <MathText text={check.explanation} />
          </p>
        </section>
      )}
    </article>
  );
}