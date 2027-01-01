import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app import database
from app.api import auth, curriculum, diagnostics, learning_paths, questions

logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="NEXUS API", version="0.6.0")
app.include_router(auth.router)
app.include_router(curriculum.router)
app.include_router(questions.router)
app.include_router(diagnostics.router)
app.include_router(learning_paths.router)


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, error: RequestValidationError) -> JSONResponse:
    detail = [{"loc": e["loc"], "msg": e["msg"]} for e in error.errors()]
    return JSONResponse({"detail": detail}, status_code=422)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    try:
        database.check_database()
    except SQLAlchemyError:
        logger.exception("Database readiness check failed")
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ready", "database": "ok"}
