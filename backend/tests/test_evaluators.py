from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.question_evaluators import InvalidAnswer, evaluate
from app.schemas.question import AnswerIn


def numeric(answer, tolerance, unit=None):
    return SimpleNamespace(type="numeric", numeric_answer=Decimal(answer), tolerance=Decimal(tolerance), unit=unit)


@pytest.mark.parametrize("value,expected", [("9.5", True), ("10.5", True), ("9.49", False), ("10.51", False)])
def test_tolerance_is_absolute_and_inclusive(value, expected):
    assert evaluate(numeric("10", "0.5"), AnswerIn(value=value)).is_correct is expected


def test_zero_tolerance_needs_an_exact_match():
    question = numeric("0.3", "0")
    assert evaluate(question, AnswerIn(value="0.3")).is_correct
    assert not evaluate(question, AnswerIn(value="0.30001")).is_correct


def test_unit_is_only_checked_when_the_question_has_one():
    assert evaluate(numeric("5", "0"), AnswerIn(value="5", unit="anything")).is_correct
    question = numeric("5", "0", unit="kg")
    assert evaluate(question, AnswerIn(value="5", unit="kg")).is_correct
    assert not evaluate(question, AnswerIn(value="5", unit="KG")).is_correct  # case matters
    assert not evaluate(question, AnswerIn(value="5")).is_correct


def test_missing_input_is_an_error_not_a_wrong_answer():
    with pytest.raises(InvalidAnswer):
        evaluate(numeric("5", "0"), AnswerIn())
    with pytest.raises(InvalidAnswer):
        evaluate(SimpleNamespace(type="multiple_choice", options=[]), AnswerIn())
