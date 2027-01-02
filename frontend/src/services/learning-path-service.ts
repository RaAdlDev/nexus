import type { LearningPath } from "../types/learning-path";
import { apiGet } from "./api-client";

export const getLearningPath = (skillId: string) => apiGet<LearningPath>(`/api/v1/learning-paths/${skillId}`);
