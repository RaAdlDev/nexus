import { Link, useParams } from "react-router";
import ActivityList from "../components/ActivityList";
import QueryState from "../components/QueryState";
import StatusLabel from "../components/StatusLabel";
import { useLearningPath } from "../hooks/useLearningPath";

export default function LearningPathPage() {
  const { skillId = "" } = useParams();
  return (
    <QueryState query={useLearningPath(skillId)}>
      {(path) => (
        <>
          <p>
            <Link to={`/skills/${path.target_skill.id}`}>‹ {path.target_skill.name}</Link>
          </p>
          <h1>Your path to {path.target_skill.name}</h1>

          {path.state === "complete" && (
            <p>You have shown understanding of every skill on this path. Nothing more is needed here.</p>
          )}
          {path.state === "not_started" && (
            <p>
              NEXUS does not know yet what you already understand. A short check shows where to begin, so you spend
              your time only on what you need.
            </p>
          )}
          {path.recommended_skill && (
            <section className="next" aria-labelledby="next-heading">
              <h2 id="next-heading">
                {path.state === "not_started" ? "Where to begin" : `Next: ${path.recommended_skill.name}`}
              </h2>
              {path.state === "in_progress" && path.reason && <p>{path.reason}</p>}
              <ActivityList activities={path.activities} />
            </section>
          )}

          <h2>The whole path</h2>
          <p>
            <small>Skills are listed in the order to learn them. A skill opens once the ones before it are understood.</small>
          </p>
          <ol className="path">
            {path.steps.map((step) => (
              <li
                key={step.skill.id}
                data-status={step.status}
                data-locked={step.locked}
                data-current={step.skill.id === path.recommended_skill?.id && path.state === "in_progress"}
              >
                <Link className="name" to={`/skills/${step.skill.id}`}>
                  {step.skill.name}
                </Link>
                <StatusLabel status={step.status} />
                <p className="reason">{step.reason}</p>
              </li>
            ))}
          </ol>
        </>
      )}
    </QueryState>
  );
}
