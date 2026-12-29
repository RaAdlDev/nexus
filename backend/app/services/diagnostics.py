import uuid
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.config import settings
from app.models import AnswerAttempt, DiagnosticSession, Misconception, Question, QuestionOption, Skill, User
from app.question_evaluators import evaluate
from app.schemas.diagnostic import DiagnosticResult, DiagnosticState, Progress, SkillRef, SkillResult
from app.schemas.question import AnswerIn
from app.services import curriculum, diagnostic_engine as engine
from app.services import questions as question_service


class DiagnosticNotFound(Exception):
    pass


class DiagnosticConflict(Exception):
    pass


class NoDiagnosticQuestions(Exception):
    pass


@dataclass(frozen=True)
class Step:
    skill_index: int  # position among the assessed skills
    skill: engine.SkillPlan
    question_id: uuid.UUID
    is_follow_up: bool


def default_rules() -> engine.Rules:
    return engine.Rules(
        settings.diagnostic_initial_questions, settings.diagnostic_max_questions,
        settings.diagnostic_demonstrated_accuracy, settings.diagnostic_attention_accuracy,
        settings.diagnostic_misconception_trigger,
    )



def _active(db: Session, user_id: uuid.UUID, skill_id: uuid.UUID) -> DiagnosticSession | None:
    return db.scalar(
        select(DiagnosticSession).where(
            DiagnosticSession.user_id == user_id,
            DiagnosticSession.target_skill_id == skill_id,
            DiagnosticSession.status == "in_progress",
        )
    )


def start(db: Session, user: User, target_skill_id: uuid.UUID) -> tuple[DiagnosticSession, bool]:
    """Begin a diagnostic, or resume the unfinished one. Returns (session, newly_created)."""
    target = db.get(Skill, target_skill_id)
    if target is None:
        raise DiagnosticNotFound("Skill not found")
    if existing := _active(db, user.id, target.id):
        return existing, False

    rules = default_rules()
    entries = []
    for skill in [*curriculum.all_prerequisites(db, target.id), target]:  # prerequisites first
        rows = db.execute(
            select(Question.id, Question.difficulty, Question.code, Question.role, Question.confirms_family)
            .where(Question.skill_id == skill.id)
            .order_by(Question.code, Question.id)
        ).all()
        regular = [engine.Candidate(r.id, r.difficulty, r.code) for r in rows if r.role == "diagnostic"]
        probes: dict[str, uuid.UUID] = {}
        for r in rows:
            if r.role == "confirmation":
                probes.setdefault(r.confirms_family, r.id)
        if len(regular) >= rules.initial_questions:
            chosen = engine.choose_questions(regular, rules)
            entries.append({"skill_id": str(skill.id), "reason": None, "questions": [str(i) for i in chosen],
                            "probes": {family: str(i) for family, i in probes.items()}})
        else:  # too little evidence could be collected, so the skill stays "not assessed"
            entries.append({"skill_id": str(skill.id), "reason": "too_few_questions", "questions": [], "probes": {}})
    if not any(e["questions"] for e in entries):
        raise NoDiagnosticQuestions("There are no diagnostic questions for this skill yet.")

    session = DiagnosticSession(user_id=user.id, target_skill_id=target.id, plan={"rules": asdict(rules), "skills": entries})
    db.add(session)
    try:
        db.commit()
    except IntegrityError: 
        db.rollback()
        if existing := _active(db, user.id, target.id):
            return existing, False
        raise
    return session, True


def get_owned(db: Session, session_id: uuid.UUID, user: User, lock: bool = False) -> DiagnosticSession:
    """A session belongs to one student. Anyone else gets "not found"."""
    query = select(DiagnosticSession).where(DiagnosticSession.id == session_id, DiagnosticSession.user_id == user.id)
    session = db.scalar(query.with_for_update() if lock else query)
    if session is None:
        raise DiagnosticNotFound("Assessment not found")
    return session




@dataclass(frozen=True)
class Evidence:
    skill_id: uuid.UUID
    answered: engine.Answered


def _plan(session: DiagnosticSession) -> tuple[engine.Rules, list[dict], list[engine.SkillPlan]]:
    rules = engine.Rules(**session.plan["rules"])
    entries = session.plan["skills"]
    plans = [
        engine.SkillPlan(
            uuid.UUID(e["skill_id"]), tuple(uuid.UUID(q) for q in e["questions"]),
            {family: uuid.UUID(q) for family, q in e["probes"].items()},
        )
        for e in entries
    ]
    return rules, entries, plans


def load_evidence(db: Session, session: DiagnosticSession) -> list[Evidence]:
    rows = db.execute(
        select(AnswerAttempt, Question.skill_id)
        .join(Question, Question.id == AnswerAttempt.question_id)
        .where(AnswerAttempt.session_id == session.id)
        .order_by(AnswerAttempt.position)
    ).all()
    option_ids = {a.selected_option_id for a, _ in rows if a.selected_option_id}
    options = {}
    if option_ids:
        options = {
            o.id: o
            for o in db.scalars(
                select(QuestionOption).options(selectinload(QuestionOption.misconceptions)).where(QuestionOption.id.in_(option_ids))
            )
        }
    evidence = []
    for attempt, skill_id in rows:
        option = options.get(attempt.selected_option_id)
        signals = ()
        if option and not attempt.is_correct:
            signals = tuple(engine.Signal(m.code, m.family) for m in sorted(option.misconceptions, key=lambda m: m.code))
        evidence.append(Evidence(skill_id, engine.Answered(attempt.question_id, attempt.is_correct, signals)))
    return evidence


