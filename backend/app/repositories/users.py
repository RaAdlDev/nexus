import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import RefreshToken, User


def by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def by_id(db: Session, user_id: uuid.UUID) -> User | None:
    return db.get(User, user_id)


def revoke_refresh_token(db: Session, token_hash: str) -> uuid.UUID | None:
    now = datetime.now(UTC)
    return db.scalar(
        update(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > now,
        )
        .values(revoked_at=now)
        .returning(RefreshToken.user_id)
    )
