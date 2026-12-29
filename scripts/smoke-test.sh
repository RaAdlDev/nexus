#!/usr/bin/env bash
# Acceptance test for Stages 1 to 5. Uses its own project and volume, so development data is untouched.
# Stop the development stack first: both use ports 8000 and 5173.
set -euo pipefail
cd "$(dirname "$0")/.."
dc() { docker compose -p nexus-smoke "$@"; }
sql() { dc exec -T db psql -U nexus_user -d nexus -v ON_ERROR_STOP=1 -tAc "$1"; }
trap 'dc down -v >/dev/null 2>&1' EXIT

dc config --quiet
dc up -d --build --wait
curl -fsS http://localhost:8000/health; echo
curl -fsS http://localhost:8000/ready; echo
curl -fsS http://localhost:5173/health; echo   # through the frontend proxy
curl -fsS http://localhost:5173/ready; echo
# Register, log in and read the profile through the frontend proxy.
auth=http://localhost:5173/api/v1/auth
json='Content-Type: application/json'
curriculum=http://localhost:5173/api/v1
curl -fsS -H "$json" -d '{"email":"smoke@example.com","password":"smoke-password","full_name":"Smoke"}' $auth/register; echo
token=$(curl -fsS -H "$json" -d '{"email":"smoke@example.com","password":"smoke-password"}' $auth/login | cut -d'"' -f4)
curl -fsS -H "Authorization: Bearer $token" $auth/me; echo
# Load the curriculum and read it back as a signed-in user.
dc exec -T api python -m app.seed
subjects=$(curl -fsS -H "Authorization: Bearer $token" $curriculum/subjects)
test "$(echo "$subjects" | grep -o '"slug"' | wc -l)" = 3
echo "$subjects"
# Questions: a student sees 5 questions and no answer information.
skill_id=$(sql "SELECT id FROM skills WHERE slug = 'distributive_property'")
questions=$(curl -fsS -H "Authorization: Bearer $token" $curriculum/skills/$skill_id/questions)
test "$(echo "$questions" | grep -o '"prompt"' | wc -l)" = 5
! echo "$questions" | grep -qiE 'is_correct|misconception|feedback|explanation'
# A complete diagnostic, answered through the API.
dc exec -T -e SKILL_ID="$skill_id" api python - < scripts/diagnostic_smoke.py
dc exec -T api pytest -q -p no:cacheprovider
dc exec -T frontend npm test

sql "CREATE TABLE smoke_check (id int); INSERT INTO smoke_check VALUES (42);"
dc down
dc up -d --wait
test "$(sql 'SELECT id FROM smoke_check')" = "42"
echo "Smoke test passed"
