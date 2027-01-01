import { Link, useNavigate } from "react-router";
import { useStartDiagnostic } from "../hooks/useDiagnostic";
import type { Activity } from "../types/learning-path";


export default function ActivityList({ activities }: { activities: Activity[] }) {
  const navigate = useNavigate();
  const start = useStartDiagnostic();
  return (
    <div>
      {activities.map((activity) => (
        <article className="activity" key={`${activity.type}-${activity.skill.id}`}>
          <h3>{activity.title}</h3>
          <p>{activity.description}</p>
          {activity.focus.length > 0 && (
            <ul>
              {activity.focus.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          )}
          {activity.type === "assess" && (
            <button
              disabled={start.isPending}
              onClick={() => start.mutate(activity.skill.id, { onSuccess: (state) => navigate(`/diagnostics/${state.id}`) })}
            >
              Start the check
            </button>
          )}
          {activity.type === "learn" && (
            <Link className="button" to={`/skills/${activity.skill.id}`}>
              Open the skill
            </Link>
          )}
          {activity.type === "practice" && (
            <Link className={"button"} to={`/skills/${activity.skill.id}/questions`}>
              Try the questions
            </Link>
          )}
        </article>
      ))}
      {start.isError && <p role="alert">{start.error.message}</p>}
    </div>
  );
}
