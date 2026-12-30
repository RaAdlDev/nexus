import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.api.deps import Db, current_user
from app.models import Skill, Subject, Topic
from app.schemas.curriculum import SkillDetail, SkillOut, SubjectDetail, SubjectOut, TopicOut
from app.services import curriculum


router = APIRouter(prefix="/api/v1", tags=["curriculum"], dependencies=[Depends(current_user)])


def found(row, what: str):
    if row is None:
        raise HTTPException(404, f"{what} not found")
    return row


@router.get("/subjects", response_model=list[SubjectOut])
def list_subjects(db: Db):
    return db.scalars(select(Subject).order_by(Subject.position, Subject.name))


@router.get("/subjects/{subject_id}", response_model=SubjectDetail)
def get_subject(subject_id: uuid.UUID, db: Db):
    subject = found(db.get(Subject, subject_id), "Subject")
    topics = db.scalar(select(func.count(Topic.id)).where(Topic.subject_id == subject_id))
    skills = db.scalar(select(func.count(Skill.id)).join(Topic).where(Topic.subject_id == subject_id))
    return SubjectDetail(
        **SubjectOut.model_validate(subject).model_dump(), topic_count=topics, skill_count=skills
    )


@router.get("/subjects/{subject_id}/topics", response_model=list[TopicOut])
def list_topics(subject_id: uuid.UUID, db: Db):
    found(db.get(Subject, subject_id), "Subject")
    return db.scalars(select(Topic).where(Topic.subject_id == subject_id).order_by(Topic.position, Topic.name))


@router.get("/topics/{topic_id}/skills", response_model=list[SkillOut])
def list_skills(topic_id: uuid.UUID, db: Db):
    found(db.get(Topic, topic_id), "Topic")
    return db.scalars(select(Skill).where(Skill.topic_id == topic_id).order_by(Skill.position, Skill.name))


@router.get("/skills/{skill_id}", response_model=SkillDetail)
def get_skill(skill_id: uuid.UUID, db: Db):
    skill = found(
        db.scalar(
            select(Skill)
            .options(joinedload(Skill.topic).joinedload(Topic.subject))
            .where(Skill.id == skill_id)
        ),
        "Skill",
    )
    return SkillDetail.model_validate(
        {**SkillOut.model_validate(skill).model_dump(), "topic": skill.topic, "subject": skill.topic.subject}
    )


@router.get("/skills/{skill_id}/prerequisites", response_model=list[SkillOut])
def get_prerequisites(skill_id: uuid.UUID, db: Db, transitive: bool = False):

    found(db.get(Skill, skill_id), "Skill")
    if transitive:
        return curriculum.all_prerequisites(db, skill_id)
    return curriculum.direct_prerequisites(db, skill_id)
