import { Link, useParams } from "react-router";
import MathText from "../components/MathText";
import QueryState from "../components/QueryState";
import StatusLabel from "../components/StatusLabel";
import { useDiagnosticResult } from "../hooks/useDiagnostic";
import type { SkillResult } from "../types/diagnostic";

const finding = {
  expression_specific:
    "A simpler follow-up question on the same idea was answered correctly, so the difficulty seems to be linked to the more complex form of the earlier questions rather than to the basic idea.",
  basic_difficulty:
    "A simpler follow-up question on the same idea was also missed, so the difficulty may be with the basic idea itself.",
};

function SkillRow({ skill }: { skill: SkillResult }) {
  const evidence = skill.evidence ?? [];
  return (
    <li className="skill-row">
      <h2>
        <Link to={`/skills/${skill.skill_id}`}>{skill.name}</Link>
      </h2>
      <p>
        <StatusLabel status={skill.status} />{" "}
        {skill.answered > 0 && (
          <span className="muted">
            {skill.correct} of {skill.answered} answered correctly
          </span>
        )}
      </p>
      {skill.status === "not_assessed" && <p>There are not enough questions for this skill yet.</p>}
      {skill.suspected.map((s) => (
        <p key={s.family}>
          Possible pattern: {s.descriptions.join(" ")}
          {s.follow_up && <> {finding[s.follow_up.finding]}</>}
        </p>
      ))}
      {evidence.length > 0 && (
        <details>
          <summary>The answers behind this</summary>
          <ul>
            {evidence.map((e) => (
              <li key={e.question_id}>
                <MathText text={e.prompt} /> You chose <MathText text={e.answer} />
                {e.is_follow_up ? " (follow-up question)" : ""}.
              </li>
            ))}
          </ul>
        </details>
      )}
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
              You showed understanding in {result.summary.demonstrated} of {assessed} assessed skills. This shows what
              you know today. It is not a grade.
            </p>
            <div className="actions">
              <Link className="button" to={`/skills/${result.target_skill_id}/path`}>
                See my learning path
              </Link>
            </div>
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
