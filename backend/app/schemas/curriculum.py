import uuid

from pydantic import BaseModel, ConfigDict


class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class SubjectOut(Out):
    id: uuid.UUID
    slug: str
    name: str


class SubjectDetail(SubjectOut):
    topic_count: int
    skill_count: int


class TopicOut(Out):
    id: uuid.UUID
    subject_id: uuid.UUID
    name: str


class TopicRef(Out):
    id: uuid.UUID
    name: str


class SkillOut(Out):
    id: uuid.UUID
    topic_id: uuid.UUID
    slug: str
    name: str
    description: str


class SkillDetail(SkillOut):
    topic: TopicRef
    subject: SubjectOut
