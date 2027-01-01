import itertools
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.models import DiagnosticSession, Skill, SkillPrerequisite, User
from app.seed import seed_curriculum, seed_questions
from app.services import misconception_service as evidence_service
from app.services import recommendation_service as service
from app.services.curriculum import CircularPrerequisite
from app.services.misconception_service import SkillEvidence
from app.services.recommendation_service import SkillRef, build_path
from tests.test_diagnostics import API, TARGET, headers_for, skill_by_slug, take_real

STATUSES = ["demonstrated", "developing", "needs_attention", "not_assessed"]


ORDER = ["integer_operations", "combining_like_terms", "distributive_property", "inverse_operations",
         "linear_equations", "multi_step_equations"]
REQUIRES = {
    "integer_operations": [], "combining_like_terms": ["integer_operations"],
    "distributive_property": ["integer_operations"], "inverse_operations": ["integer_operations"],
    "linear_equations": ["combining_like_terms", "inverse_operations"],
    "multi_step_equations": ["distributive_property", "linear_equations"],
}
REFS = {slug: SkillRef(uuid.uuid5(uuid.NAMESPACE_DNS, slug), slug, slug) for slug in ORDER}


def evidence_for(statuses):
    return {REFS[s].id: SkillEvidence(st, answered=3, correct=3 if st == "demonstrated" else 1) for s, st in statuses.items()}


def path_for(statuses):
    requires = {REFS[s].id: tuple(REFS[p].id for p in needed) for s, needed in REQUIRES.items()}
    return build_path([REFS[s] for s in ORDER], requires, evidence_for(statuses))


def slugs(items):
    return [getattr(item, "skill", item).slug for item in items]  

def test_path_rules_hold_for_every_combination_of_evidence():
    for combination in itertools.product(STATUSES, repeat=len(ORDER)):
        statuses = dict(zip(ORDER, combination))
        path = path_for(statuses)
        assert path == path_for(statuses)  
        by_slug = {s.skill.slug: s for s in path.steps}

        for slug, step in by_slug.items():
            unresolved = [p for p in REQUIRES[slug] if statuses[p] != "demonstrated"]
            understood = statuses[slug] == "demonstrated"
            assert step.locked == (not understood and bool(unresolved)), (statuses, slug)
            assert {r.slug for r in step.blocked_by} == (set() if understood else set(unresolved))
            if understood:
                assert step.action == "none" 

        if all(v == "demonstrated" for v in statuses.values()):
            assert path.state == "complete" and path.recommended is None and not path.activities
            continue
        assert path.recommended is not None and path.activities
        if all(v == "not_assessed" for v in statuses.values()):
            assert path.state == "not_started" and path.recommended.skill.slug == TARGET
            assert path.activities[0].type == "assess"
            continue
        rec = path.recommended
        assert rec.status != "demonstrated" and not rec.locked
        assert all(statuses[p] == "demonstrated" for p in REQUIRES[rec.skill.slug]) 
        ready = [s for s in path.steps if s.action in ("study", "assess")]
        urgency = {"needs_attention": 0, "developing": 1, "not_assessed": 2}
        assert rec == min(ready, key=lambda s: (urgency[s.status], s.order))


def test_a_gap_in_the_middle_of_the_chain_is_recommended_before_anything_that_depends_on_it():
    path = path_for({s: "demonstrated" for s in ORDER} | {"distributive_property": "needs_attention", "multi_step_equations": "not_assessed"})
    assert path.recommended.skill.slug == "distributive_property"
    target = path.steps[-1]
    assert target.locked and slugs(target.blocked_by) == ["distributive_property"]
    assert [a.type for a in path.activities] == ["learn", "practice"]


def test_several_unmet_prerequisites_are_all_listed_and_the_biggest_gap_comes_first():
    statuses = {s: "demonstrated" for s in ORDER} | {"combining_like_terms": "developing", "inverse_operations": "needs_attention",
                                                     "linear_equations": "needs_attention", "multi_step_equations": "not_assessed"}
    path = path_for(statuses)
    by_slug = {s.skill.slug: s for s in path.steps}
    assert path.recommended.skill.slug == "inverse_operations" 
    assert not by_slug["combining_like_terms"].locked and not by_slug["inverse_operations"].locked
    assert slugs(by_slug["linear_equations"].blocked_by) == ["combining_like_terms", "inverse_operations"]
    assert slugs(by_slug["multi_step_equations"].blocked_by) == ["linear_equations"]


