import json
import uuid

import pytest
from sqlalchemy import func, select

from app.models import AnswerAttempt, Misconception, Question, QuestionOption, Skill, User
from app.question_data import QUESTIONS
from app.seed import seed_curriculum, seed_questions
from app.services import auth, security

API = "/api/v1"


def headers_for(db, role):
    user = auth.register(db, f"{role}@example.com", "correct-horse", role, role=role)
    return {"Authorization": f"Bearer {security.create_access_token(user.id)}"}


@pytest.fixture
def student(db):
    return headers_for(db, "student")


@pytest.fixture
def teacher(db):
    return headers_for(db, "teacher")


@pytest.fixture
def seeded(db):
    seed_curriculum(db)
    seed_questions(db)
    return db


@pytest.fixture
def skill(seeded):
    return seeded.scalar(select(Skill).where(Skill.slug == "distributive_property"))


def mc(skill, **changes):
    body = {
        "skill_id": str(skill.id), "type": "multiple_choice", "prompt": "Simplify 2(x+1)", "difficulty": 2,
        "options": [
            {"text": "2x+2", "is_correct": True},
            {"text": "2x+1", "misconceptions": ["incomplete_distribution"]},
        ],
    }
    return body | changes


def numeric(skill, **changes):
    body = {"skill_id": str(skill.id), "type": "numeric", "prompt": "Velocity?", "difficulty": 2,
            "correct_answer": 20, "unit": "m/s", "tolerance": 0.01}
    return body | changes


# ---- creating questions ----

def test_teacher_creates_both_question_types_for_the_right_skill(client, skill, teacher):
    for body in (mc(skill), numeric(skill)):
        response = client.post(f"{API}/questions", json=body, headers=teacher)
        assert response.status_code == 201, response.text
        assert response.json()["skill_id"] == str(skill.id)
    listed = client.get(f"{API}/skills/{skill.id}/questions", headers=teacher).json()
    assert {q["type"] for q in listed} >= {"multiple_choice", "numeric"}


def test_misconceptions_attach_to_the_chosen_option(client, skill, teacher):
    created = client.post(f"{API}/questions", json=mc(skill), headers=teacher).json()
    wrong = next(o for o in created["options"] if not o["is_correct"])
    assert wrong["misconceptions"] == ["incomplete_distribution"]


@pytest.mark.parametrize("name,change", [
    ("no correct option", {"options": [{"text": "a"}, {"text": "b"}]}),
    ("two correct options", {"options": [{"text": "a", "is_correct": True}, {"text": "b", "is_correct": True}]}),
    ("one option", {"options": [{"text": "a", "is_correct": True}]}),
    ("duplicate options", {"options": [{"text": "a", "is_correct": True}, {"text": "a"}]}),
    ("misconception on the correct option",
     {"options": [{"text": "a", "is_correct": True, "misconceptions": ["incomplete_distribution"]}, {"text": "b"}]}),
    ("unknown misconception", {"options": [{"text": "a", "is_correct": True}, {"text": "b", "misconceptions": ["nope"]}]}),
    ("numeric fields on multiple choice", {"correct_answer": 3}),
    ("difficulty 0", {"difficulty": 0}),
    ("difficulty 6", {"difficulty": 6}),
    ("blank prompt", {"prompt": ""}),
    ("unknown type", {"type": "essay"}),
    ("unknown skill", {"skill_id": str(uuid.uuid4())}),
    ("confirmation without family", {"role": "confirmation"}),
    ("unexpected field", {"is_admin": True}),
])
def test_invalid_multiple_choice_questions_are_rejected(client, skill, teacher, db, name, change):
    response = client.post(f"{API}/questions", json=mc(skill, **change), headers=teacher)
    assert response.status_code == 422, name
    assert db.scalar(select(func.count()).select_from(Question).where(Question.prompt == "Simplify 2(x+1)")) == 0


@pytest.mark.parametrize("change", [
    {"correct_answer": None}, {"tolerance": -1}, {"options": [{"text": "a", "is_correct": True}, {"text": "b"}]},
    {"correct_answer": "NaN"}, {"correct_answer": "1e400"},
])
def test_invalid_numeric_questions_are_rejected(client, skill, teacher, change):
    assert client.post(f"{API}/questions", json=numeric(skill, **change), headers=teacher).status_code == 422


