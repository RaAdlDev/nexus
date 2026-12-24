# NEXUS

Adaptive learning platform. Current stage: **2, database and authentication**.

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

## Database changes
Migrations run when the API starts. After changing models:

    docker compose exec api alembic revision --autogenerate -m "describe change"
    docker compose cp api:/srv/alembic/versions/. backend/alembic/versions/

## Before production
Set `cookie_secure` (env `COOKIE_SECURE=true`) behind HTTPS and add login rate limiting.

## Conventions
`/health` and `/ready` sit at the root. Feature endpoints will use `/api/v1`.
