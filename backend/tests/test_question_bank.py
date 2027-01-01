from collections import Counter

import pytest

from app.curriculum_data import CURRICULUM
from app.question_bank import BANK, MODULES

SKILLS = {slug for subject in CURRICULUM for entries in subject["topics"].values() for slug, *_ in entries}
BY_SKILL = {skill: (misconceptions, questions) for skill, misconceptions, questions in BANK}
NEW_SKILLS = [s for s in BY_SKILL if s != "distributive_property"]  # the distributive property keeps its original 5


def regular(questions):
    return [q for q in questions if q.get("role", "diagnostic") == "diagnostic"]


def follow_ups(questions):
    return [q for q in questions if q.get("role") == "confirmation"]


def families_signalled(questions, misconceptions):
    return Counter(
        misconceptions[o[4][0]][0] for q in questions for o in q["options"] if not o[1]
    )


def test_the_bank_covers_the_whole_initial_chain():
    assert list(BY_SKILL) == [
        "integer_operations", "fraction_operations", "combining_like_terms", "distributive_property",
        "inverse_operations", "linear_equations", "multi_step_equations",
    ]
    assert set(BY_SKILL) <= SKILLS


def test_codes_are_unique_across_the_whole_bank():
    questions = [q["code"] for _, _, qs in BANK for q in qs]
    misconceptions = [c for _, ms, _ in BANK for c in ms]
    assert len(questions) == len(set(questions)) == 37
    assert len(misconceptions) == len(set(misconceptions))


@pytest.mark.parametrize("skill", NEW_SKILLS)
def test_each_skill_has_three_initial_questions_and_two_follow_ups(skill):
    _, questions = BY_SKILL[skill]
    assert len(regular(questions)) == 3 and len(follow_ups(questions)) == 2


def test_the_distributive_property_has_its_five_questions_and_two_follow_ups():
    _, questions = BY_SKILL["distributive_property"]
    assert len(regular(questions)) == 5 and len(follow_ups(questions)) == 2


@pytest.mark.parametrize("skill", BY_SKILL)
def test_every_question_is_complete_and_each_wrong_answer_has_its_own_misconception(skill):
    misconceptions, questions = BY_SKILL[skill]
    for q in questions:
        assert 1 <= q["difficulty"] <= 5 and q["explanation"] and q["hints"] and q["prompt"], q["code"]
        options = q["options"]
        assert len(options) == 4 and len({o[0] for o in options}) == 4, q["code"]
        assert sum(o[1] for o in options) == 1, q["code"]
        wrong = [o for o in options if not o[1]]
        assert all(len(o[4]) == 1 and o[4][0] in misconceptions and o[2] for o in wrong), q["code"]
        assert len({o[4][0] for o in wrong}) == 3, q["code"]
        assert all(not o[4] for o in options if o[1])


@pytest.mark.parametrize("skill", NEW_SKILLS)
def test_initial_questions_get_harder_and_follow_ups_are_simpler(skill):
    _, questions = BY_SKILL[skill]
    difficulties = [q["difficulty"] for q in regular(questions)]
    assert difficulties == sorted(set(difficulties))  
    assert all(q["difficulty"] <= 2 for q in follow_ups(questions))
    assert max(q["difficulty"] for q in follow_ups(questions)) <= max(difficulties)


@pytest.mark.parametrize("skill", BY_SKILL)
def test_follow_ups_confirm_two_different_families_that_the_initial_questions_can_signal(skill):
    misconceptions, questions = BY_SKILL[skill]
    confirmed = [q["confirms_family"] for q in follow_ups(questions)]
    assert len(set(confirmed)) == 2
    initial_questions = regular(questions)
    for family in confirmed:
        in_how_many = sum(
            any(misconceptions[o[4][0]][0] == family for o in q["options"] if not o[1]) for q in initial_questions
        )
        assert in_how_many >= 2, f"{skill}: {family} appears in only {in_how_many} initial questions"


def test_correct_answers_are_spread_over_all_four_positions():
    positions = Counter(
        next(i for i, o in enumerate(q["options"]) if o[1]) for _, _, qs in BANK for q in qs
    )
    assert set(positions) == {0, 1, 2, 3} and max(positions.values()) <= 15


def test_every_module_is_registered():
    assert len(MODULES) == len(BANK) == 7