def test_activities_follow_the_evidence():
    focus = evidence_service.Finding("fam", 3, ("Multiplies only one term.",), "basic_difficulty")
    gap = SkillEvidence("needs_attention", 3, 0, findings=(focus,))
    path = path_for({s: "demonstrated" for s in ORDER} | {"distributive_property": "needs_attention", "multi_step_equations": "not_assessed"})
    learn, practice = path.activities
    assert learn.description == "Work through the idea step by step."  
    requires = {REFS[s].id: tuple(REFS[p].id for p in n) for s, n in REQUIRES.items()}
    ev = evidence_for({s: "demonstrated" for s in ORDER}) | {REFS["distributive_property"].id: gap}
    ev[REFS["multi_step_equations"].id] = SkillEvidence("not_assessed")
    informed = build_path([REFS[s] for s in ORDER], requires, ev)
    assert informed.activities[0].description.startswith("Start with the basic idea")
    assert informed.activities[1].focus == ("Multiplies only one term.",)
    review = path_for({s: "demonstrated" for s in ORDER} | {"integer_operations": "developing", "multi_step_equations": "not_assessed"})
    assert [a.type for a in review.activities] == ["practice"]



@pytest.fixture
def real(db):
    seed_curriculum(db)
    seed_questions(db)


@pytest.fixture
def student(db):
    return headers_for(db, "ana@example.com")


