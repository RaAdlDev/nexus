import type { Skill, SkillDetail, Subject, SubjectDetail, Topic } from "../types/curriculum";
import { apiGet } from "./api-client";

export const getSubjects = () => apiGet<Subject[]>("/api/v1/subjects");
export const getSubject = (id: string) => apiGet<SubjectDetail>(`/api/v1/subjects/${id}`);
export const getTopics = (subjectId: string) => apiGet<Topic[]>(`/api/v1/subjects/${subjectId}/topics`);
export const getTopicSkills = (topicId: string) => apiGet<Skill[]>(`/api/v1/topics/${topicId}/skills`);
export const getSkill = (id: string) => apiGet<SkillDetail>(`/api/v1/skills/${id}`);
export const getPrerequisites = (id: string, transitive = false) =>
  apiGet<Skill[]>(`/api/v1/skills/${id}/prerequisites${transitive ? "?transitive=true" : ""}`);
