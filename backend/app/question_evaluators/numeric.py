from app.models import Question
from app.question_evaluators.base import Evaluation, InvalidAnswer
from app.schemas.question import AnswerIn


def normalize_unit(unit: str | None) -> str:
    return "".join((unit or "").split())  # case matters: "m" and "M" are different units


def evaluate(question: Question, answer: AnswerIn) -> Evaluation:
    if answer.value is None:
        raise InvalidAnswer("Enter a number")
    within = abs(answer.value - question.numeric_answer) <= (question.tolerance or 0)
    if not question.unit:
        return Evaluation(within)
    given = normalize_unit(answer.unit)
    if not given:
        return Evaluation(False, message="Include the unit in your answer.")
    if given != normalize_unit(question.unit):
        message = "The number is right, but check the unit." if within else None
        return Evaluation(False, message=message)
    return Evaluation(within)
