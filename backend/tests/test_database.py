import pytest
from alembic import command
from sqlalchemy.exc import IntegrityError

from app.models import (
    AnswerAttempt,
    Question,
    QuestionOption,
    Skill,
    SkillPrerequisite,
    Subject,
    Topic,
    User,
)
from tests.conftest import alembic_config


def make_skill(slug="fractions"):
    topic = Topic(name="Arithmetic", subject=Subject(slug="mathematics", name="Mathematics"))
    return Skill(slug=slug, name=slug, topic=topic)


def make_question(skill_id):
    return Question(skill_id=skill_id, type="multiple_choice", prompt="?", difficulty=1,
                    options=[QuestionOption(text="a", is_correct=True)])


def rejected(db, row):
    db.add(row)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_relationships(db):
    first = make_skill("integers")
    second = Skill(slug="fractions", name="Fractions", topic=first.topic, prerequisites=[first])
    db.add(second)
    db.commit()
    db.expire_all()
    assert second.topic.subject.slug == "mathematics"
    assert [s.slug for s in second.prerequisites] == ["integers"]


def test_constraints(db):
    skill = make_skill()
    user = User(email="a@example.com", full_name="A", password_hash="x")
    db.add_all([skill, user])
    db.commit()
    one, two = make_question(skill.id), make_question(skill.id)
    db.add_all([one, two])
    db.commit()

    rejected(db, SkillPrerequisite(skill_id=skill.id, prerequisite_id=skill.id))
    rejected(db, Question(skill_id=skill.id, type="numeric", prompt="?", difficulty=1))
    rejected(db, Question(skill_id=skill.id, type="multiple_choice", prompt="?", difficulty=9))
    rejected(db, User(email="b@example.com", full_name="B", password_hash="x", role="admin"))
    rejected(db, AnswerAttempt(user_id=user.id, question_id=one.id,
                               selected_option_id=two.options[0].id, is_correct=False))


def test_migrations_reverse_and_match_the_models(database):
    command.downgrade(alembic_config, "base")
    command.upgrade(alembic_config, "head")
    command.check(alembic_config)  
