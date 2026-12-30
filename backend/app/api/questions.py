import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, Db, current_user, require_role
from app.models import Question, QuestionOption, Skill, User
from app.question_evaluators import InvalidAnswer, evaluate
from app.schemas.question import (
    AnswerCheck, AnswerIn, QuestionCreate, QuestionFull, QuestionPublic, QuestionUpdate,
)
from app.services import questions

router = APIRouter(prefix="/api/v1", tags=["questions"], dependencies=[Depends(current_user)])
Teacher = Depends(require_role("teacher"))


def get_visible(db: Db, question_id: uuid.UUID, user: User) -> Question:
    
    question = questions.load(db, question_id)
    if question is None or (user.role == "student" and question.role == "confirmation"):
        raise HTTPException(404, "Question not found")
    return question


def view(question: Question, user: User) -> QuestionFull | QuestionPublic:
    return questions.full_view(question) if user.role == "teacher" else questions.public_view(question)


@router.get("/questions/{question_id}", response_model=QuestionPublic | QuestionFull)
def get_question(question_id: uuid.UUID, db: Db, user: CurrentUser):
    return view(get_visible(db, question_id, user), user)


@router.get("/skills/{skill_id}/questions", response_model=list[QuestionPublic] | list[QuestionFull])
def list_skill_questions(skill_id: uuid.UUID, db: Db, user: CurrentUser):
    if db.get(Skill, skill_id) is None:
        raise HTTPException(404, "Skill not found")
    query = (
        select(Question)
        .options(selectinload(Question.options).selectinload(QuestionOption.misconceptions))
        .where(Question.skill_id == skill_id)
        .order_by(Question.difficulty, Question.code, Question.id)
    )
    if user.role == "student":
        query = query.where(Question.role == "diagnostic")
    return [view(q, user) for q in db.scalars(query)]


@router.post("/questions", response_model=QuestionFull, status_code=201, dependencies=[Teacher])
def create_question(data: QuestionCreate, db: Db):
    try:
        return questions.full_view(questions.create(db, data))
    except questions.InvalidQuestion as error:
        raise HTTPException(422, str(error))


@router.patch("/questions/{question_id}", response_model=QuestionFull, dependencies=[Teacher])
def update_question(question_id: uuid.UUID, patch: QuestionUpdate, db: Db):
    question = questions.load(db, question_id)
    if question is None:
        raise HTTPException(404, "Question not found")
    try:
        return questions.full_view(questions.update(db, question, patch))
    except questions.InvalidQuestion as error:
        raise HTTPException(422, str(error))
    except questions.QuestionLocked as error:
        raise HTTPException(409, str(error))


@router.post("/questions/{question_id}/check", response_model=AnswerCheck)
def check_answer(question_id: uuid.UUID, answer: AnswerIn, db: Db, user: CurrentUser):
   
    question = get_visible(db, question_id, user)
    try:
        result = evaluate(question, answer)
    except InvalidAnswer as error:
        raise HTTPException(422, str(error))
    correct = next((o for o in question.options if o.is_correct), None)
    return AnswerCheck(
        is_correct=result.is_correct,
        message=result.message,
        feedback=(result.option.feedback or None) if result.option and not result.is_correct else None,
        explanation=question.explanation,
        correct_option_id=correct.id if correct else None,
        correct_answer=question.numeric_answer,
        unit=question.unit,
    )
