import uuid
from collections import defaultdict

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import engine
from app.models import (
    AnswerAttempt, DiagnosticSession, Misconception, Question, QuestionMisconception, QuestionOption, Skill, User,
)
from app.seed import seed_curriculum, seed_questions
from app.services import auth, security

API = "/api/v1"
TARGET = "multi_step_equations"

CHAIN = ["integer_operations", "variables", "inverse_operations", "combining_like_terms", "distributive_property", TARGET]


def headers_for(db, email):
    user = auth.register(db, email, "correct-horse", email)
    return {"Authorization": f"Bearer {security.create_access_token(user.id)}"}


@pytest.fixture
def student(db):
    return headers_for(db, "ana@example.com")


@pytest.fixture
def curriculum(db):
    seed_curriculum(db)


def skill_by_slug(db, slug):
    return db.scalar(select(Skill).where(Skill.slug == slug))


def add_content(db, slug, n=5, probe=False):
    """n questions for a skill. Option 0 is right. Wrong options w1, w2 share a family; w3 is another."""
    skill = skill_by_slug(db, slug)
    ms = {}
    for suffix, family in (("m1", "fam1"), ("m2", "fam1"), ("m3", "fam2")):
        ms[suffix] = Misconception(skill_id=skill.id, code=f"{slug}_{suffix}", family=f"{slug}_{family}", description=f"{slug} {suffix}")
    db.add_all(ms.values())

    def make(code, **extra):
        options = [QuestionOption(text=f"{code}:right", is_correct=True, position=0)]
        for i, key in enumerate(("m1", "m2", "m3"), start=1):
            options.append(QuestionOption(text=f"{code}:w{i}", position=i, misconceptions=[ms[key]]))
        return Question(code=code, skill_id=skill.id, type="multiple_choice", prompt=code, options=options, **extra)

    db.add_all(make(f"{slug}-{i}", difficulty=min(i, 5)) for i in range(1, n + 1))
    if probe:
        db.add(make(f"{slug}-probe", difficulty=1, role="confirmation", confirms_family=f"{slug}_fam1"))
    db.commit()


@pytest.fixture
def content(db, curriculum):
    for slug in CHAIN:
        add_content(db, slug, probe=slug == "distributive_property")


class Taker:
    """Plays through a diagnostic as a student, choosing "right", "w1", "w2" or "w3" for each question."""

    def __init__(self, client, db, headers, answers):
        self.client, self.db, self.headers, self.answers = client, db, headers, answers
        self.asked: list[str] = []

    def call(self, method, path, **kwargs):
        return getattr(self.client, method)(f"{API}/diagnostics{path}", headers=self.headers, **kwargs)

    def start(self, slug=TARGET):
        response = self.call("post", "", json={"target_skill_id": str(skill_by_slug(self.db, slug).id)})
        self.state = response.json()
        self.id = self.state["id"]
        return response

    def answer_current(self, choice):
        question = self.state["question"]
        option = next(o for o in question["options"] if o["text"].endswith(f":{choice}"))
        response = self.call("post", f"/{self.id}/answers", json={"question_id": question["id"], "option_id": option["id"]})
        assert response.status_code == 200, response.text
        self.state = response.json()

    def play(self):
        seen = defaultdict(int)
        while self.state["phase"] == "question":
            code = self.db.scalar(select(Question.code).where(Question.id == self.state["question"]["id"]))
            slug = code.rsplit("-", 1)[0]
            self.asked.append(code)
            choice = self.answers(slug, code, seen[slug]) if callable(self.answers) else self.answers[slug][seen[slug]]
            if not code.endswith("probe"):
                seen[slug] += 1
            self.answer_current(choice)
        return self

    def finish(self):
        response = self.call("post", f"/{self.id}/complete")
        assert response.status_code == 200, response.text
        self.result = response.json()
        self.by_slug = {s["slug"]: s for s in self.result["skills"]}
        return self


def take(client, db, headers, answers, slug=TARGET):
    taker = Taker(client, db, headers, answers)
    taker.start(slug)
    return taker.play().finish()