def get_path(client, db, headers, slug=TARGET):
    response = client.get(f"{API}/learning-paths/{skill_by_slug(db, slug).id}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def steps_by_slug(path):
    return {s["skill"]["slug"]: s for s in path["steps"]}


def test_a_student_who_has_not_checked_anything_is_asked_to_check_first(client, db, real, student):
    path = get_path(client, db, student)
    assert path["state"] == "not_started" and path["recommended_skill"]["slug"] == TARGET
    assert [a["type"] for a in path["activities"]] == ["assess"]
    assert all(s["status"] == "not_assessed" for s in path["steps"])
    assert [s["skill"]["slug"] for s in path["steps"]][0] == "integer_operations" and path["steps"][-1]["skill"]["slug"] == TARGET


def test_student_a_has_nothing_left_to_learn(client, db, real, student):
    take_real(client, db, student, {})
    path = get_path(client, db, student)
    assert path["state"] == "complete" and path["recommended_skill"] is None and path["activities"] == []
    assert all(s["action"] == "none" for s in path["steps"])


def test_student_b_is_sent_to_the_distributive_property_with_targeted_activities(client, db, real, student):
    take_real(client, db, student, {code: "not_applied_to_every_term" for code in ("dist-01", "dist-03", "dist-05")} |
              {code: "equation_distribution_errors" for code in ("mse-01", "mse-02", "mse-03")})
    path = get_path(client, db, student)
    assert path["state"] == "in_progress" and path["recommended_skill"]["slug"] == "distributive_property"
    steps = steps_by_slug(path)
    assert steps["distributive_property"]["status"] == "needs_attention" and not steps["distributive_property"]["locked"]
    assert steps["multi_step_equations"]["locked"] and steps["multi_step_equations"]["action"] == "wait"
    assert [b["slug"] for b in steps["multi_step_equations"]["blocked_by"]] == ["distributive_property"]
    assert steps["linear_equations"]["status"] == "demonstrated" and steps["linear_equations"]["action"] == "none"
    learn, practice = path["activities"]
    assert (learn["type"], practice["type"]) == ("learn", "practice") and learn["skill"]["slug"] == "distributive_property"
    assert practice["focus"] and "outside factor" in practice["focus"][0]  
    assert "0 of 3" in path["reason"] and "Possible pattern" in path["reason"]


def test_student_c_starts_with_the_foundations(client, db, real, student):
    take_real(client, db, student, {"int-01": "integer_sign_rules"} |
              {code: "inverse_wrong_operation" for code in ("inv-01", "inv-02")} | {"inv-03": "inverse_balance_and_order"})
    path = get_path(client, db, student)
    steps = steps_by_slug(path)
    assert steps["integer_operations"]["status"] == "developing" 
    assert path["recommended_skill"]["slug"] == "integer_operations"  
    assert [a["type"] for a in path["activities"]] == ["practice"]
    assert steps["inverse_operations"]["status"] == "needs_attention" and steps["inverse_operations"]["locked"]
    assert [b["slug"] for b in steps["inverse_operations"]["blocked_by"]] == ["integer_operations"]


def test_different_students_get_different_paths_from_their_own_evidence(client, db, real, student):
    other = headers_for(db, "bob@example.com")
    take_real(client, db, student, {code: "not_applied_to_every_term" for code in ("dist-01", "dist-03", "dist-05")})
    take_real(client, db, other, {code: "inverse_wrong_operation" for code in ("inv-01", "inv-02")} | {"inv-03": "inverse_balance_and_order"})
    ana, bob = get_path(client, db, student), get_path(client, db, other)
    assert ana["recommended_skill"]["slug"] == "distributive_property"
    assert bob["recommended_skill"]["slug"] == "inverse_operations"
    nobody = get_path(client, db, headers_for(db, "cy@example.com"))
    assert nobody["state"] == "not_started"  


def test_the_path_updates_when_new_evidence_arrives_and_is_otherwise_stable(client, db, real, student):
    take_real(client, db, student, {code: "not_applied_to_every_term" for code in ("dist-01", "dist-03", "dist-05")})
    first = get_path(client, db, student)
    assert first == get_path(client, db, student)  
    take_real(client, db, student, {}) 
    after = get_path(client, db, student)
    assert after != first and after["state"] == "complete"


def test_recommendations_endpoint_matches_the_path(client, db, real, student):
    take_real(client, db, student, {code: "not_applied_to_every_term" for code in ("dist-01", "dist-03", "dist-05")})
    path = get_path(client, db, student)
    response = client.get(f"{API}/skills/{skill_by_slug(db, TARGET).id}/recommendations", headers=student)
    assert response.status_code == 200
    body = response.json()
    assert body["recommended_skill"] == path["recommended_skill"] and body["activities"] == path["activities"]
    assert set(body) == {"target_skill", "state", "recommended_skill", "reason", "activities"}


def test_endpoints_need_a_login_and_a_known_skill(client, db, real, student):
    skill_id = skill_by_slug(db, TARGET).id
    for path in (f"learning-paths/{skill_id}", f"skills/{skill_id}/recommendations"):
        assert client.get(f"{API}/{path}").status_code == 401
        assert client.get(f"{API}/{path.replace(str(skill_id), str(uuid.uuid4()))}", headers=student).status_code == 404


def test_a_skill_without_prerequisites_has_a_single_step_path(client, db, real, student):
    path = get_path(client, db, student, "integer_operations")
    assert [s["skill"]["slug"] for s in path["steps"]] == ["integer_operations"]

def test_the_diagnostic_result_keeps_the_answers_that_support_each_finding(client, db, real, student):
    answers = {code: "not_applied_to_every_term" for code in ("dist-01", "dist-03", "dist-05", "dist-confirm-01")}
    take_real(client, db, student, answers)
    session = db.scalar(select(DiagnosticSession))
    result = client.get(f"{API}/diagnostics/{session.id}/result", headers=student).json()
    dist = next(s for s in result["skills"] if s["slug"] == "distributive_property")
    assert len(dist["evidence"]) == 4 and [e["is_follow_up"] for e in dist["evidence"]] == [False, False, False, True]
    first = dist["evidence"][0]
    assert first["prompt"].startswith("Simplify the expression") and first["answer"] == r"\(3x+4\)"
    assert first["codes"] == ["incomplete_distribution"]
    assert all(s["evidence"] == [] for s in result["skills"] if s["slug"] != "distributive_property")


def completed_session(db, user, results, minutes_ago):
    when = datetime.now(UTC) - timedelta(minutes=minutes_ago)
    skills = [{"skill_id": str(sid), "status": status, "reason": reason, "answered": 3, "correct": 3 if status == "demonstrated" else 0,
               "suspected": []} for sid, status, reason in results]
    db.add(DiagnosticSession(user_id=user.id, target_skill_id=results[0][0], status="completed", completed_at=when,
                             plan={}, result={"skills": skills}))
    db.commit()


def test_the_newest_assessment_of_a_skill_wins_but_not_assessed_never_erases_evidence(db, real):
    user = db.scalar(select(User)) or None
    if user is None:
        headers_for(db, "ana@example.com")
        user = db.scalar(select(User))
    a, b = skill_by_slug(db, "integer_operations").id, skill_by_slug(db, "inverse_operations").id
    completed_session(db, user, [(a, "needs_attention", None), (b, "demonstrated", None)], minutes_ago=60)
    completed_session(db, user, [(a, "demonstrated", None), (b, "not_assessed", "too_few_questions")], minutes_ago=10)
    found = evidence_service.latest_evidence(db, user.id, [a, b])
    assert found[a].status == "demonstrated"  # the newer check replaces the older one
    assert found[b].status == "demonstrated"  # a newer "not assessed" does not erase the older result
    never = skill_by_slug(db, "fraction_operations").id
    assert evidence_service.latest_evidence(db, user.id, [never])[never].status == "not_assessed"


def test_circular_prerequisites_cannot_be_processed(client, db, real, student):
    integer, multi = skill_by_slug(db, "integer_operations"), skill_by_slug(db, TARGET)
    db.add(SkillPrerequisite(skill_id=integer.id, prerequisite_id=multi.id))  # inserted behind the service's back
    db.commit()
    with pytest.raises(CircularPrerequisite):
        service.path_for(db, db.scalar(select(User)).id, multi.id)
    response = client.get(f"{API}/learning-paths/{multi.id}", headers=student)
    assert response.status_code == 409 and "circular" in response.json()["detail"]
    assert client.get(f"{API}/skills/{multi.id}/recommendations", headers=student).status_code == 409


def test_a_loop_among_the_prerequisites_is_also_refused(client, db, real, student):
    a, b = skill_by_slug(db, "combining_like_terms"), skill_by_slug(db, "inverse_operations")
    db.add_all([SkillPrerequisite(skill_id=a.id, prerequisite_id=b.id), SkillPrerequisite(skill_id=b.id, prerequisite_id=a.id)])
    db.commit()
    assert client.get(f"{API}/learning-paths/{skill_by_slug(db, TARGET).id}", headers=student).status_code == 409
