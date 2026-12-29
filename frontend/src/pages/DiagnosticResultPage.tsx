import { Link, useParams } from "react-router";
import QueryState from "../components/QueryState";
import { useDiagnosticResult } from "../hooks/useDiagnostic";
import type { SkillResult, SkillStatus } from "../types/diagnostic";

const label: Record<SkillStatus, string> = {
  demonstrated: "Understanding shown",
  developing: "Still developing",
  needs_attention: "Needs attention",
  not_assessed: "Not assessed",
};

const finding = {
  expression_specific:
    "A simpler follow-up question using plain numbers was answered correctly, so the difficulty seems to be with algebraic expressions rather than with the arithmetic.",
  basic_difficulty:
    "A simpler follow-up question using plain numbers was also missed, so the difficulty may start with the basic idea.",
};

function SkillRow({ skill }: { skill: SkillResult }) {
  return (
    <li>
      <h2>
        <Link to={`/skills/${skill.skill_id}`}>{skill.name}</Link>
      </h2>
      <p>
        <strong>{label[skill.status]}</strong>
        {skill.answered > 0 && ` · ${skill.correct} of ${skill.answered} answered correctly`}
      </p>
      {skill.status === "not_assessed" && <p>There are not enough questions for this skill yet.</p>}
      {skill.suspected.map((s) => (
        <p key={s.family}>
          Possible pattern: {s.descriptions.join(" ")}
          {s.follow_up && <> {finding[s.follow_up.finding]}</>}
        </p>
      ))}
    </li>
  );
}

export default function DiagnosticResultPage() {
  const { id = "" } = useParams();
  return (
    <QueryState query={useDiagnosticResult(id)}>
      {(result) => {
        const assessed = result.skills.length - result.summary.not_assessed;
        return (
          <>
            <h1>Your results</h1>
            <p>
              You showed understanding in {result.summary.demonstrated} of {assessed} assessed skills. This shows
              what you know today. It is not a grade.
            </p>
            <ul className="plain">
              {result.skills.map((skill) => (
                <SkillRow key={skill.skill_id} skill={skill} />
              ))}
            </ul>
          </>
        );
      }}
    </QueryState>
  );
}
