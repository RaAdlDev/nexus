from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.api.deps import require_role
from app.config import settings
from app.models import User
from app.services import auth, security

USER = {"email": "ana@example.com", "password": "correct-horse", "full_name": "Ana"}


def register(client, **changes):
    return client.post("/api/v1/auth/register", json=USER | changes)


def login(client, email=USER["email"], password=USER["password"]):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_registration_creates_a_student_with_a_hashed_password(client, db):
    response = register(client)
    assert response.status_code == 201
    assert response.json()["role"] == "student"
    assert "password" not in response.text
    stored = db.query(User).one()
    assert stored.password_hash.startswith("$argon2id$")
    assert USER["password"] not in stored.password_hash


def test_duplicate_email_is_rejected_regardless_of_case(client):
    register(client)
    assert register(client, email="ANA@example.com").status_code == 409


def test_nobody_can_register_as_teacher(client):
    assert register(client, role="teacher").status_code == 422


def test_validation_errors_do_not_echo_the_password(client):
    response = register(client, password="short")
    assert response.status_code == 422
    assert "short\"" not in response.text


def test_login_and_me(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    me = client.get("/api/v1/auth/me", headers=bearer(response.json()["access_token"]))
    assert me.json()["email"] == USER["email"]


@pytest.mark.parametrize("email,password", [(USER["email"], "wrong-password"), ("no@example.com", "whatever1")])
def test_invalid_credentials_are_rejected(client, email, password):
    register(client)
    assert login(client, email, password).status_code == 401


def test_protected_endpoint_rejects_missing_and_invalid_tokens(client):
    user_id = register(client).json()["id"]
    secret = settings.jwt_secret.get_secret_value()
    past, future = (datetime.now(UTC) + timedelta(minutes=m) for m in (-1, 5))
    bad_tokens = [
        "not-a-token",
        jwt.encode({"sub": user_id, "exp": past}, secret, algorithm="HS256"),
        jwt.encode({"sub": user_id, "exp": future}, "x" * 40, algorithm="HS256"),
        jwt.encode({"sub": user_id}, secret, algorithm="HS256"),
    ]
    assert client.get("/api/v1/auth/me").status_code == 401
    for token in bad_tokens:
        assert client.get("/api/v1/auth/me", headers=bearer(token)).status_code == 401


def test_refresh_rotates_and_logout_revokes(client):
    register(client)
    login(client)
    first = client.cookies["nexus_refresh"]
    assert client.post("/api/v1/auth/refresh").status_code == 200
    second = client.cookies["nexus_refresh"]
    assert second != first

    def refresh_with(token):
        client.cookies.clear()
        return client.post("/api/v1/auth/refresh", headers={"Cookie": f"nexus_refresh={token}"})

    assert refresh_with(first).status_code == 401  # a used token cannot be replayed
    client.post("/api/v1/auth/logout", headers={"Cookie": f"nexus_refresh={second}"})
    assert refresh_with(second).status_code == 401


def test_role_permissions(db):
    probe = FastAPI()
    probe.get("/teacher", dependencies=[Depends(require_role("teacher"))])(lambda: {})
    probe.get("/student", dependencies=[Depends(require_role("student"))])(lambda: {})
    client = TestClient(probe)
    for role, other in [("student", "teacher"), ("teacher", "student")]:
        user = auth.register(db, f"{role}@example.com", "correct-horse", role, role=role)
        headers = bearer(security.create_access_token(user.id))
        assert client.get(f"/{role}", headers=headers).status_code == 200
        assert client.get(f"/{other}", headers=headers).status_code == 403
