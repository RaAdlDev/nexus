from app.models import Question
from app.question_evaluators.base import Evaluation, InvalidAnswer
from app.schemas.question import AnswerIn


def evaluate(question: Question, answer: AnswerIn) -> Evaluation:
    if answer.option_id is None:
        raise InvalidAnswer("Choose one of the options")
    option = next((o for o in question.options if o.id == answer.option_id), None)
    if option is None:  
        raise InvalidAnswer("That option does not belong to this question")
    return Evaluation(option.is_correct, option)