def statuses(taker):
    return {slug: s["status"] for slug, s in taker.by_slug.items()}


# __three students scenarios__

def test_student_a_understands_every_prerequisite(client, db, content, student):
    a = take(client, db, student, lambda slug, code, n: "right")
    assert statuses(a) == {slug: "demonstrated" for slug in CHAIN}
    assert len(a.asked) == 18 
    assert all(not s["suspected"] and not s["signals"] for s in a.result["skills"])


def test_student_b_understands_integers_but_struggles_with_distribution(client, db, content, student):
    b = take(client, db, student, lambda slug, code, n: "w1" if slug == "distributive_property" else "right")
    assert statuses(b) == {**{slug: "demonstrated" for slug in CHAIN}, "distributive_property": "needs_attention"}
    dist = b.by_slug["distributive_property"]
    assert dist["signals"][0]["code"] == "distributive_property_m1" and dist["signals"][0]["count"] == 3
    assert dist["suspected"][0]["family"] == "distributive_property_fam1"


def test_student_c_struggles_with_integers_and_inverse_operations(client, db, content, student):
    c = take(client, db, student, lambda slug, code, n: "w3" if slug in ("integer_operations", "inverse_operations") else "right")
    expected = {slug: "demonstrated" for slug in CHAIN} | {"integer_operations": "needs_attention", "inverse_operations": "needs_attention"}
    assert statuses(c) == expected


def test_the_three_students_get_different_reports(client, db, content, student):
    a = take(client, db, student, lambda *_: "right")
    b = take_fresh(client, db, "bea@example.com", lambda slug, code, n: "w1" if slug == "distributive_property" else "right")
    c = take_fresh(client, db, "cy@example.com", lambda slug, code, n: "w3" if slug in ("integer_operations", "inverse_operations") else "right")
    reports = {tuple(sorted(statuses(t).items())) for t in (a, b, c)}
    assert len(reports) == 3


# ___adaptive ___

def dist_answers(*choices):
    return lambda slug, code, n: choices[n] if slug == "distributive_property" and n < len(choices) else "right"


def test_unanimous_results_stop_after_three_questions(client, db, content, student):
    wrong = take(client, db, student, dist_answers("w1", "w2", "w3"))
    assert wrong.by_slug["distributive_property"]["answered"] == 3
    assert wrong.by_slug["distributive_property"]["status"] == "needs_attention"


def test_mixed_results_ask_up_to_five_questions(client, db, content, student):
    t = take(client, db, student, dist_answers("right", "w1", "right", "right", "right"))
    dist = t.by_slug["distributive_property"]
    assert (dist["answered"], dist["correct"], dist["status"]) == (5, 4, "demonstrated")
    t2 = take_fresh(client, db, "second@example.com", dist_answers("right", "w1", "right", "w1", "right"))
    assert t2.by_slug["distributive_property"]["answered"] == 5  # never more than 5
    assert t2.by_slug["distributive_property"]["status"] == "developing"  # 3 of 5
    t3 = take_fresh(client, db, "third@example.com", dist_answers("right", "w1", "right", "w1", "w1"))
    assert t3.by_slug["distributive_property"]["status"] == "needs_attention"  # 2 of 5


def take_fresh(client, db, email, answers):
    return take(client, db, headers_for(db, email), answers)


def test_extra_questions_stop_when_the_outcome_cannot_change(client, db, content, student):
    t = take(client, db, student, dist_answers("w3", "right", "w3", "w3"))  # 1/3 then 1/4
    assert t.by_slug["distributive_property"]["answered"] == 4


def test_a_single_misconception_signal_is_recorded_but_not_diagnosed(client, db, content, student):
    t = take(client, db, student, dist_answers("right", "w1", "right", "right", "right"))
    dist = t.by_slug["distributive_property"]
    assert [s["code"] for s in dist["signals"]] == ["distributive_property_m1"]
    assert dist["suspected"] == []
    assert "distributive_property-probe" not in t.asked


def test_signals_from_different_families_do_not_add_up(client, db, content, student):
    t = take(client, db, student, dist_answers("w1", "right", "w3", "right", "right"))
    assert t.by_slug["distributive_property"]["suspected"] == []


