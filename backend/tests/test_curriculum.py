import pytest
from sqlalchemy import func, select

from app.curriculum_data import CURRICULUM
from app.models import Skill, SkillPrerequisite, Subject, Topic
from app.seed import seed_curriculum
from app.services import curriculum
from app.services.curriculum import CircularPrerequisite, InvalidPrerequisite

API = "/api/v1"


@pytest.fixture
def seeded(db):
    seed_curriculum(db)
    return db


@pytest.fixture
def api(client):
    """A test client signed in as a student."""
    user = {"email": "ana@example.com", "password": "correct-horse"}
    client.post(f"{API}/auth/register", json=user | {"full_name": "Ana"})
    token = client.post(f"{API}/auth/login", json=user).json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    return client


def skill(db, slug):
    return db.scalar(select(Skill).where(Skill.slug == slug))


def chain(db, *slugs):
    """Create skills a, b, c in one topic."""
    topic = Topic(name="T", subject=Subject(slug="s", name="S"))
    skills = [Skill(slug=slug, name=slug, topic=topic) for slug in slugs]
    db.add_all(skills)
    db.commit()
    return skills


def by_slug(items):
    return {item["slug"]: item for item in items}


def test_subjects_are_independent_and_topics_belong_to_their_subject(seeded, api):
    subjects = api.get(f"{API}/subjects").json()
    assert [s["slug"] for s in subjects] == ["mathematics", "physics", "chemistry"]
    expected = {d["slug"]: set(d["topics"]) for d in CURRICULUM}
    for subject in subjects:
        topics = api.get(f"{API}/subjects/{subject['id']}/topics").json()
        assert {t["name"] for t in topics} == expected[subject["slug"]]
        assert all(t["subject_id"] == subject["id"] for t in topics)


def test_subject_details(seeded, api):
    math = by_slug(api.get(f"{API}/subjects").json())["mathematics"]
    detail = api.get(f"{API}/subjects/{math['id']}").json()
    assert (detail["topic_count"], detail["skill_count"]) == (3, 14)


def test_skills_belong_to_the_correct_topic_and_report_their_subject(seeded, api):
    algebra = seeded.scalar(select(Topic).where(Topic.name == "Algebra"))
    skills = api.get(f"{API}/topics/{algebra.id}/skills").json()
    assert [s["slug"] for s in skills][:3] == ["variables", "combining_like_terms", "distributive_property"]
    assert all(s["topic_id"] == str(algebra.id) for s in skills)

    detail = api.get(f"{API}/skills/{skills[2]['id']}").json()
    assert detail["topic"]["name"] == "Algebra"
    assert detail["subject"]["slug"] == "mathematics"


def test_a_skill_can_have_several_prerequisites(seeded, api):
    target = skill(seeded, "multi_step_equations")
    direct = api.get(f"{API}/skills/{target.id}/prerequisites").json()
    assert {s["slug"] for s in direct} == {"distributive_property", "combining_like_terms", "inverse_operations"}


def test_transitive_prerequisites_come_in_learning_order(seeded, api):
    target = skill(seeded, "quadratic_equations")
    slugs = [s["slug"] for s in api.get(f"{API}/skills/{target.id}/prerequisites?transitive=true").json()]
    assert set(slugs) == {"integer_operations", "variables", "inverse_operations", "linear_equations",
                          "distributive_property", "factoring"}
    for slug in slugs:
        needed = {p.slug for p in skill(seeded, slug).prerequisites}
        assert needed <= set(slugs[: slugs.index(slug)])  # everything it needs is listed earlier


def test_skill_without_prerequisites(seeded, api):
    target = skill(seeded, "integer_operations")
    assert api.get(f"{API}/skills/{target.id}/prerequisites?transitive=true").json() == []


def test_unknown_ids_return_404(seeded, api):
    missing = "00000000-0000-0000-0000-000000000000"
    for path in [f"subjects/{missing}", f"subjects/{missing}/topics", f"topics/{missing}/skills",
                 f"skills/{missing}", f"skills/{missing}/prerequisites"]:
        assert api.get(f"{API}/{path}").status_code == 404, path


def test_endpoints_require_authentication(seeded, client):
    skill_id = skill(seeded, "fractions").id
    for path in ["subjects", f"skills/{skill_id}", f"skills/{skill_id}/prerequisites"]:
        assert client.get(f"{API}/{path}").status_code == 401


def test_unknown_prerequisite_references_are_rejected(db):
    (a,) = chain(db, "a")
    with pytest.raises(InvalidPrerequisite):
        curriculum.add_prerequisite(db, a.id, __import__("uuid").uuid4())
    with pytest.raises(InvalidPrerequisite):
        curriculum.add_prerequisite(db, a.id, a.id)
    assert db.scalar(select(func.count()).select_from(SkillPrerequisite)) == 0


def test_circular_prerequisites_are_rejected(db):
    a, b, c = chain(db, "a", "b", "c")
    curriculum.add_prerequisite(db, b.id, a.id)  # b requires a
    curriculum.add_prerequisite(db, c.id, b.id)  # c requires b
    curriculum.add_prerequisite(db, c.id, b.id)  # repeating a link is harmless
    with pytest.raises(CircularPrerequisite):
        curriculum.add_prerequisite(db, a.id, b.id)  # direct loop
    with pytest.raises(CircularPrerequisite):
        curriculum.add_prerequisite(db, a.id, c.id)  # loop through c and b
    assert db.scalar(select(func.count()).select_from(SkillPrerequisite)) == 2


def test_seeding_is_repeatable_and_keeps_subjects_separate(db):
    seed_curriculum(db)
    counts = [db.scalar(select(func.count()).select_from(model)) for model in (Subject, Topic, Skill, SkillPrerequisite)]
    seed_curriculum(db)
    assert counts == [db.scalar(select(func.count()).select_from(m)) for m in (Subject, Topic, Skill, SkillPrerequisite)]

    for entry in db.scalars(select(SkillPrerequisite)):
        subject_of = lambda skill_id: db.get(Skill, skill_id).topic.subject_id
        assert subject_of(entry.skill_id) == subject_of(entry.prerequisite_id)
