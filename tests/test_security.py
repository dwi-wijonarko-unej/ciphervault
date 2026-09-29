from __future__ import annotations

from datetime import timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import app
from backend.utils.token import create_access_token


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


def _upload(client: TestClient, token: str, name: str, content: bytes):
    return client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": (name, content, "text/plain")},
    )


def test_tampered_jwt_signature_returns_401():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "sec_tamper")
        parts = token.split(".")
        tampered = f"{parts[0]}.{parts[1]}.invalidsignatureXXX"
        res = client.get("/auth/me", headers={"Authorization": f"Bearer {tampered}"})
    assert res.status_code == 401


def test_expired_jwt_returns_401():
    with TestClient(app) as client:
        _, user_id = _register_and_login(client, "sec_exp")
        expired_token = create_access_token(
            subject=user_id,
            expires_delta=timedelta(seconds=-1),
        )
        res = client.get(
            "/auth/me", headers={"Authorization": f"Bearer {expired_token}"}
        )
    assert res.status_code == 401


def test_cross_user_file_detail_returns_404():
    with TestClient(app) as client:
        token_a, _ = _register_and_login(client, "sec_xua")
        token_b, _ = _register_and_login(client, "sec_xub")

        up_res = _upload(client, token_a, "secret.txt", b"secret content")
        file_id = up_res.json()["id"]

        res = client.get(
            f"/files/{file_id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )
    assert res.status_code == 404


def test_cross_user_delete_returns_404():
    with TestClient(app) as client:
        token_a, _ = _register_and_login(client, "sec_xdela")
        token_b, _ = _register_and_login(client, "sec_xdelb")

        up_res = _upload(client, token_a, "myfile.txt", b"content")
        file_id = up_res.json()["id"]

        res = client.delete(
            f"/files/{file_id}",
            headers={"Authorization": f"Bearer {token_b}"},
        )
    assert res.status_code == 404


def test_cross_user_download_returns_403():
    with TestClient(app) as client:
        token_a, _ = _register_and_login(client, "sec_xdla")
        token_b, _ = _register_and_login(client, "sec_xdlb")

        up_res = _upload(client, token_a, "dl.txt", b"download me")
        file_id = up_res.json()["id"]

        res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token_b}"},
        )
    assert res.status_code == 403


def test_search_with_sql_injection_patterns_is_safe():
    """SQLAlchemy ORM parameterization should make search immune to SQL injection."""
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "sec_sqli")
        for payload in [
            "'; DROP TABLE users; --",
            "' OR '1'='1",
            "% OR 1=1 --",
        ]:
            res = client.get(
                f"/files/search?q={payload}",
                headers={"Authorization": f"Bearer {token}"},
            )
            assert res.status_code == 200, f"Crashed on payload: {payload!r}"
