

import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Skill, SkillPrerequisite
from app.services.curriculum import CircularPrerequisite, all_prerequisites


@dataclass(frozen=True)
class Graph:
    skills: tuple[Skill, ...] 
    requires: dict[uuid.UUID, tuple[uuid.UUID, ...]]  


class SkillNotFound(Exception):
    pass


def load_graph(db: Session, target_id: uuid.UUID) -> Graph:

    target = db.get(Skill, target_id)
    if target is None:
        raise SkillNotFound("Skill not found")
    skills = [*all_prerequisites(db, target_id), target]  
    position = {skill.id: index for index, skill in enumerate(skills)}
    if len(position) != len(skills):
        raise CircularPrerequisite("Circular dependency in the curriculum")

    requires: dict[uuid.UUID, list[uuid.UUID]] = {skill.id: [] for skill in skills}
    for skill_id, prerequisite_id in db.execute(
        select(SkillPrerequisite.skill_id, SkillPrerequisite.prerequisite_id).where(
            SkillPrerequisite.skill_id.in_(position)
        )
    ):
        requires[skill_id].append(prerequisite_id)
    for needed in requires.values():
        needed.sort(key=position.__getitem__)
    return Graph(tuple(skills), {skill: tuple(needed) for skill, needed in requires.items()})
