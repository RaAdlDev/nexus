"""The question bank, one module per skill, in curriculum order.
Every skill has 3 initial questions and 2 follow-up questions that confirm misconceptions.
"""

from app.question_bank import (
    combining_like_terms, distributive_property, fraction_operations, integer_operations,
    inverse_operations, linear_equations, multi_step_equations,
)

MODULES = [
    integer_operations, fraction_operations, combining_like_terms, distributive_property,
    inverse_operations, linear_equations, multi_step_equations,
]
BANK = [(m.SKILL, m.MISCONCEPTIONS, m.QUESTIONS) for m in MODULES]
