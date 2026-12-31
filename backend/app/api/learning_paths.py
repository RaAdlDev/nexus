import dataclasses
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import CurrentUser, Db, current_user
from app.schemas.learning_path import LearningPath, Recommendations
from app.services import recommendation_service as service
from app.services.curriculum import CircularPrerequisite
from app.services.prerequisite_service import SkillNotFound

logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/api/v1", tags=["learning paths"], dependencies=[Depends(current_user)])


def compute(db: Db, user: CurrentUser, skill_id: uuid.UUID) -> service.Path:

    try:
        return service.path_for(db, user.id, skill_id)
    except SkillNotFound as error:
        raise HTTPException(404, str(error))
    except CircularPrerequisite:
        logger.exception("Circular prerequisites below skill %s", skill_id)
        raise HTTPException(409, "The curriculum for this skill contains a circular dependency")


def serialize(path: service.Path) -> dict:
    def step(s: service.Step) -> dict:
        data = dataclasses.asdict(s)
        data["evidence"] = {k: data["evidence"][k] for k in ("answered", "correct", "assessed_at", "findings")}
        return data

    return {
        "target_skill": path.target,
        "state": path.state,
        "recommended_skill": path.recommended.skill if path.recommended else None,
        "reason": path.recommended.reason if path.recommended else None,
        "steps": [step(s) for s in path.steps],
        "activities": [dataclasses.asdict(a) for a in path.activities],
    }


@router.get("/learning-paths/{skill_id}", response_model=LearningPath)
def get_learning_path(skill_id: uuid.UUID, db: Db, user: CurrentUser):
    return serialize(compute(db, user, skill_id))


@router.get("/skills/{skill_id}/recommendations", response_model=Recommendations)
def get_recommendations(skill_id: uuid.UUID, db: Db, user: CurrentUser):
    data = serialize(compute(db, user, skill_id))
    return {k: data[k] for k in ("target_skill", "state", "recommended_skill", "reason", "activities")}
