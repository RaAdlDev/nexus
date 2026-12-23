import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.models import RefreshToken, User
from app.repositories import users
from app.services import security


class EmailTaken(Exception):
    pass


def register(db: Session, email: str, password: str, full_name: str, role: str = "student") -> User:
    user = User(email=email, full_name=full_name, role=role, password_hash=security.hasher.hash(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:  # the unique constraint also covers simultaneous requests
        db.rollback()
        raise EmailTaken from error
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = users.by_email(db, email)
    valid = security.verify_password(user.password_hash if user else security.DUMMY_HASH, password)
    return user if user and valid else None


def issue_refresh_token(db: Session, user_id) -> str:
    token = secrets.token_urlsafe(32)
    expires = datetime.now(UTC) + timedelta(days=settings.refresh_token_days)
    db.add(RefreshToken(user_id=user_id, token_hash=security.hash_token(token), expires_at=expires))
    db.commit()
    return token
