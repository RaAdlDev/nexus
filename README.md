# NEXUS

Adaptive learning platform. Current stage: **5, diagnostic engine**.

## Requirements
Git, and Docker with Docker Compose v2 .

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

- **3 questions per skill to start.** If all 3 are right or all 3 are wrong, the skill is settled.
- **Mixed results mean more investigation:** up to **5 questions per skill**, stopping early once the result can no longer change.
- **Levels:** 80% or more correct is "demonstrated", 40% or less is "needs attention", in between is "developing".
- **Follow-up question:** when 2 or more wrong answers in a skill point to the same misconception family, a simpler confirmation question is added (it does not count towards the 3 to 5). A correct answer suggests the difficulty is with algebraic expressions. A wrong answer suggests it starts earlier.
- **Not assessed:** a skill with fewer than 3 diagnostic questions is reported as "not assessed". NEXUS never guesses.
- Students do not see whether answers are right until the results page. Questions and their order are fixed when the assessment starts. Unfinished assessments can be resumed.

The numbers are settings, with these defaults: `DIAGNOSTIC_INITIAL_QUESTIONS=3`, `DIAGNOSTIC_MAX_QUESTIONS=5`, `DIAGNOSTIC_DEMONSTRATED_ACCURACY=0.8`, `DIAGNOSTIC_ATTENTION_ACCURACY=0.4`, `DIAGNOSTIC_MISCONCEPTION_TRIGGER=2`. An assessment keeps the values it started with.

Each skill needs at least 3 questions (ideally 5, plus a confirmation question for each misconception family you want to confirm) before it can be assessed. Only the distributive property has questions so far.

## Database changes
Migrations run when the API starts. After changing models:

    docker compose exec api alembic revision --autogenerate -m "describe change"
    docker compose cp api:/srv/alembic/versions/. backend/alembic/versions/

## Before production
Set `cookie_secure` (env `COOKIE_SECURE=true`) behind HTTPS and add login rate limiting.

## Conventions
`/health` and `/ready` sit at the root. Feature endpoints will use `/api/v1`.
