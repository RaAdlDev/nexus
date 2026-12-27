import uuid

from fastapi import APIRouter, Depends, HTTPException, Response

from app.api.deps import CurrentUser, Db, current_user
from app.question_evaluators import InvalidAnswer
from app.schemas.diagnostic import DiagnosticAnswerIn, DiagnosticResult, DiagnosticStart, DiagnosticState
from app.services import diagnostics as service

router = APIRouter(prefix="/api/v1/diagnostics", tags=["diagnostics"], dependencies=[Depends(current_user)])


def failure(error: Exception) -> HTTPException:
    codes = {service.DiagnosticNotFound: 404, service.DiagnosticConflict: 409,
             service.NoDiagnosticQuestions: 422, InvalidAnswer: 422}
    return HTTPException(codes[type(error)], str(error))


@router.post("", response_model=DiagnosticState, status_code=201)
def start_diagnostic(data: DiagnosticStart, db: Db, user: CurrentUser, response: Response):
    """Start an assessment for a target skill, or resume the unfinished one (200)."""
    try:
        session, created = service.start(db, user, data.target_skill_id)
    except (service.DiagnosticNotFound, service.NoDiagnosticQuestions) as error:
        raise failure(error)
    response.status_code = 201 if created else 200
    return service.build_state(db, session)


@router.get("/{session_id}", response_model=DiagnosticState)
def get_diagnostic(session_id: uuid.UUID, db: Db, user: CurrentUser):
    try:
        return service.build_state(db, service.get_owned(db, session_id, user))
    except service.DiagnosticNotFound as error:
        raise failure(error)


@router.post("/{session_id}/answers", response_model=DiagnosticState)
def submit_answer(session_id: uuid.UUID, data: DiagnosticAnswerIn, db: Db, user: CurrentUser):
    try:
        session = service.get_owned(db, session_id, user, lock=True)  
        return service.submit_answer(db, session, data.question_id, data)
    except (service.DiagnosticNotFound, service.DiagnosticConflict, InvalidAnswer) as error:
        db.rollback()
        raise failure(error)


@router.post("/{session_id}/complete", response_model=DiagnosticResult)
def complete_diagnostic(session_id: uuid.UUID, db: Db, user: CurrentUser):
    try:
        return service.complete(db, service.get_owned(db, session_id, user, lock=True))
    except (service.DiagnosticNotFound, service.DiagnosticConflict) as error:
        db.rollback()
        raise failure(error)


@router.get("/{session_id}/result", response_model=DiagnosticResult)
def get_result(session_id: uuid.UUID, db: Db, user: CurrentUser):
    try:
        return service.get_result(service.get_owned(db, session_id, user))
    except (service.DiagnosticNotFound, service.DiagnosticConflict) as error:
        raise failure(error)
