import itertools
import uuid

import pytest

from app.services import diagnostic_engine as engine
from app.services.diagnostic_engine import Answered, Candidate, Rules, Signal, SkillPlan

RULES = Rules()


def ids(n):
    return [uuid.uuid4() for _ in range(n)]


def plan(n=5, probes=None):
    return SkillPlan(uuid.uuid4(), tuple(ids(n)), probes or {})


def play(skill_plan, results, rules=RULES):
    """Answer with right/wrong flags until the skill is finished. Returns the answers given."""
    answers = []
    for right in results:
        step = engine.next_question(skill_plan, answers, rules)
        if step is None:
            break
        answers.append(Answered(step[0], right))
    return answers


def test_rules_are_validated():
    with pytest.raises(ValueError):
        Rules(initial_questions=4, max_questions=3)
    with pytest.raises(ValueError):
        Rules(attention_accuracy=0.9, demonstrated_accuracy=0.5)


@pytest.mark.parametrize("correct,answered,expected", [
    (3, 3, "demonstrated"), (4, 5, "demonstrated"), (3, 4, "developing"), (3, 5, "developing"),
    (2, 3, "developing"), (2, 5, "needs_attention"), (1, 3, "needs_attention"), (0, 3, "needs_attention"),
])
def test_classification(correct, answered, expected):
    assert engine.classify(correct, answered, RULES) == expected


def test_three_questions_are_enough_when_the_result_is_unanimous():
    assert len(play(plan(), [True] * 5)) == 3
    assert len(play(plan(), [False] * 5)) == 3


@pytest.mark.parametrize("results,asked", [
    ([True, True, False, True, True], 5),   # 2/3 -> 3/4 -> still undecided -> 5th question
    ([True, True, False, False, True], 5),
    ([True, False, False, False], 4),       # 1/3 -> 1/4: needs attention whatever the 5th answer is
    ([False, False, True, False], 4),
    ([False, False, True, True, True], 5),  # 1/3 -> 2/4 -> undecided
])
def test_mixed_results_trigger_more_questions_but_never_more_than_needed(results, asked):
    assert len(play(plan(), results)) == asked


def test_never_more_than_five_regular_questions_and_final_label_matches_outcomes():
    for results in itertools.product([True, False], repeat=5):
        answers = play(plan(), results)
        assert 3 <= len(answers) <= 5
        correct = sum(a.is_correct for a in answers)
        label = engine.classify(correct, len(answers), RULES)
        unanimous = correct in (0, len(answers))  
        if len(answers) < 5 and not unanimous: 
            for rest in itertools.product([True, False], repeat=5 - len(answers)):
                assert engine.classify(correct + sum(rest), 5, RULES) == label, results


@pytest.mark.parametrize("pool_size", [3, 4])
def test_a_smaller_question_pool_caps_the_questions(pool_size):
    answers = play(plan(pool_size), [True, False, True, False, True])
    assert len(answers) <= pool_size


def test_questions_are_spread_across_difficulty_and_extras_follow():
    pool = [Candidate(uuid.uuid4(), d, f"q{i}") for i, d in enumerate([1, 2, 3, 3, 4])]
    chosen = engine.choose_questions(pool, RULES)
    assert [c for c in chosen[:3]] == [pool[0].id, pool[2].id, pool[4].id]
    assert chosen[3:] == [pool[1].id, pool[3].id]
    assert len(set(chosen)) == 5


@pytest.mark.parametrize("n", range(1, 13))
def test_choose_questions_has_no_duplicates_and_respects_the_maximum(n):
    pool = [Candidate(uuid.uuid4(), i % 5 + 1, f"q{i:02d}") for i in range(n)]
    chosen = engine.choose_questions(pool, RULES)
    assert len(chosen) == len(set(chosen)) == min(n, 5)
    assert set(chosen) <= {c.id for c in pool}


def wrong(*codes_and_families):
    return Answered(uuid.uuid4(), False, tuple(Signal(c, f) for c, f in codes_and_families))


def test_repeated_signals_in_one_family_are_suspected_but_single_ones_are_not():
    one = [wrong(("a", "F")), Answered(uuid.uuid4(), True), Answered(uuid.uuid4(), True)]
    assert engine.suspected_families(one, RULES) == []
    two_families_once_each = [wrong(("a", "F")), wrong(("b", "G"))]
    assert engine.suspected_families(two_families_once_each, RULES) == []
    repeated = [wrong(("a", "F")), wrong(("b", "F")), wrong(("c", "G"))]
    assert engine.suspected_families(repeated, RULES) == [("F", 2, ("a", "b"))]
    assert engine.suspected_families([wrong(("a", None)), wrong(("a", None))], RULES) == []


def test_follow_up_is_asked_once_after_the_regular_questions():
    probe_id = uuid.uuid4()
    skill = plan(5, {"F": probe_id})
    answers = [Answered(skill.questions[i], False, (Signal(f"m{i}", "F"),)) for i in range(3)]
    assert engine.next_question(skill, answers, RULES) == (probe_id, True)
    answers.append(Answered(probe_id, True))
    assert engine.next_question(skill, answers, RULES) is None


def test_no_follow_up_without_a_repeated_family_or_without_a_question_for_it():
    probe_id = uuid.uuid4()
    skill = plan(5, {"F": probe_id})
    mixed = [Answered(skill.questions[0], False, (Signal("a", "F"),)), Answered(skill.questions[1], True),
             Answered(skill.questions[2], True)]
    assert engine.next_question(skill, mixed, RULES) is not None  
    assert probe_id not in [engine.next_question(skill, mixed, RULES)[0]]
    no_probe = plan(5)
    three_wrong = [Answered(no_probe.questions[i], False, (Signal(f"m{i}", "F"),)) for i in range(3)]
    assert engine.next_question(no_probe, three_wrong, RULES) is None


def test_follow_up_findings():
    probe_id = uuid.uuid4()
    skill = plan(3, {"F": probe_id})
    regular = [Answered(skill.questions[i], False, (Signal("m", "F"),)) for i in range(3)]
    right = engine.summarize_skill(skill, regular + [Answered(probe_id, True)], RULES)
    assert right.suspected[0].follow_up.finding == "expression_specific"
    off = engine.summarize_skill(skill, regular + [Answered(probe_id, False, (Signal("x", "F"),))], RULES)
    assert off.suspected[0].follow_up.finding == "basic_difficulty"
    assert off.suspected[0].follow_up.codes == ("x",)
    assert off.answered == 3 and off.status == "needs_attention"  


def test_a_skill_with_too_little_evidence_is_not_assessed():
    skill = plan(5)
    summary = engine.summarize_skill(skill, [Answered(skill.questions[0], True)], RULES)
    assert summary.status == "not_assessed"
