import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.question import AnswerIn, QuestionPublic

Status = Literal["demonstrated", "developing", "needs_attention", "not_assessed"]


class DiagnosticStart(BaseModel):
    target_skill_id: uuid.UUID


class DiagnosticAnswerIn(AnswerIn):
    question_id: uuid.UUID


class SkillRef(BaseModel):
    id: uuid.UUID
    name: str


class Progress(BaseModel):
    skills_total: int
    skill_position: int 
    questions_answered: int
    current_skill: SkillRef | None


class DiagnosticState(BaseModel):


    id: uuid.UUID
    target_skill_id: uuid.UUID
    status: Literal["in_progress", "completed"]
    phase: Literal["question", "ready_to_complete", "completed"]
    progress: Progress
    question: QuestionPublic | None
    is_follow_up: bool


class SignalOut(BaseModel):
    code: str
    family: str | None
    description: str
    count: int


class FollowUpOut(BaseModel):
    question_id: uuid.UUID
    is_correct: bool
    finding: Literal["expression_specific", "basic_difficulty"]
    codes: list[str]


class SuspectedOut(BaseModel):
    family: str
    count: int
    codes: list[str]
    descriptions: list[str]
    follow_up: FollowUpOut | None


class SkillResult(BaseModel):
    skill_id: uuid.UUID
    slug: str
    name: str
    status: Status
    reason: str | None = None  
    answered: int
    correct: int
    accuracy: float | None
    signals: list[SignalOut]
    suspected: list[SuspectedOut]


class DiagnosticResult(BaseModel):
    session_id: uuid.UUID
    target_skill_id: uuid.UUID
    completed_at: datetime
    summary: dict[str, int]
    skills: list[SkillResult]  
    rules: dict[str, float | int]