def test_repeated_signals_in_a_family_trigger_the_follow_up_question(client, db, content, student):
    def answers(slug, code, n):
        if code.endswith("probe"):
            return "right"
        return ["w1", "right", "w2", "right", "right"][n] if slug == "distributive_property" else "right"
    t = take(client, db, student, answers)
    dist = t.by_slug["distributive_property"]

    assert dist["suspected"][0]["count"] == 2
    assert t.asked.count("distributive_property-probe") == 1
    assert dist["answered"] == 5  # the follow-up is not one of the 3 to 5
    assert dist["suspected"][0]["follow_up"]["finding"] == "expression_specific"


def test_follow_up_is_asked_after_the_regular_questions(client, db, content, student):
    t = take(client, db, student, lambda slug, code, n: "w1" if slug == "distributive_property" else "right")
    dist_questions = [c for c in t.asked if c.startswith("distributive_property")]
    assert dist_questions[-1] == "distributive_property-probe" and len(dist_questions) == 4


def test_skills_with_too_few_questions_are_not_assessed_instead_of_guessed(client, db, curriculum, student):
    add_content(db, "distributive_property", n=5)
    add_content(db, "variables", n=2)  # fewer than 3
    t = take(client, db, student, lambda *_: "right", slug="distributive_property")
    assert t.by_slug["variables"]["status"] == "not_assessed"
    assert t.by_slug["variables"]["reason"] == "too_few_questions"
    assert t.by_slug["integer_operations"]["status"] == "not_assessed"  
    assert t.by_slug["distributive_property"]["status"] == "demonstrated"
    assert not any(code.startswith("variables") for code in t.asked)
    assert t.result["summary"] == {"demonstrated": 1, "developing": 0, "needs_attention": 0, "not_assessed": 2}


def test_no_assessment_without_any_questions(client, db, curriculum, student):
    response = client.post(f"{API}/diagnostics", json={"target_skill_id": str(skill_by_slug(db, TARGET).id)}, headers=student)
    assert response.status_code == 422




def test_questions_come_from_the_right_skills_in_learning_order_without_repeats(client, db, content, student):
    t = take(client, db, student, lambda *_: "right")
    assert len(t.asked) == len(set(t.asked))
    slugs = [code.rsplit("-", 1)[0] for code in t.asked]
    order = list(dict.fromkeys(slugs))
    assert set(order) == set(CHAIN) and order[-1] == TARGET
    for slug in CHAIN:  
        for needed in skill_by_slug(db, slug).prerequisites:
            assert order.index(needed.slug) < order.index(slug)


def test_correct_answers_produce_correct_evidence(client, db, content, student):
    t = take(client, db, student, lambda slug, code, n: "right")
    attempts = db.scalars(select(AnswerAttempt).where(AnswerAttempt.session_id == uuid.UUID(t.id))).all()
    assert len(attempts) == 18 and all(a.is_correct for a in attempts)
    assert [a.position for a in sorted(attempts, key=lambda a: a.position)] == list(range(1, 19))


def test_wrong_choices_produce_their_intended_misconception_signal(client, db, content, student):
    t = take(client, db, student, lambda slug, code, n: {0: "w1", 1: "w2", 2: "w3"}[n] if slug == "variables" else "right")
    signals = {s["code"]: s for s in t.by_slug["variables"]["signals"]}
    assert set(signals) == {"variables_m1", "variables_m2", "variables_m3"}
    assert signals["variables_m1"]["description"] == "variables m1"


def test_the_student_is_never_told_whether_an_answer_was_right(client, db, content, student):
    taker = Taker(client, db, student, None)
    taker.start()
    taker.answer_current("right")
    text = str(taker.state).lower()
    assert not [w for w in ("is_correct", "feedback", "misconception", "explanation") if w in text]


def test_starting_again_resumes_the_unfinished_assessment(client, db, content, student):
    taker = Taker(client, db, student, None)
    first = taker.start()
    taker.answer_current("right")
    second = Taker(client, db, student, None).start()
    assert (first.status_code, second.status_code) == (201, 200)
    assert second.json()["id"] == taker.id and second.json()["progress"]["questions_answered"] == 1


