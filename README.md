# NEXUS

Adaptive learning platform. Current stage: **6, learning paths**.

## Requirements
Git, and Docker with Docker Compose v2 (Docker Desktop on Windows or macOS).

## Start
    cp .env.example .env        # then set DB_PASSWORD and JWT_SECRET
    docker compose up --build

| What | Address |
|---|---|
| Status page | http://localhost:5173 |
| API health | http://localhost:8000/health |
| Database readiness | http://localhost:8000/ready |
| API documentation | http://localhost:8000/docs |

Stop with `docker compose down`. Database data is kept. `docker compose down -v` deletes it.

After changing code or dependencies, run `docker compose up --build` again (no live reload yet).

PostgreSQL applies `DB_PASSWORD` only when the database volume is first created.

## Tests
    docker compose exec api pytest
    docker compose exec frontend npm test

Full check (stop the stack first; on Windows use Git Bash or WSL):

    bash scripts/smoke-test.sh

## Accounts
Anyone can register as a student at http://localhost:5173/register. Teachers are created by an administrator:

    docker compose exec api python -m app.cli teacher@school.org "Full Name"

Access tokens last 15 minutes and stay in browser memory. A 7-day, single-use refresh token is kept in an HttpOnly cookie.

## Curriculum and questions
Load the starting curriculum (mathematics, physics, chemistry) and the sample questions once after the first start. It is safe to repeat:

    docker compose exec api python -m app.seed

The skills and prerequisites are in `backend/app/curriculum_data.py`. The prerequisites are a first draft: have subject teachers review them. The seed adds and updates but never deletes. Circular prerequisites are rejected.

Sample questions for the distributive property are in `backend/app/question_data.py` (also a draft for teacher review). Questions that already exist are never overwritten by the seed; edit them through the API (`PATCH /api/v1/questions/{id}`, teachers only).

### Questions
- Types: `multiple_choice` and `numeric`. Math is written in LaTeX between `\\(` and `\\)`.
- Numeric tolerance is absolute: an answer is correct when `|answer - correct| <= tolerance`. If the question has a unit, the student must give it (case matters, spaces are ignored).
- Students never receive correct answers, feedback or misconception codes before answering. Confirmation questions are hidden from students.
- A question that students have answered cannot have its answers changed. Create a new question instead.
- `POST /api/v1/questions/{id}/check` marks an answer and records nothing. Recorded attempts arrive with the diagnostic and practice stages.

## Diagnostic assessment
A student starts a diagnostic from a skill page ("Check what I know"). NEXUS assesses that skill and every skill it depends on, prerequisites first.

- **3 initial questions per skill.** If all 3 are right or all 3 are wrong, the skill is settled.
- **At most 5 questions per skill in total, follow-ups included.** Each skill has 2 follow-up questions, each confirming one family of misconceptions. A wrong answer that points to a family gets that family's follow-up. The follow-up is simpler and covers the same idea. If it is also missed, the misconception is reported. If it is answered correctly, the earlier mistake is treated as a slip and nothing is reported. Two wrong answers in the same family are reported on their own.
- **Mixed results** on a skill that has extra regular questions (the distributive property has 5) ask more of them, up to the maximum, stopping early once the result cannot change.
- **Levels** use the initial questions only: 80% or more correct is "demonstrated", 40% or less is "needs attention", in between is "developing".
- **Not assessed:** a skill with fewer than 3 diagnostic questions is reported as "not assessed". NEXUS never guesses.
- Students do not see whether answers are right until the results page. Questions and their order are fixed when the assessment starts. Unfinished assessments can be resumed.

The numbers are settings: `DIAGNOSTIC_INITIAL_QUESTIONS=3`, `DIAGNOSTIC_MAX_QUESTIONS=5`, `DIAGNOSTIC_DEMONSTRATED_ACCURACY=0.8`, `DIAGNOSTIC_ATTENTION_ACCURACY=0.4`, `DIAGNOSTIC_MISCONCEPTION_TRIGGER=2` (wrong answers in a family before it is reported, counting the follow-up) and `DIAGNOSTIC_FOLLOWUP_TRIGGER=1` (wrong answers in a family before its follow-up is asked). An assessment keeps the values it started with.

## Learning paths and recommendations
`GET /api/v1/learning-paths/{skill_id}` builds the signed-in student's own path to a skill, from their completed diagnostics. There is no way to ask for another student's path.

- The path lists the skill and everything it depends on, in the order to learn them. Each step shows what the evidence says (understanding shown, developing, needs attention or not assessed), why, and what blocks it.
- **A skill opens only when all of its direct prerequisites show understanding.** Skills that do not meet this are locked, and are never recommended.
- **Skills already understood are never repeated.**
- **The next step** is the skill that can be studied now with the biggest gap (needs attention, then developing, then not yet checked), earliest in the learning order first. If nothing has been checked yet, the first step is to check what the student knows.
- **Activities** for the next step (`GET /api/v1/skills/{id}/recommendations`) are tailored: a skill that needs attention gets a lesson and targeted practice, with the specific misconceptions in words and a starting point based on the follow-up question. A developing skill gets practice only.
- **The newest assessment of a skill wins.** A newer check that could not assess a skill never erases what an older one showed.
- The same evidence always gives the same path. A circular prerequisite in the data is refused (HTTP 409) instead of looping.
- `GET /api/v1/diagnostics/{id}/result` now also lists, for each skill, the wrong answers that point to a misconception.

## The question bank
All seven skills of the initial mathematics chain have questions, in `backend/app/question_bank/` (one file per skill, a draft for teacher review):

| Skill | Requires |
|---|---|
| `integer_operations` | none |
| `fraction_operations` | integer operations |
| `combining_like_terms` | integer operations |
| `distributive_property` | integer operations |
| `inverse_operations` | integer operations |
| `linear_equations` | combining like terms, inverse operations |
| `multi_step_equations` | distributive property, linear equations |

Each skill has 3 initial questions, 2 follow-ups, an explanation of the correct answer, a hint, a difficulty (1 to 5) and, for every wrong answer, one misconception ID and a feedback sentence for the student. Tests enforce these rules (for example: the wrong answers of a question signal three different misconceptions, and each follow-up's family can be signalled by at least two initial questions). The seed makes the skills and prerequisites match `curriculum_data.py`, so re-running it also repairs older databases.

## Database changes
Migrations run when the API starts. After changing models:

    docker compose exec api alembic revision --autogenerate -m "describe change"
    docker compose cp api:/srv/alembic/versions/. backend/alembic/versions/

## Before production
Set `cookie_secure` (env `COOKIE_SECURE=true`) behind HTTPS and add login rate limiting.

## Conventions
`/health` and `/ready` sit at the root. Feature endpoints will use `/api/v1`.
