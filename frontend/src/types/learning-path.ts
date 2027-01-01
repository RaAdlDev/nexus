import type { SkillStatus } from "./diagnostic";

export interface SkillRef {
  id: string;
  slug: string;
  name: string;
}

export interface PathStep {
  skill: SkillRef;
  order: number;
  status: SkillStatus;
  locked: boolean;
  action: "none" | "study" | "assess" | "wait";
  blocked_by: SkillRef[];
  reason: string;
  evidence: {
    answered: number;
    correct: number;
    assessed_at: string | null;
    findings: { family: string; count: number; descriptions: string[]; follow_up: string | null }[];
  };
}

export interface Activity {
  type: "assess" | "learn" | "practice";
  skill: SkillRef;
  title: string;
  description: string;
  focus: string[];
}

export interface LearningPath {
  target_skill: SkillRef;
  state: "not_started" | "in_progress" | "complete";
  recommended_skill: SkillRef | null;
  reason: string | null;
  steps: PathStep[];
  activities: Activity[];
}
