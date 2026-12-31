import dataclasses
import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.models import Skill
from app.services import misconception_service as evidence_service
from app.services.misconception_service import (
    DEMONSTRATED, DEVELOPING, NEEDS_ATTENTION, NOT_ASSESSED, NO_EVIDENCE, SkillEvidence,
)
from app.services.prerequisite_service import Graph, load_graph


URGENCY = {NEEDS_ATTENTION: 0, DEVELOPING: 1, NOT_ASSESSED: 2}


@dataclass(frozen=True)
class SkillRef:
    id: uuid.UUID
    slug: str
    name: str


@dataclass(frozen=True)
class Step:
    skill: SkillRef
    order: int
    status: str  
    locked: bool  
    action: str  
    blocked_by: tuple[SkillRef, ...]
    reason: str
    evidence: SkillEvidence


@dataclass(frozen=True)
class Activity:
    type: str  
    skill: SkillRef
    title: str
    description: str
    focus: tuple[str, ...] = ()


@dataclass(frozen=True)
class Path:
    target: SkillRef
    state: str  
    steps: tuple[Step, ...]
    recommended: Step | None
    activities: tuple[Activity, ...]


def _count_text(evidence: SkillEvidence) -> str:
    return f"{evidence.correct} of {evidence.answered} questions answered correctly in your last check."


def _names(refs) -> str:
    names = [r.name for r in refs]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _reason(status: str, locked: bool, blocked: tuple[SkillRef, ...], evidence: SkillEvidence) -> str:
    if locked:
        return f"Learn {_names(blocked)} first."
    if status == DEMONSTRATED:
        return "You showed understanding of this skill. " + _count_text(evidence)
    if status == NOT_ASSESSED:
        if evidence.note == "too_few_questions":
            return "There are not enough questions to check this skill yet."
        return "This skill has not been checked yet."
    text = _count_text(evidence)
    patterns = evidence_service.focus_of(evidence)[0]
    if status == DEVELOPING:
        return text + " A short review should make it secure."
    return text + (" Possible pattern: " + " ".join(patterns) if patterns else "")


def _activities(step: Step, target: SkillRef, any_evidence: bool) -> tuple[Activity, ...]:
    skill = step.skill
    if step.action == "assess":
        if not any_evidence:
            return (Activity("assess", target, "Check what you know",
                             "A short check shows which skills on this path you already know."),)
        return (Activity("assess", skill, f"Check {skill.name}", "A few questions show whether you know this skill."),)
    focus, verdict = evidence_service.focus_of(step.evidence)
    if step.status == DEVELOPING:
        return (Activity("practice", skill, f"Practise {skill.name}",
                         "A little more practice will make this skill secure.", tuple(focus)),)
    start = {
        "basic_difficulty": "Start with the basic idea, using plain numbers.",
        "expression_specific": "The basic idea is secure with plain numbers. Focus on how it works in longer expressions.",
    }.get(verdict, "Work through the idea step by step.")
    return (
        Activity("learn", skill, f"Learn {skill.name}", start, tuple(focus)),
        Activity("practice", skill, f"Practise {skill.name}",
                 "Exercises that target the mistakes in your answers.", tuple(focus)),
    )


def build_path(
    skills: list[SkillRef], requires: dict[uuid.UUID, tuple[uuid.UUID, ...]],
    evidence: dict[uuid.UUID, SkillEvidence],
) -> Path:
    """`skills` is in learning order and ends with the target."""
    by_id = {s.id: s for s in skills}
    status_of = {s.id: evidence.get(s.id, NO_EVIDENCE).status for s in skills}
    steps: list[Step] = []
    for order, skill in enumerate(skills):
        status = status_of[skill.id]
        blocked = tuple(by_id[p] for p in requires.get(skill.id, ()) if status_of[p] != DEMONSTRATED)
        locked = status != DEMONSTRATED and bool(blocked)
        action = "none" if status == DEMONSTRATED else "wait" if locked else "assess" if status == NOT_ASSESSED else "study"
        shown = evidence.get(skill.id, NO_EVIDENCE)
        steps.append(Step(skill, order, status, locked, action, blocked if status != DEMONSTRATED else (),
                          _reason(status, locked, blocked, shown), shown))

    target = skills[-1]
    ready = [s for s in steps if s.action in ("study", "assess")]
    assessed = any(s.status != NOT_ASSESSED for s in steps)
    if not ready:
        return Path(target, "complete", tuple(steps), None, ())
    if not assessed:  
        recommended = dataclasses.replace(steps[-1], action="assess", reason="You have not checked what you know yet.")
    else:
        recommended = min(ready, key=lambda s: (URGENCY[s.status], s.order))
    activities = _activities(recommended, target, assessed)
    return Path(target, "in_progress" if assessed else "not_started", tuple(steps), recommended, activities)


def _ref(skill: Skill) -> SkillRef:
    return SkillRef(skill.id, skill.slug, skill.name)


def path_for(db: Session, user_id: uuid.UUID, target_id: uuid.UUID) -> Path:
    graph: Graph = load_graph(db, target_id)
    evidence = evidence_service.latest_evidence(db, user_id, [s.id for s in graph.skills])
    return build_path([_ref(s) for s in graph.skills], graph.requires, evidence)
