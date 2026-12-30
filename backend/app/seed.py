"""Load the initial curriculum and question bank: python -m app.seed
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.curriculum_data import CURRICULUM, RENAMED_SKILLS
from app.database import engine
from app.models import Misconception, Question, QuestionOption, Skill, SkillPrerequisite, Subject, Topic
from app.question_bank import BANK
from app.services.curriculum import add_prerequisite


def seed_curriculum(db: Session) -> None:
    skills: dict[str, Skill] = {}
    requires: list[tuple[str, str]] = []

    for old, new in RENAMED_SKILLS.items():  # keep the row (and anything attached to it) under its new name
        renamed = db.scalar(select(Skill).where(Skill.slug == old))
        if renamed and not db.scalar(select(Skill).where(Skill.slug == new)):
            renamed.slug = new
    db.flush()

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


    wanted = {(skills[slug].id, skills[need].id) for slug, need in requires}
    for link in db.scalars(select(SkillPrerequisite).where(SkillPrerequisite.skill_id.in_([s.id for s in skills.values()]))):
        if (link.skill_id, link.prerequisite_id) not in wanted:
            db.delete(link)
    db.commit()
    for slug, need in requires:
        add_prerequisite(db, skills[slug].id, skills[need].id)


def seed_questions(db: Session) -> None:
    """Add the question bank"""
    for skill_slug, misconception_data, question_data in BANK:
        skill = db.scalar(select(Skill).where(Skill.slug == skill_slug))
        if skill is None:
            raise RuntimeError(f"Load the curriculum first (missing skill {skill_slug})")

        misconceptions: dict[str, Misconception] = {}
        for code, (family, description) in misconception_data.items():
            row = db.scalar(select(Misconception).where(Misconception.code == code)) or Misconception(code=code)
            row.skill_id, row.family, row.description = skill.id, family, description
            db.add(row)
            misconceptions[code] = row

        for data in question_data:
            if db.scalar(select(Question).where(Question.code == data["code"])):
                continue
            db.add(
                Question(
                    code=data["code"], skill_id=skill.id, type="multiple_choice",
                    role=data.get("role", "diagnostic"), confirms_family=data.get("confirms_family"),
                    prompt=data["prompt"], difficulty=data["difficulty"], explanation=data["explanation"],
                    hints=data["hints"],
                    options=[
                        QuestionOption(
                            text=text, is_correct=correct, feedback=feedback, analysis=analysis, position=position,
                            misconceptions=[misconceptions[c] for c in codes],
                        )
                        for position, (text, correct, feedback, analysis, codes) in enumerate(data["options"])
                    ],
                )
            )
        db.commit()


if __name__ == "__main__":
    with Session(engine) as session:
        seed_curriculum(session)
        seed_questions(session)
    total = sum(len(questions) for _, _, questions in BANK)
    print(f"Loaded {sum(len(t) for d in CURRICULUM for t in d['topics'].values())} skills and {total} questions")