def test_duplicate_submissions_are_recorded_once(client, db, content, student):
    taker = Taker(client, db, student, None)
    taker.start()
    question = taker.state["question"]
    right = next(o["id"] for o in question["options"] if o["text"].endswith(":right"))
    wrong = next(o["id"] for o in question["options"] if o["text"].endswith(":w1"))
    first = taker.call("post", f"/{taker.id}/answers", json={"question_id": question["id"], "option_id": right})
    again = taker.call("post", f"/{taker.id}/answers", json={"question_id": question["id"], "option_id": right})
    changed = taker.call("post", f"/{taker.id}/answers", json={"question_id": question["id"], "option_id": wrong})
    assert first.status_code == again.status_code == changed.status_code == 200
    assert first.json() == again.json() == changed.json()
    attempts = db.scalars(select(AnswerAttempt).where(AnswerAttempt.session_id == uuid.UUID(taker.id))).all()
    assert len(attempts) == 1 and attempts[0].is_correct  

def test_only_the_current_question_can_be_answered(client, db, content, student):
    taker = Taker(client, db, student, None)
    taker.start()
    later = db.get(DiagnosticSession, uuid.UUID(taker.id)).plan["skills"][0]["questions"][1]
    option = db.scalars(select(QuestionOption).where(QuestionOption.question_id == uuid.UUID(later))).first()
    for question_id in (later, str(uuid.uuid4())):
        response = taker.call("post", f"/{taker.id}/answers", json={"question_id": question_id, "option_id": str(option.id)})
        assert response.status_code == 409


def test_an_option_from_another_question_is_rejected(client, db, content, student):
    taker = Taker(client, db, student, None)
    taker.start()
    foreign = db.scalar(select(QuestionOption).where(QuestionOption.question_id != uuid.UUID(taker.state["question"]["id"])))
    response = taker.call("post", f"/{taker.id}/answers", json={"question_id": taker.state["question"]["id"], "option_id": str(foreign.id)})
    assert response.status_code == 422


def test_an_incomplete_assessment_cannot_be_completed_or_read(client, db, content, student):
    taker = Taker(client, db, student, None)
    taker.start()
    taker.answer_current("right")
    assert taker.call("post", f"/{taker.id}/complete").status_code == 409
    assert taker.call("get", f"/{taker.id}/result").status_code == 409


def test_a_completed_assessment_is_final_and_completing_again_is_harmless(client, db, content, student):
    t = take(client, db, student, lambda *_: "right")
    again = t.call("post", f"/{t.id}/complete").json()
    assert again == t.result
    assert t.call("get", f"/{t.id}").json()["phase"] == "completed"
    option = db.scalars(select(QuestionOption)).first()
    response = t.call("post", f"/{t.id}/answers", json={"question_id": str(option.question_id), "option_id": str(option.id)})
    assert response.status_code == 409


def test_students_cannot_reach_each_others_assessments(client, db, content, student):
    mine = Taker(client, db, student, None)
    mine.start()
    mine.answer_current("right")
    other = headers_for(db, "bob@example.com")
    snooper = Taker(client, db, other, None)
    snooper.id = mine.id
    question = mine.state["question"]
    for method, path, kwargs in [
        ("get", f"/{mine.id}", {}),
        ("post", f"/{mine.id}/answers", {"json": {"question_id": question["id"], "option_id": question["options"][0]["id"]}}),
        ("post", f"/{mine.id}/complete", {}),
        ("get", f"/{mine.id}/result", {}),
    ]:
        assert snooper.call(method, path, **kwargs).status_code == 404, path


def test_endpoints_require_login_and_known_skills(client, db, content, student):
    assert client.post(f"{API}/diagnostics", json={"target_skill_id": str(uuid.uuid4())}).status_code == 401
    assert client.get(f"{API}/diagnostics/{uuid.uuid4()}").status_code == 401
    unknown = client.post(f"{API}/diagnostics", json={"target_skill_id": str(uuid.uuid4())}, headers=student)
    assert unknown.status_code == 404


