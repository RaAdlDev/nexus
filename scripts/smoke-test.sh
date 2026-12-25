#Stop the container first smoke test use 5173 port and the backend use 8000 port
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
dc exec -T api pytest -q -p no:cacheprovider
dc exec -T frontend npm test

sql "CREATE TABLE smoke_check (id int); INSERT INTO smoke_check VALUES (42);"
dc down
dc up -d --wait
test "$(sql 'SELECT id FROM smoke_check')" = "42"
echo "Smoke test passed"
