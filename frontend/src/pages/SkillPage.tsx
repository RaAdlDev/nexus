import { Link, useNavigate, useParams } from "react-router";
import QueryState from "../components/QueryState";
import { usePrerequisites, useSkill } from "../hooks/useCurriculum";
import { useStartDiagnostic } from "../hooks/useDiagnostic";

export default function SkillPage() {
  const { skillId = "" } = useParams();
  const direct = usePrerequisites(skillId, false);
  const all = usePrerequisites(skillId, true);
  const navigate = useNavigate();
  const start = useStartDiagnostic();

  return (
    <QueryState query={useSkill(skillId)}>
      {(skill) => (
        <>
          <p>
            <Link to="/subjects">Subjects</Link> › <Link to={`/subjects/${skill.subject.id}`}>{skill.subject.name}</Link> ›{" "}
            {skill.topic.name}
          </p>
          <h1>{skill.name}</h1>
          <p>{skill.description}</p>
          <div className="actions">
            <button
              onClick={() => start.mutate(skill.id, { onSuccess: (state) => navigate(`/diagnostics/${state.id}`) })}
              disabled={start.isPending}
            >
              Check what I know
            </button>
            <Link className="button secondary" to={`/skills/${skill.id}/path`}>
              My learning path
            </Link>
            <Link className="button secondary" to={`/skills/${skill.id}/questions`}>
              Sample questions
            </Link>
          </div>
          {start.isError && <p role="alert">{start.error.message}</p>}

          <h2>Learn these first</h2>
          <QueryState query={all}>
            {(skills) => {
              if (skills.length === 0) return <p>No prerequisites. You can start here.</p>;
              const directIds = new Set(direct.data?.map((s) => s.id));
              return (
                <ol>
                  {skills.map((s) => (
                    <li key={s.id}>
                      <Link to={`/skills/${s.id}`}>{s.name}</Link>
                      {directIds.has(s.id) && <small> (required directly)</small>}
                    </li>
                  ))}
                </ol>
              );
            }}
          </QueryState>
        </>
      )}
    </QueryState>
  );
}
