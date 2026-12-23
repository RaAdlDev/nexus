from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response

from app.api.deps import CurrentUser, Db
from app.config import settings
from app.repositories import users
from app.schemas.auth import Credentials, RegisterRequest, TokenOut, UserOut
from app.services import auth, security

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

COOKIE = "nexus_refresh"
COOKIE_PATH = "/api/v1/auth"
RefreshCookie = Annotated[str | None, Cookie(alias=COOKIE)]


def start_session(db: Db, response: Response, user_id) -> TokenOut:
    response.set_cookie(
        COOKIE,
        auth.issue_refresh_token(db, user_id),
        max_age=settings.refresh_token_days * 86400,
        path=COOKIE_PATH,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="strict",
    )
    return TokenOut(access_token=security.create_access_token(user_id))


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterRequest, db: Db):
    try:
        return auth.register(db, data.email, data.password, data.full_name)
    except auth.EmailTaken:
        raise HTTPException(409, "Email already registered")


@router.post("/login", response_model=TokenOut)
def login(data: Credentials, db: Db, response: Response):
    user = auth.authenticate(db, data.email, data.password)
    if user is None:
        raise HTTPException(401, "Incorrect email or password")
    return start_session(db, response, user.id)


@router.post("/refresh", response_model=TokenOut)
def refresh(db: Db, response: Response, token: RefreshCookie = None):
    user_id = users.revoke_refresh_token(db, security.hash_token(token)) if token else None
    if user_id is None:
        raise HTTPException(401, "Session expired")
    return start_session(db, response, user_id)


@router.post("/logout", status_code=204)
def logout(db: Db, response: Response, token: RefreshCookie = None):
    if token:
        users.revoke_refresh_token(db, security.hash_token(token))
        db.commit()
    response.delete_cookie(COOKIE, path=COOKIE_PATH)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return user
