import type { DiagnosticResult, DiagnosticState } from "../types/diagnostic";
import type { Answer } from "../types/question";
import { apiGet, apiPost } from "./api-client";

const base = "/api/v1/diagnostics";

export const startDiagnostic = (targetSkillId: string) =>
  apiPost<DiagnosticState>(base, { target_skill_id: targetSkillId });
export const getDiagnostic = (id: string) => apiGet<DiagnosticState>(`${base}/${id}`);
export const submitDiagnosticAnswer = (id: string, questionId: string, answer: Answer) =>
  apiPost<DiagnosticState>(`${base}/${id}/answers`, { question_id: questionId, ...answer });
export const completeDiagnostic = (id: string) => apiPost<DiagnosticResult>(`${base}/${id}/complete`);
export const getDiagnosticResult = (id: string) => apiGet<DiagnosticResult>(`${base}/${id}/result`);
