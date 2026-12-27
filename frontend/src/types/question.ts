export interface Question {
  id: string;
  skill_id: string;
  type: "multiple_choice" | "numeric";
  prompt: string;
  difficulty: number;
  requires_unit: boolean;
  options: { id: string; text: string }[];
}

export interface Answer {
  option_id?: string;
  value?: string;
  unit?: string;
}

export interface AnswerCheck {
  is_correct: boolean;
  message: string | null;
  feedback: string | null;
  explanation: string;
  correct_option_id: string | null;
  correct_answer: string | null;
  unit: string | null;
}
