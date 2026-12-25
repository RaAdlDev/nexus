import { Link, useParams } from "react-router";
import QueryState from "../components/QueryState";
import { useSubject, useTopicSkills, useTopics } from "../hooks/useCurriculum";
import type { Topic } from "../types/curriculum";

function TopicSection({ topic }: { topic: Topic }) {
  return (
    <section>
      <h2>{topic.name}</h2>
      <QueryState query={useTopicSkills(topic.id)}>
        {(skills) => (
          <ul>
            {skills.map((skill) => (
              <li key={skill.id}>
                <Link to={`/skills/${skill.id}`}>{skill.name}</Link>
              </li>
            ))}
          </ul>
        )}
      </QueryState>
    </section>
  );
}

export default function SubjectPage() {
  const { subjectId = "" } = useParams();
  return (
    <>
      <p>
        <Link to="/subjects">Subjects</Link>
      </p>
      <QueryState query={useSubject(subjectId)}>
        {(subject) => (
          <>
            <h1>{subject.name}</h1>
            <p>
              {subject.topic_count} topics, {subject.skill_count} skills
            </p>
          </>
        )}
      </QueryState>
      <QueryState query={useTopics(subjectId)}>
        {(topics) => topics.map((topic) => <TopicSection key={topic.id} topic={topic} />)}
      </QueryState>
    </>
  );
}
