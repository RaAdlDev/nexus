from dataclasses import dataclass

from app.models import QuestionOption


class InvalidAnswer(Exception):
    """The answer is not in a form this question accepts."""


@dataclass(frozen=True)
class Evaluation:
    is_correct: bool
    option: QuestionOption | None = None  # the option chosen, for multiple choice
    message: str | None = None
