import { useQuery } from "@tanstack/react-query";
import * as api from "../services/subject-service";

export const useSubjects = () => useQuery({ queryKey: ["subjects"], queryFn: api.getSubjects });
export const useSubject = (id: string) =>
  useQuery({ queryKey: ["subjects", id], queryFn: () => api.getSubject(id) });
export const useTopics = (subjectId: string) =>
  useQuery({ queryKey: ["subjects", subjectId, "topics"], queryFn: () => api.getTopics(subjectId) });
export const useTopicSkills = (topicId: string) =>
  useQuery({ queryKey: ["topics", topicId, "skills"], queryFn: () => api.getTopicSkills(topicId) });
export const useSkill = (id: string) =>
  useQuery({ queryKey: ["skills", id], queryFn: () => api.getSkill(id) });
export const usePrerequisites = (id: string, transitive: boolean) =>
  useQuery({
    queryKey: ["skills", id, "prerequisites", transitive],
    queryFn: () => api.getPrerequisites(id, transitive),
  });
