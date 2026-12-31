import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel

from app.schemas.diagnostic import Status


class SkillRefOut(BaseModel):
    id: uuid.UUID
    slug: str
    name: str


class FindingOut(BaseModel):
    family: str
    count: int
    descriptions: list[str]
    follow_up: Literal["expression_specific", "basic_difficulty"] | None


class EvidenceOut(BaseModel):
    answered: int
    correct: int
    assessed_at: datetime | None
    findings: list[FindingOut]


class StepOut(BaseModel):
    skill: SkillRefOut
    order: int
    status: Status
    locked: bool
    action: Literal["none", "study", "assess", "wait"]
    blocked_by: list[SkillRefOut]
    reason: str
    evidence: EvidenceOut


class ActivityOut(BaseModel):
    type: Literal["assess", "learn", "practice"]
    skill: SkillRefOut
    title: str
    description: str
    focus: list[str]


class LearningPath(BaseModel):
    target_skill: SkillRefOut
    state: Literal["not_started", "in_progress", "complete"]
    recommended_skill: SkillRefOut | None
    reason: str | None
    steps: list[StepOut]
    activities: list[ActivityOut]


class Recommendations(BaseModel):
    target_skill: SkillRefOut
    state: Literal["not_started", "in_progress", "complete"]
    recommended_skill: SkillRefOut | None
    reason: str | None
    activities: list[ActivityOut]
