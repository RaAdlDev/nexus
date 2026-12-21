# NEXUS

Adaptive learning platform. Current stage: **1, project setup**.

## Requirements
Git, and Docker with Docker Compose v2 (Docker Desktop on Windows or macOS).

## Start
    cp .env.example .env        # then change DB_PASSWORD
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

Full Stage 1 check (stop the stack first; on Windows use Git Bash or WSL):

    bash scripts/smoke-test.sh

## Conventions
`/health` and `/ready` sit at the root. Feature endpoints will use `/api/v1`.
