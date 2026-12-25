export interface Subject {
  id: string;
  slug: string;
  name: string;
}
export interface SubjectDetail extends Subject {
  topic_count: number;
  skill_count: number;
}
export interface Topic {
  id: string;
  subject_id: string;
  name: string;
}
export interface Skill {
  id: string;
  topic_id: string;
  slug: string;
  name: string;
  description: string;
}
export interface SkillDetail extends Skill {
  topic: { id: string; name: string };
  subject: Subject;
}
