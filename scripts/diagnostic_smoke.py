"""Runs a whole diagnostic against a live API"""
import os

import httpx

api = httpx.Client(base_url=os.environ.get("API_URL", "http://localhost:8000/api/v1"), timeout=15)
user = {"email": "diagnostic-smoke@example.com", "password": "smoke-password"}
api.post("/auth/register", json=user | {"full_name": "Diagnostic Smoke"})  
api.headers["Authorization"] = "Bearer " + api.post("/auth/login", json=user).raise_for_status().json()["access_token"]

state = api.post("/diagnostics", json={"target_skill_id": os.environ["SKILL_ID"]}).raise_for_status().json()
while state["phase"] == "question":  # always choose the first option
    question = state["question"]
    answer = {"question_id": question["id"], "option_id": question["options"][0]["id"]}
    state = api.post(f"/diagnostics/{state['id']}/answers", json=answer).raise_for_status().json()
result = api.post(f"/diagnostics/{state['id']}/complete").raise_for_status().json()

assert api.get(f"/diagnostics/{state['id']}/result").json() == result
assert any(skill["answered"] >= 3 for skill in result["skills"]), result
print("Diagnostic completed:", result["summary"])
