import uuid

from sqlalchemy import exists, select
from sqlalchemy.orm import Session, selectinload

from app.models import AnswerAttempt, Misconception, Question, QuestionOption, Skill
from app.schemas.question import (
    OptionFull, OptionIn, OptionPublic, QuestionCreate, QuestionFull, QuestionPublic, QuestionUpdate,
)


class InvalidQuestion(Exception):
    pass


class QuestionLocked(Exception):
    """Students have already answered this question."""


def load(db: Session, question_id: uuid.UUID) -> Question | None:
    return db.scalar(
        select(Question)
        .options(selectinload(Question.options).selectinload(QuestionOption.misconceptions))
        .where(Question.id == question_id)
    )


def _build_options(db: Session, skill_id: uuid.UUID, options: list[OptionIn]) -> list[QuestionOption]:
    codes = {code for o in options for code in o.misconceptions}
    found = {
        m.code: m
        for m in db.scalars(select(Misconception).where(Misconception.code.in_(codes), Misconception.skill_id == skill_id))
    }
    if missing := codes - found.keys():
        raise InvalidQuestion(f"Unknown misconception for this skill: {', '.join(sorted(missing))}")
    return [
        QuestionOption(
            text=o.text, is_correct=o.is_correct, feedback=o.feedback, analysis=o.analysis,
            position=position, misconceptions=[found[c] for c in o.misconceptions],
        )
        for position, o in enumerate(options)
    ]


def create(db: Session, data: QuestionCreate) -> Question:
    if db.get(Skill, data.skill_id) is None:
        raise InvalidQuestion("Unknown skill")
    numeric = data.type == "numeric"
    question = Question(
        code=data.code, skill_id=data.skill_id, type=data.type, role=data.role,
        confirms_family=data.confirms_family, prompt=data.prompt, difficulty=data.difficulty,
        explanation=data.explanation, hints=data.hints,
        numeric_answer=data.correct_answer if numeric else None,
        tolerance=data.tolerance if numeric else None,
        unit=data.unit if numeric else None,
        options=_build_options(db, data.skill_id, data.options),
    )
    db.add(question)
    db.commit()
    return load(db, question.id)


def update(db: Session, question: Question, patch: QuestionUpdate) -> Question:
    changes = patch.model_dump(exclude_unset=True)
    answer_fields = {"options", "correct_answer", "tolerance", "unit"}
    if answer_fields & changes.keys() and db.scalar(
        select(exists().where(AnswerAttempt.question_id == question.id))
    ):
        raise QuestionLocked("Students have answered this question. Create a new question instead.")

    current = full_view(question)
    merged = {
        "prompt": current.prompt, "difficulty": current.difficulty, "explanation": current.explanation,
        "hints": current.hints, "confirms_family": current.confirms_family,
        "correct_answer": current.correct_answer, "tolerance": current.tolerance or 0, "unit": current.unit,
        "options": [_option_in(o) for o in current.options],
    }
    merged.update(changes)
    try:  
        checked = QuestionCreate.model_validate(
            {**merged, "skill_id": question.skill_id, "type": question.type, "role": question.role, "code": question.code}
        )
    except ValueError as error:
        raise InvalidQuestion(str(error)) from error

    for field in ("prompt", "difficulty", "explanation", "hints", "confirms_family"):
        setattr(question, field, getattr(checked, field))
    if question.type == "numeric":
        question.numeric_answer, question.tolerance, question.unit = checked.correct_answer, checked.tolerance, checked.unit
    if "options" in changes:
        new_options = _build_options(db, question.skill_id, checked.options)
        question.options.clear()
        db.flush()  # remove the old options first: only one option per question may be correct
        question.options.extend(new_options)
    db.commit()
    return load(db, question.id)


def _option_in(option: OptionFull) -> dict:
    return option.model_dump(exclude={"id"})


def public_view(question: Question) -> QuestionPublic:
    return QuestionPublic(
        id=question.id, skill_id=question.skill_id, type=question.type, prompt=question.prompt,
        difficulty=question.difficulty, requires_unit=bool(question.unit),
        options=[OptionPublic(id=o.id, text=o.text) for o in question.options],
    )


def full_view(question: Question) -> QuestionFull:
    return QuestionFull(
        id=question.id, skill_id=question.skill_id, code=question.code, type=question.type,
        role=question.role, confirms_family=question.confirms_family, prompt=question.prompt,
        difficulty=question.difficulty, explanation=question.explanation, hints=question.hints,
        correct_answer=question.numeric_answer, tolerance=question.tolerance, unit=question.unit,
        options=[
            OptionFull(
                id=o.id, text=o.text, is_correct=o.is_correct, feedback=o.feedback, analysis=o.analysis,
                misconceptions=sorted(m.code for m in o.misconceptions),
            )
            for o in question.options
        ],
    )
