import uuid
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DiagnosticSession

DEMONSTRATED, DEVELOPING, NEEDS_ATTENTION, NOT_ASSESSED = "demonstrated", "developing", "needs_attention", "not_assessed"


@dataclass(frozen=True)
class Finding:

    family: str
    count: int  
    descriptions: tuple[str, ...]
    follow_up: str | None  


@dataclass(frozen=True)
class SkillEvidence:
    status: str
    answered: int = 0
    correct: int = 0
    assessed_at: datetime | None = None
    findings: tuple[Finding, ...] = ()
    note: str | None = None 


NO_EVIDENCE = SkillEvidence(NOT_ASSESSED)


def findings_of(result_item: dict) -> tuple[Finding, ...]:
    return tuple(
        Finding(
            family=s["family"], count=s["count"], descriptions=tuple(s["descriptions"]),
            follow_up=(s["follow_up"] or {}).get("finding"),
        )
        for s in result_item.get("suspected", [])
    )


def latest_evidence(db: Session, user_id: uuid.UUID, skill_ids) -> dict[uuid.UUID, SkillEvidence]:

    wanted = set(skill_ids)
    remaining = set(wanted)
    found: dict[uuid.UUID, SkillEvidence] = {}
    notes: dict[uuid.UUID, str | None] = {}
    sessions = db.scalars(
        select(DiagnosticSession)
        .where(DiagnosticSession.user_id == user_id, DiagnosticSession.status == "completed")
        .order_by(DiagnosticSession.completed_at.desc(), DiagnosticSession.id.desc())
    )
    for session in sessions:
        assessed_at = session.completed_at
        for item in (session.result or {}).get("skills", []):
            skill_id = uuid.UUID(item["skill_id"])
            if skill_id not in remaining:
                continue
            if item["status"] == NOT_ASSESSED:
                notes.setdefault(skill_id, item.get("reason"))
                continue
            found[skill_id] = SkillEvidence(
                status=item["status"], answered=item["answered"], correct=item["correct"],
                assessed_at=assessed_at, findings=findings_of(item),
            )
            remaining.discard(skill_id)
        if not remaining:
            break
    for skill_id in remaining:
        found[skill_id] = SkillEvidence(NOT_ASSESSED, note=notes.get(skill_id))
    return found


def focus_of(evidence: SkillEvidence) -> tuple[list[str], str | None]:
    descriptions: list[str] = []
    for finding in evidence.findings:
        descriptions += [d for d in finding.descriptions if d not in descriptions]
    findings = {f.follow_up for f in evidence.findings if f.follow_up}

    verdict = "basic_difficulty" if "basic_difficulty" in findings else "expression_specific" if findings else None
    return descriptions, verdict
