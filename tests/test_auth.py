from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import app


def _unique_user(prefix: str) -> dict:
    username = f"{prefix}_{uuid4().hex[:8]}"
    return {
        "username": username,
        "email": f"{username}@example.test",
        "password": "Passw0rd!",
    }


def test_register_success():
    user = _unique_user("auth_reg")
    with TestClient(app) as client:
        res = client.post("/auth/register", json=user)
    assert res.status_code == 200
    body = res.json()
    assert body["message"] == "Registration successful"
    assert body["user"]["username"] == user["username"]
    assert body["user"]["role"] == "user"
    assert body["user"]["is_active"] is True


def test_register_duplicate_username_returns_409():
    user = _unique_user("auth_dup")
    with TestClient(app) as client:
        client.post("/auth/register", json=user)
        res = client.post("/auth/register", json=user)
    assert res.status_code == 409


def test_login_success_returns_token():
    user = _unique_user("auth_login")
    with TestClient(app) as client:
        client.post("/auth/register", json=user)
        res = client.post(
            "/auth/login",
            json={"username": user["username"], "password": user["password"]},
        )
    assert res.status_code == 200
    body = res.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"
    assert body["user"]["username"] == user["username"]


def test_login_wrong_password_returns_401():
    user = _unique_user("auth_badpw")
    with TestClient(app) as client:
        client.post("/auth/register", json=user)
        res = client.post(
            "/auth/login",
            json={"username": user["username"], "password": "WrongPass123"},
        )
    assert res.status_code == 401


def test_me_returns_user_info():
    user = _unique_user("auth_me")
    with TestClient(app) as client:
        client.post("/auth/register", json=user)
        login_res = client.post(
            "/auth/login",
            json={"username": user["username"], "password": user["password"]},
        )
        token = login_res.json()["access_token"]
        res = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    body = res.json()
    assert body["username"] == user["username"]
    assert body["email"] == user["email"]
    assert "id" in body


def test_me_without_token_returns_401():
    with TestClient(app) as client:
        res = client.get("/auth/me")
    assert res.status_code == 401
