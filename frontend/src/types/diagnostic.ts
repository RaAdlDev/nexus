import type { Question } from "./question";

export interface DiagnosticState {
  id: string;
  target_skill_id: string;
  status: "in_progress" | "completed";
  phase: "question" | "ready_to_complete" | "completed";
  progress: {
    skills_total: number;
    skill_position: number;
    questions_answered: number;
    current_skill: { id: string; name: string } | null;
  };
  question: Question | null;
  is_follow_up: boolean;
}

export type SkillStatus = "demonstrated" | "developing" | "needs_attention" | "not_assessed";

export interface SkillResult {
  skill_id: string;
  slug: string;
  name: string;
  status: SkillStatus;
  reason: string | null;
  answered: number;
  correct: number;
  accuracy: number | null;
  signals: { code: string; family: string | null; description: string; count: number }[];
  suspected: {
    family: string;
    count: number;
    codes: string[];
    descriptions: string[];
    follow_up: { question_id: string; is_correct: boolean; finding: "expression_specific" | "basic_difficulty" } | null;
  }[];
  evidence?: { question_id: string; prompt: string; answer: string; codes: string[]; is_follow_up: boolean }[];
}

export interface DiagnosticResult {
  session_id: string;
  target_skill_id: string;
  completed_at: string;
  summary: Record<SkillStatus, number>;
  skills: SkillResult[];
}