def test_a_misconception_from_another_skill_is_rejected(client, db, skill, teacher):
    other = db.scalar(select(Skill).where(Skill.slug == "fractions"))
    body = mc(other, options=[{"text": "a", "is_correct": True}, {"text": "b", "misconceptions": ["incomplete_distribution"]}])
    assert client.post(f"{API}/questions", json=body, headers=teacher).status_code == 422


def test_students_cannot_create_or_modify_questions(client, skill, student, db):
    question = db.scalar(select(Question))
    assert client.post(f"{API}/questions", json=mc(skill), headers=student).status_code == 403
    assert client.patch(f"{API}/questions/{question.id}", json={"prompt": "x"}, headers=student).status_code == 403
    assert client.post(f"{API}/questions", json=mc(skill)).status_code == 401


# ---- editing ----

def test_teacher_edits_a_question(client, skill, teacher):
    created = client.post(f"{API}/questions", json=mc(skill), headers=teacher).json()
    patch = {"prompt": "Expand 2(x+1)", "difficulty": 3}
    edited = client.patch(f"{API}/questions/{created['id']}", json=patch, headers=teacher).json()
    assert (edited["prompt"], edited["difficulty"]) == ("Expand 2(x+1)", 3)
    assert edited["options"] == created["options"]  # untouched

    new_options = [{"text": "2x+2", "is_correct": True}, {"text": "x+2"}, {"text": "2x+3"}]
    replaced = client.patch(f"{API}/questions/{created['id']}", json={"options": new_options}, headers=teacher).json()
    assert [o["text"] for o in replaced["options"]] == ["2x+2", "x+2", "2x+3"]


def test_an_edit_cannot_make_a_question_invalid(client, skill, teacher):
    created = client.post(f"{API}/questions", json=mc(skill), headers=teacher).json()
    for patch in ({"difficulty": 9}, {"options": [{"text": "a"}, {"text": "b"}]}, {"correct_answer": 5}):
        assert client.patch(f"{API}/questions/{created['id']}", json=patch, headers=teacher).status_code == 422


def test_answers_of_a_question_with_attempts_cannot_be_changed(client, db, skill, teacher, student):
    created = client.post(f"{API}/questions", json=mc(skill), headers=teacher).json()
    student = db.scalar(select(User).where(User.role == "student"))
    option = created["options"][0]
    db.add(AnswerAttempt(user_id=student.id, question_id=created["id"], selected_option_id=option["id"], is_correct=True))
    db.commit()
    patch = {"options": [{"text": "x", "is_correct": True}, {"text": "y"}]}
    assert client.patch(f"{API}/questions/{created['id']}", json=patch, headers=teacher).status_code == 409
    assert client.patch(f"{API}/questions/{created['id']}", json={"prompt": "Fixed typo"}, headers=teacher).status_code == 200


# ---- what students can see ----

SECRET_WORDS = ["is_correct", "feedback", "analysis", "misconception", "explanation", "correct_answer", "tolerance", "hints"]


def test_students_never_receive_answer_information(client, seeded, skill, student):
    listed = client.get(f"{API}/skills/{skill.id}/questions", headers=student)
    one = client.get(f"{API}/questions/{listed.json()[0]['id']}", headers=student)
    for response in (listed, one):
        text = response.text.lower()
        assert not [word for word in SECRET_WORDS if word in text]
    assert set(one.json()) == {"id", "skill_id", "type", "prompt", "difficulty", "requires_unit", "options"}
    assert all(set(o) == {"id", "text"} for o in one.json()["options"])


def test_numeric_question_does_not_reveal_its_answer_or_unit(client, skill, student, teacher):
    created = client.post(f"{API}/questions", json=numeric(skill), headers=teacher).json()
    seen = client.get(f"{API}/questions/{created['id']}", headers=student)
    assert seen.json()["requires_unit"] is True
    assert "m/s" not in seen.text and "20" not in json.dumps(seen.json()["prompt"])


def test_teachers_see_the_full_question(client, skill, teacher):
    first = client.get(f"{API}/skills/{skill.id}/questions", headers=teacher).json()[0]
    assert any(o["is_correct"] for o in first["options"])
    assert any(o["misconceptions"] for o in first["options"])


