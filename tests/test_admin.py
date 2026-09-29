from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from backend.database import SessionLocal
from backend.main import app
from backend.models import User


def _register_and_login(client: TestClient, prefix: str) -> tuple[str, int, str]:
    username = f"{prefix}_{uuid4().hex[:8]}"
    password = "Passw0rd!"
    email = f"{username}@example.test"
    client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": password},
    )
    login_res = client.post(
        "/auth/login", json={"username": username, "password": password}
    )
    assert login_res.status_code == 200
    return login_res.json()["access_token"], login_res.json()["user"]["id"], username


def _elevate_to_admin(user_id: int) -> None:
    """Directly update role in DB. Role is checked fresh from DB on each request."""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.role = "admin"
        db.commit()
    finally:
        db.close()


def _admin_token(client: TestClient, prefix: str) -> str:
    token, user_id, _ = _register_and_login(client, prefix)
    _elevate_to_admin(user_id)
    return token


def test_admin_list_users_returns_paginated_response():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "adm_list")
        res = client.get(
            "/admin/users", headers={"Authorization": f"Bearer {admin_token}"}
        )
    assert res.status_code == 200
    body = res.json()
    assert "items" in body
    assert "total" in body
    assert "page" in body
    assert body["total"] >= 1


def test_admin_update_user_role():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "adm_role1")
        _, target_id, _ = _register_and_login(client, "adm_role2")

        res = client.patch(
            f"/admin/users/{target_id}/role",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"role": "admin"},
        )
    assert res.status_code == 200
    assert res.json()["role"] == "admin"


def test_admin_stats_returns_expected_keys():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "adm_stats")
        res = client.get(
            "/admin/stats", headers={"Authorization": f"Bearer {admin_token}"}
        )
    assert res.status_code == 200
    body = res.json()
    assert "users" in body
    assert "files" in body
    assert "total" in body["users"]
    assert "total" in body["files"]


def test_admin_delete_user():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "adm_del1")
        _, target_id, _ = _register_and_login(client, "adm_del2")

        res = client.delete(
            f"/admin/users/{target_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
    assert res.status_code == 204


def test_non_admin_cannot_access_admin_endpoints():
    with TestClient(app) as client:
        token, _, _ = _register_and_login(client, "adm_deny")
        res = client.get(
            "/admin/users", headers={"Authorization": f"Bearer {token}"}
        )
    assert res.status_code == 403
