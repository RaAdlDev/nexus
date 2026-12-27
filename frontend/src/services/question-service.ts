import type { Answer, AnswerCheck, Question } from "../types/question";
import { apiGet, apiPost } from "./api-client";

export const getSkillQuestions = (skillId: string) => apiGet<Question[]>(`/api/v1/skills/${skillId}/questions`);
export const checkAnswer = (questionId: string, answer: Answer) =>
  apiPost<AnswerCheck>(`/api/v1/questions/${questionId}/check`, answer);