def test_results_are_stored_in_the_database(client, db, content, student):
    t = take(client, db, student, lambda slug, code, n: "w1" if slug == "distributive_property" else "right")
    with Session(engine) as fresh:  
        saved = fresh.get(DiagnosticSession, uuid.UUID(t.id))
        assert saved.status == "completed" and saved.completed_at is not None
        assert saved.result["summary"] == t.result["summary"]
        assert fresh.scalar(select(func.count()).select_from(AnswerAttempt).where(AnswerAttempt.session_id == saved.id)) == len(t.asked)
    assert t.call("get", f"/{t.id}/result").json() == t.result


def test_the_database_itself_refuses_duplicates(client, db, content, student):
    t = take(client, db, student, lambda *_: "right")
    attempt = db.scalars(select(AnswerAttempt).where(AnswerAttempt.session_id == uuid.UUID(t.id))).first()
    duplicate = AnswerAttempt(user_id=attempt.user_id, question_id=attempt.question_id, session_id=attempt.session_id,
                              selected_option_id=attempt.selected_option_id, is_correct=True, position=99)
    db.add(duplicate)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
    user = db.get(User, attempt.user_id)
    for _ in range(2):
        db.add(DiagnosticSession(user_id=user.id, target_skill_id=skill_by_slug(db, TARGET).id))
    with pytest.raises(IntegrityError): 
        db.commit()
    db.rollback()


# __real sample questions__

@pytest.fixture
def sample_bank(db, curriculum):
    seed_questions(db)


def option_with(db, question_code, misconception=None, text=None):
    question = db.scalar(select(Question).where(Question.code == question_code))
    if misconception:
        return db.scalar(
            select(QuestionOption.id).join(QuestionMisconception, QuestionMisconception.option_id == QuestionOption.id)
            .join(Misconception).where(QuestionOption.question_id == question.id, Misconception.code == misconception)
        )
    return db.scalar(select(QuestionOption.id).where(QuestionOption.question_id == question.id, QuestionOption.text == text))


def run_sample_student(client, db, headers, probe_option_text):
    state = client.post(f"{API}/diagnostics", json={"target_skill_id": str(skill_by_slug(db, "distributive_property").id)}, headers=headers).json()
    plan = {"dist-01": "incomplete_distribution", "dist-03": "incomplete_distribution", "dist-05": "incomplete_distribution"}
    asked = []
    while state["phase"] == "question":
        code = db.scalar(select(Question.code).where(Question.id == state["question"]["id"]))
        asked.append(code)
        option = option_with(db, code, text=probe_option_text) if code == "dist-confirm-01" else option_with(db, code, plan[code])
        state = client.post(f"{API}/diagnostics/{state['id']}/answers", headers=headers,
                            json={"question_id": state["question"]["id"], "option_id": str(option)}).json()
    result = client.post(f"{API}/diagnostics/{state['id']}/complete", headers=headers).json()
    return asked, result


def test_sample_questions_incomplete_distribution_then_simple_confirmation(client, db, sample_bank, student):
    asked, result = run_sample_student(client, db, student, r"\(14\)")
    assert asked == ["dist-01", "dist-03", "dist-05", "dist-confirm-01"] 
    dist = next(s for s in result["skills"] if s["slug"] == "distributive_property")
    assert dist["status"] == "needs_attention" and dist["answered"] == 3
    assert dist["suspected"][0]["family"] == "not_applied_to_every_term"
    assert dist["suspected"][0]["follow_up"]["finding"] == "expression_specific"
    assert {s["slug"]: s["status"] for s in result["skills"] if s["slug"] != "distributive_property"} == {
        "integer_operations": "not_assessed", "variables": "not_assessed"}


def test_sample_questions_follow_up_answered_wrongly(client, db, sample_bank, student):
    _, result = run_sample_student(client, db, student, r"\(10\)")
    dist = next(s for s in result["skills"] if s["slug"] == "distributive_property")
    follow_up = dist["suspected"][0]["follow_up"]
    assert follow_up["finding"] == "basic_difficulty" and follow_up["codes"] == ["incomplete_distribution"]