def test_confirmation_questions_are_hidden_from_students(client, db, skill, student, teacher):
    probe = db.scalar(select(Question).where(Question.role == "confirmation"))
    assert client.get(f"{API}/questions/{probe.id}", headers=student).status_code == 404
    assert client.post(f"{API}/questions/{probe.id}/check", json={}, headers=student).status_code == 404
    assert client.get(f"{API}/questions/{probe.id}", headers=teacher).status_code == 200
    student_codes = {q["id"] for q in client.get(f"{API}/skills/{skill.id}/questions", headers=student).json()}
    assert str(probe.id) not in student_codes and len(student_codes) == 5


def test_unknown_ids_and_missing_login(client, seeded, student):
    missing = uuid.uuid4()
    assert client.get(f"{API}/questions/{missing}", headers=student).status_code == 404
    assert client.get(f"{API}/skills/{missing}/questions", headers=student).status_code == 404
    assert client.get(f"{API}/questions/{missing}").status_code == 401


# ---- checking answers through the API ----

def option_id(db, question, text_part):
    return next(o.id for o in question.options if text_part in o.text)


def test_checking_a_multiple_choice_answer(client, db, seeded, student):
    question = db.scalar(select(Question).where(Question.code == "dist-01"))
    right = client.post(f"{API}/questions/{question.id}/check", json={"option_id": str(option_id(db, question, "3x+12"))}, headers=student).json()
    assert right["is_correct"] is True and right["feedback"] is None

    wrong = client.post(f"{API}/questions/{question.id}/check", json={"option_id": str(option_id(db, question, "3x+4"))}, headers=student).json()
    assert wrong["is_correct"] is False
    assert "not by 4" in wrong["feedback"]
    assert wrong["correct_option_id"] == str(option_id(db, question, "3x+12"))
    assert "misconception" not in json.dumps(wrong)


def test_option_from_another_question_is_rejected(client, db, seeded, student):
    first, second = db.scalars(select(Question).where(Question.code.in_(["dist-01", "dist-02"])).order_by(Question.code)).all()
    response = client.post(f"{API}/questions/{first.id}/check", json={"option_id": str(second.options[0].id)}, headers=student)
    assert response.status_code == 422


def test_checking_numeric_answers_with_tolerance_and_unit(client, skill, student, teacher):
    q = client.post(f"{API}/questions", json=numeric(skill), headers=teacher).json()

    def check(**answer):
        return client.post(f"{API}/questions/{q['id']}/check", json=answer, headers=student)

    assert check(value="20", unit="m/s").json()["is_correct"] is True
    assert check(value="20.01", unit="m / s").json()["is_correct"] is True  # edge of tolerance, spaces ignored
    assert check(value="20.02", unit="m/s").json()["is_correct"] is False
    wrong_unit = check(value="20", unit="km/h").json()
    assert wrong_unit["is_correct"] is False and "unit" in wrong_unit["message"]
    assert "unit" in check(value="20").json()["message"]
    assert check(unit="m/s").status_code == 422  # no number
    assert check(value="NaN", unit="m/s").status_code == 422


# ---- the sample question bank ----

def test_sample_bank_has_five_questions_and_a_confirmation_question(seeded, skill):
    questions = seeded.scalars(select(Question).where(Question.skill_id == skill.id)).all()
    assert sorted(q.role for q in questions) == ["confirmation"] + ["diagnostic"] * 5


def test_each_wrong_answer_signals_a_different_misconception(seeded):
    for question in seeded.scalars(select(Question)):
        wrong = [o for o in question.options if not o.is_correct]
        correct = [o for o in question.options if o.is_correct]
        assert len(correct) == 1 and len(wrong) == 3, question.code
        assert all(len(o.misconceptions) == 1 for o in wrong), question.code
        assert len({o.misconceptions[0].code for o in wrong}) == 3, question.code
        assert not correct[0].misconceptions


def test_confirmation_question_targets_a_family_that_diagnostic_questions_can_signal(seeded):
    probe = seeded.scalar(select(Question).where(Question.role == "confirmation"))
    signalled = {
        m.family
        for q in seeded.scalars(select(Question).where(Question.role == "diagnostic"))
        for o in q.options for m in o.misconceptions
    }
    assert probe.confirms_family in signalled


def test_seeding_twice_changes_nothing(seeded):
    def counts():
        return [seeded.scalar(select(func.count()).select_from(m)) for m in (Question, QuestionOption, Misconception)]
    before = counts()
    seed_questions(seeded)
    assert counts() == before == [len(QUESTIONS), 24, 10]
