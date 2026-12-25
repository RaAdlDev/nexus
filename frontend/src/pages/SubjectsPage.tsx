import { Link } from "react-router";
import QueryState from "../components/QueryState";
import { useSubjects } from "../hooks/useCurriculum";

export default function SubjectsPage() {
  return (
    <>
      <h1>Subjects</h1>
      <QueryState query={useSubjects()}>
        {(subjects) =>
          subjects.length === 0 ? (
            <p>No subjects yet. An administrator needs to load the curriculum.</p>
          ) : (
            <ul>
              {subjects.map((subject) => (
                <li key={subject.id}>
                  <Link to={`/subjects/${subject.id}`}>{subject.name}</Link>
                </li>
              ))}
            </ul>
          )
        }
      </QueryState>
    </>
  );
}
