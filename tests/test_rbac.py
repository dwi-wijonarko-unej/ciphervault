from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from backend.database import SessionLocal
from backend.main import app
from backend.models import User


def _register_and_login(client: TestClient, prefix: str) -> tuple[str, int]:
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
    return login_res.json()["access_token"], login_res.json()["user"]["id"]


def _elevate_to_admin(user_id: int) -> None:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.role = "admin"
        db.commit()
    finally:
        db.close()


def _admin_token(client: TestClient, prefix: str) -> str:
    token, user_id = _register_and_login(client, prefix)
    _elevate_to_admin(user_id)
    return token


def test_admin_can_access_system_config():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "rbac_admcfg")
        res = client.get(
            "/system/config", headers={"Authorization": f"Bearer {admin_token}"}
        )
    assert res.status_code == 200


def test_regular_user_cannot_access_system_config():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "rbac_usrcfg")
        res = client.get(
            "/system/config", headers={"Authorization": f"Bearer {token}"}
        )
    assert res.status_code == 403


def test_admin_can_update_user_roles():
    with TestClient(app) as client:
        admin_token = _admin_token(client, "rbac_role1")
        _, target_id = _register_and_login(client, "rbac_role2")

        res = client.patch(
            f"/admin/users/{target_id}/role",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"role": "admin"},
        )
    assert res.status_code == 200
    assert res.json()["role"] == "admin"


def test_regular_user_blocked_from_all_admin_and_system_endpoints():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "rbac_block")

        protected = [
            ("GET", "/admin/users"),
            ("GET", "/admin/stats"),
            ("GET", "/system/config"),
            ("GET", "/system/status"),
        ]

        for method, url in protected:
            res = client.request(
                method, url, headers={"Authorization": f"Bearer {token}"}
            )
            assert res.status_code == 403, (
                f"Expected 403 for {method} {url}, got {res.status_code}"
            )
