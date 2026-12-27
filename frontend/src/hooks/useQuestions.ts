import { useMutation, useQuery } from "@tanstack/react-query";
import * as api from "../services/question-service";
import type { Answer } from "../types/question";

export const useSkillQuestions = (skillId: string) =>
  useQuery({ queryKey: ["skills", skillId, "questions"], queryFn: () => api.getSkillQuestions(skillId) });

export const useCheckAnswer = () =>
  useMutation({ mutationFn: (v: { questionId: string; answer: Answer }) => api.checkAnswer(v.questionId, v.answer) });
