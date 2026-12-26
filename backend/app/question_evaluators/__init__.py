from app.models import Question
from app.question_evaluators import multiple_choice, numeric
from app.question_evaluators.base import Evaluation, InvalidAnswer
from app.schemas.question import AnswerIn

EVALUATORS = {"multiple_choice": multiple_choice.evaluate, "numeric": numeric.evaluate}


def evaluate(question: Question, answer: AnswerIn) -> Evaluation:
    return EVALUATORS[question.type](question, answer)


__all__ = ["Evaluation", "InvalidAnswer", "evaluate"]
