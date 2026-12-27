import uuid
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# Bounded, so absurd values cannot reach the database.
Number = Annotated[Decimal, Field(allow_inf_nan=False, max_digits=30, decimal_places=15)]


class OptionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=500)
    is_correct: bool = False
    feedback: str = Field("", max_length=1000)  # shown to the student after answering
    analysis: str = Field("", max_length=1000)  # teachers only
    misconceptions: list[str] = Field(default_factory=list, max_length=5)  # misconception codes


class QuestionBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    prompt: str = Field(min_length=1, max_length=2000)
    difficulty: int = Field(ge=1, le=5)
    explanation: str = Field("", max_length=2000)
    hints: list[str] = Field(default_factory=list, max_length=5)
    options: list[OptionIn] = Field(default_factory=list, max_length=6)
    correct_answer: Number | None = None
    tolerance: Annotated[Number, Field(ge=0)] = Decimal(0)  # absolute: |answer - correct| <= tolerance
    unit: str | None = Field(None, min_length=1, max_length=30)
    confirms_family: str | None = Field(None, max_length=100)

    def check_shape(self, type: str) -> None:
        """Rules that depend on the question type."""
        if type == "multiple_choice":
            if not 2 <= len(self.options) <= 6:
                raise ValueError("A multiple-choice question needs 2 to 6 options")
            if sum(o.is_correct for o in self.options) != 1:
                raise ValueError("Exactly one option must be correct")
            if len({o.text.strip() for o in self.options}) != len(self.options):
                raise ValueError("Options must be different from each other")
            if any(o.misconceptions for o in self.options if o.is_correct):
                raise ValueError("The correct option cannot signal a misconception")
            if self.correct_answer is not None or self.unit is not None or self.tolerance != 0:
                raise ValueError("Numeric settings do not apply to multiple-choice questions")
        else:
            if self.correct_answer is None:
                raise ValueError("A numeric question needs a correct_answer")
            if self.options:
                raise ValueError("Numeric questions have no options")


class QuestionCreate(QuestionBase):
    skill_id: uuid.UUID
    type: Literal["multiple_choice", "numeric"]
    role: Literal["diagnostic", "confirmation"] = "diagnostic"
    code: str | None = Field(None, pattern=r"^[a-z0-9_-]{1,100}$")

    @model_validator(mode="after")
    def valid(self):
        self.check_shape(self.type)
        if self.role == "confirmation" and not self.confirms_family:
            raise ValueError("A confirmation question needs confirms_family")
        return self


class QuestionUpdate(BaseModel):
    """Only the fields that are sent change. The type and skill cannot change."""

    model_config = ConfigDict(extra="forbid")

    prompt: str | None = None
    difficulty: int | None = None
    explanation: str | None = None
    hints: list[str] | None = None
    options: list[OptionIn] | None = None
    correct_answer: Number | None = None
    tolerance: Number | None = None
    unit: str | None = None
    confirms_family: str | None = None


class OptionPublic(BaseModel):
    id: uuid.UUID
    text: str


class QuestionPublic(BaseModel):
    """What a student sees before answering. It contains nothing about the answer."""

    id: uuid.UUID
    skill_id: uuid.UUID
    type: str
    prompt: str
    difficulty: int
    requires_unit: bool
    options: list[OptionPublic]


class OptionFull(BaseModel):
    id: uuid.UUID
    text: str
    is_correct: bool
    feedback: str
    analysis: str
    misconceptions: list[str]


class QuestionFull(BaseModel):
    """The teacher's view."""

    id: uuid.UUID
    skill_id: uuid.UUID
    code: str | None
    type: str
    role: str
    confirms_family: str | None
    prompt: str
    difficulty: int
    explanation: str
    hints: list[str]
    correct_answer: Decimal | None
    tolerance: Decimal | None
    unit: str | None
    options: list[OptionFull]


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    option_id: uuid.UUID | None = None
    value: Number | None = None
    unit: str | None = Field(None, max_length=30)


class AnswerCheck(BaseModel):
    """Revealed only after the student has answered."""

    is_correct: bool
    message: str | None = None
    feedback: str | None = None
    explanation: str
    correct_option_id: uuid.UUID | None = None
    correct_answer: Decimal | None = None
    unit: str | None = None
