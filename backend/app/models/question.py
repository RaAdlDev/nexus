import uuid
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, pk


class Question(Base):
    """Subject and topic are reached through the skill, so they cannot disagree."""

    __tablename__ = "questions"
    __table_args__ = (
        CheckConstraint("type IN ('multiple_choice', 'numeric')", name="type"),
        CheckConstraint("difficulty BETWEEN 1 AND 5", name="difficulty"),
        CheckConstraint("tolerance >= 0", name="tolerance"),
        CheckConstraint("type <> 'numeric' OR numeric_answer IS NOT NULL", name="numeric_answer"),
    )

    id: Mapped[uuid.UUID] = pk()
    skill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("skills.id"), index=True)
    type: Mapped[str] = mapped_column(String(30))
    prompt: Mapped[str] = mapped_column(Text)
    difficulty: Mapped[int]
    numeric_answer: Mapped[Decimal | None]
    tolerance: Mapped[Decimal | None]
    unit: Mapped[str | None] = mapped_column(String(30))
    explanation: Mapped[str] = mapped_column(Text, default="")
    hints: Mapped[list[str]] = mapped_column(JSONB, default=list)
    options: Mapped[list["QuestionOption"]] = relationship(cascade="all, delete-orphan")


class QuestionOption(Base):
    __tablename__ = "question_options"
    __table_args__ = (UniqueConstraint("id", "question_id"),)

    id: Mapped[uuid.UUID] = pk()
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), index=True)
    text: Mapped[str] = mapped_column(Text)
    is_correct: Mapped[bool] = mapped_column(default=False)
    position: Mapped[int] = mapped_column(default=0)


class Misconception(Base):
    __tablename__ = "misconceptions"

    id: Mapped[uuid.UUID] = pk()
    skill_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("skills.id"), index=True)
    code: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text)


class QuestionMisconception(Base):
    __tablename__ = "question_misconceptions"

    option_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("question_options.id", ondelete="CASCADE"), primary_key=True
    )
    misconception_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("misconceptions.id", ondelete="CASCADE"), primary_key=True
    )
