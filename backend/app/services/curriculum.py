import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Skill, SkillPrerequisite, Topic

SKILL_ORDER = (Topic.position, Skill.position, Skill.name)
CURRICULUM_LOCK = 7_300_001  # serializes prerequisite changes, so two requests cannot create a cycle


class InvalidPrerequisite(Exception):
    pass


class CircularPrerequisite(InvalidPrerequisite):
    pass


def ancestor_ids(db: Session, skill_id: uuid.UUID) -> set[uuid.UUID]:
    """Every skill that `skill_id` requires, directly or indirectly."""
    edge = SkillPrerequisite.__table__
    found = select(edge.c.prerequisite_id.label("id")).where(edge.c.skill_id == skill_id).cte(recursive=True)
    found = found.union(select(edge.c.prerequisite_id).join(found, edge.c.skill_id == found.c.id))
    return set(db.scalars(select(found.c.id)))


def add_prerequisite(db: Session, skill_id: uuid.UUID, prerequisite_id: uuid.UUID) -> None:
    """Record that `skill_id` requires `prerequisite_id`. Adding an existing link does nothing."""
    try:
        if skill_id == prerequisite_id:
            raise InvalidPrerequisite("A skill cannot require itself")
        db.execute(select(func.pg_advisory_xact_lock(CURRICULUM_LOCK)))
        if db.get(Skill, skill_id) is None or db.get(Skill, prerequisite_id) is None:
            raise InvalidPrerequisite("Unknown skill")
        if db.get(SkillPrerequisite, (skill_id, prerequisite_id)):
            return db.rollback()
        if skill_id in ancestor_ids(db, prerequisite_id):
            raise CircularPrerequisite("This would create a circular dependency")
        db.add(SkillPrerequisite(skill_id=skill_id, prerequisite_id=prerequisite_id))
        db.commit()
    except InvalidPrerequisite:
        db.rollback()  # also releases the lock
        raise


def direct_prerequisites(db: Session, skill_id: uuid.UUID) -> list[Skill]:
    query = (
        select(Skill)
        .join(SkillPrerequisite, SkillPrerequisite.prerequisite_id == Skill.id)
        .join(Topic)
        .where(SkillPrerequisite.skill_id == skill_id)
        .order_by(*SKILL_ORDER)
    )
    return list(db.scalars(query))


def all_prerequisites(db: Session, skill_id: uuid.UUID) -> list[Skill]:
    """Every prerequisite, ordered so that each skill comes after the skills it requires."""
    ids = ancestor_ids(db, skill_id)
    if not ids:
        return []
    skills = list(db.scalars(select(Skill).join(Topic).where(Skill.id.in_(ids)).order_by(*SKILL_ORDER)))
    requires: dict[uuid.UUID, set[uuid.UUID]] = {skill.id: set() for skill in skills}
    for skill, prerequisite in db.execute(
        select(SkillPrerequisite.skill_id, SkillPrerequisite.prerequisite_id).where(
            SkillPrerequisite.skill_id.in_(ids)
        )
    ):
        requires[skill].add(prerequisite)

    ordered: list[Skill] = []
    done: set[uuid.UUID] = set()
    while len(ordered) < len(skills):
        ready = [s for s in skills if s.id not in done and requires[s.id] <= done]
        if not ready:
            raise CircularPrerequisite("Circular dependency in the curriculum")
        ordered += ready
        done |= {s.id for s in ready}
    return ordered
