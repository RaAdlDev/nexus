"""To load the initial curriculum use in docker: python -m app.seed

"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.curriculum_data import CURRICULUM
from app.database import engine
from app.models import Skill, Subject, Topic
from app.services.curriculum import add_prerequisite


def seed_curriculum(db: Session) -> None:
    skills: dict[str, Skill] = {}
    requires: list[tuple[str, str]] = []

    for s_position, data in enumerate(CURRICULUM):
        subject = db.scalar(select(Subject).where(Subject.slug == data["slug"])) or Subject(slug=data["slug"])
        subject.name, subject.position = data["name"], s_position
        db.add(subject)
        db.flush()

        for t_position, (topic_name, entries) in enumerate(data["topics"].items()):
            topic = db.scalar(
                select(Topic).where(Topic.subject_id == subject.id, Topic.name == topic_name)
            ) or Topic(subject_id=subject.id, name=topic_name)
            topic.position = t_position
            db.add(topic)
            db.flush()

            for position, (slug, name, description, needs) in enumerate(entries):
                skill = db.scalar(select(Skill).where(Skill.slug == slug)) or Skill(slug=slug)
                skill.topic_id, skill.name, skill.description, skill.position = topic.id, name, description, position
                db.add(skill)
                skills[slug] = skill
                requires += [(slug, need) for need in needs]
    db.commit()

    for slug, need in requires: 
        add_prerequisite(db, skills[slug].id, skills[need].id)


if __name__ == "__main__":
    with Session(engine) as session:
        seed_curriculum(session)
    print(f"Curriculum loaded: {sum(len(t) for d in CURRICULUM for t in d['topics'].values())} skills")
