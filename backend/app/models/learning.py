import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, ForeignKeyConstraint, Index, String, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, created, pk


def user_fk() -> Mapped[uuid.UUID]:
    return mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)


class DiagnosticSession(Base):
    __tablename__ = "diagnostic_sessions"
    __table_args__ = (
        CheckConstraint("status IN ('in_progress', 'completed')", name="status"),

        Index("uq_diagnostic_sessions_one_active", "user_id", "target_skill_id", unique=True,
              postgresql_where=text("status = 'in_progress'")),
    )

    id: Mapped[uuid.UUID] = pk()
    user_id: Mapped[uuid.UUID] = user_fk()
    target_skill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("skills.id"))
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    plan: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")  
    result: Mapped[dict | None] = mapped_column(JSONB)  
    created_at: Mapped[datetime] = created()
    completed_at: Mapped[datetime | None]


class AnswerAttempt(Base):
    __tablename__ = "answer_attempts"
    __table_args__ = (
        UniqueConstraint("session_id", "question_id"),  # no duplicate answers in a session
        UniqueConstraint("session_id", "position"),
        # The selected option must belong to the answered question.
        ForeignKeyConstraint(
            ["selected_option_id", "question_id"], ["question_options.id", "question_options.question_id"]
        ),
    )

    id: Mapped[uuid.UUID] = pk()
    user_id: Mapped[uuid.UUID] = user_fk()
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id"), index=True)
    session_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("diagnostic_sessions.id", ondelete="CASCADE")
    )
    selected_option_id: Mapped[uuid.UUID | None]
    numeric_response: Mapped[Decimal | None]
    unit_response: Mapped[str | None] = mapped_column(String(30))
    position: Mapped[int | None] 
    is_correct: Mapped[bool]
    submitted_at: Mapped[datetime] = created()


class SkillMastery(Base):
    __tablename__ = "skill_mastery"
    __table_args__ = (
        UniqueConstraint("user_id", "skill_id"),
        CheckConstraint("attempts >= 0 AND correct_attempts BETWEEN 0 AND attempts", name="counts"),
    )

    id: Mapped[uuid.UUID] = pk()
    user_id: Mapped[uuid.UUID] = user_fk()
    skill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("skills.id"))
    attempts: Mapped[int] = mapped_column(default=0)
    correct_attempts: Mapped[int] = mapped_column(default=0)
    status: Mapped[str] = mapped_column(String(30), default="not_assessed")
    updated_at: Mapped[datetime] = created()


class ReviewSchedule(Base):
    __tablename__ = "review_schedules"

    id: Mapped[uuid.UUID] = pk()
    user_id: Mapped[uuid.UUID] = user_fk()
    skill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("skills.id"))
    due_at: Mapped[datetime] = mapped_column(index=True)
    interval_days: Mapped[int]
    completed_at: Mapped[datetime | None]