def find_step(rules: engine.Rules, plans: list[engine.SkillPlan], evidence: list[Evidence]) -> Step | None:
    assessed = [p for p in plans if p.questions]
    for index, skill in enumerate(assessed):
        answers = [e.answered for e in evidence if e.skill_id == skill.skill_id]
        if nxt := engine.next_question(skill, answers, rules):
            return Step(index, skill, nxt[0], nxt[1])
    return None


def build_state(db: Session, session: DiagnosticSession) -> DiagnosticState:
    rules, _, plans = _plan(session)
    assessed = [p for p in plans if p.questions]
    evidence = load_evidence(db, session)
    step = find_step(rules, plans, evidence) if session.status == "in_progress" else None

    def progress(position: int, skill_id: uuid.UUID | None) -> Progress:
        skill = db.get(Skill, skill_id) if skill_id else None
        return Progress(
            skills_total=len(assessed), skill_position=position, questions_answered=len(evidence),
            current_skill=SkillRef(id=skill.id, name=skill.name) if skill else None,
        )

    base = {"id": session.id, "target_skill_id": session.target_skill_id, "status": session.status}
    if session.status == "completed":
        return DiagnosticState(**base, phase="completed", progress=progress(len(assessed), None), question=None, is_follow_up=False)
    if step is None:
        return DiagnosticState(**base, phase="ready_to_complete", progress=progress(len(assessed), None), question=None, is_follow_up=False)
    question = question_service.load(db, step.question_id)
    return DiagnosticState(
        **base, phase="question", progress=progress(step.skill_index + 1, step.skill.skill_id),
        question=question_service.public_view(question), is_follow_up=step.is_follow_up,
    )




def submit_answer(db: Session, session: DiagnosticSession, question_id: uuid.UUID, answer: AnswerIn) -> DiagnosticState:
    """Record the answer to the current question. The caller holds a lock on the session."""
    if session.status != "in_progress":
        raise DiagnosticConflict("This assessment is already complete")
    rules, _, plans = _plan(session)
    evidence = load_evidence(db, session)
    if any(e.answered.question_id == question_id for e in evidence):
        return build_state(db, session)  
    step = find_step(rules, plans, evidence)
    if step is None:
        raise DiagnosticConflict("Every question is answered. Complete the assessment.")
    if step.question_id != question_id:
        raise DiagnosticConflict("That is not the current question")

    question = question_service.load(db, question_id)
    result = evaluate(question, answer)  
    db.add(AnswerAttempt(
        user_id=session.user_id, question_id=question_id, session_id=session.id,
        selected_option_id=result.option.id if result.option else None,
        numeric_response=answer.value if question.type == "numeric" else None,
        unit_response=answer.unit if question.type == "numeric" else None,
        is_correct=result.is_correct, position=len(evidence) + 1,
    ))
    db.commit()
    return build_state(db, session)


def complete(db: Session, session: DiagnosticSession) -> DiagnosticResult:
  
    if session.status == "completed":
        return DiagnosticResult.model_validate(session.result)
    rules, entries, plans = _plan(session)
    evidence = load_evidence(db, session)
    if find_step(rules, plans, evidence) is not None:
        raise DiagnosticConflict("The assessment is not finished yet")

    codes = {s.code for e in evidence for s in e.answered.signals}
    descriptions = {
        m.code: m.description for m in db.scalars(select(Misconception).where(Misconception.code.in_(codes)))
    } if codes else {}
    skills = {s.id: s for s in db.scalars(select(Skill).where(Skill.id.in_([p.skill_id for p in plans])))}

    results, counts = [], {status: 0 for status in (engine.DEMONSTRATED, engine.DEVELOPING, engine.NEEDS_ATTENTION, engine.NOT_ASSESSED)}
    for entry, plan in zip(entries, plans):
        skill = skills[plan.skill_id]
        if plan.questions:
            summary = engine.summarize_skill(plan, [e.answered for e in evidence if e.skill_id == plan.skill_id], rules)
            payload = {
                "status": summary.status, "reason": None, "answered": summary.answered, "correct": summary.correct,
                "accuracy": summary.accuracy,
                "signals": [{"code": s.code, "family": s.family, "count": s.count, "description": descriptions[s.code]} for s in summary.signals],
                "suspected": [
                    {"family": f.family, "count": f.count, "codes": list(f.codes),
                     "descriptions": [descriptions[c] for c in f.codes],
                     "follow_up": None if f.follow_up is None else {
                         "question_id": f.follow_up.question_id, "is_correct": f.follow_up.is_correct,
                         "finding": f.follow_up.finding, "codes": list(f.follow_up.codes)}}
                    for f in summary.suspected
                ],
            }
        else:
            payload = {"status": engine.NOT_ASSESSED, "reason": entry["reason"], "answered": 0, "correct": 0,
                       "accuracy": None, "signals": [], "suspected": []}
        results.append(SkillResult(skill_id=skill.id, slug=skill.slug, name=skill.name, **payload))
        counts[payload["status"]] += 1

    result = DiagnosticResult(
        session_id=session.id, target_skill_id=session.target_skill_id, completed_at=datetime.now(UTC),
        summary=counts, skills=results, rules=asdict(rules),
    )
    session.result = result.model_dump(mode="json")
    session.status, session.completed_at = "completed", result.completed_at
    db.commit()
    return result


def get_result(session: DiagnosticSession) -> DiagnosticResult:
    if session.status != "completed" or session.result is None:
        raise DiagnosticConflict("The assessment is not complete")
    return DiagnosticResult.model_validate(session.result)
