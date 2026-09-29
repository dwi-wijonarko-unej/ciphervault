from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import app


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


def test_download_roundtrip_bytes_identical():
    plaintext = b"Download roundtrip test - bytes must be identical"
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dlrt")
        up_res = _upload(client, token, "roundtrip.txt", plaintext)
        assert up_res.status_code == 200
        file_id = up_res.json()["id"]

        down_res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert down_res.status_code == 200
    assert down_res.content == plaintext


def test_download_requires_auth():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dlauth")
        up_res = _upload(client, token, "auth.txt", b"protected")
        file_id = up_res.json()["id"]

        res = client.get(f"/files/{file_id}/download")
    assert res.status_code == 401


def test_download_wrong_user_returns_403():
    with TestClient(app) as client:
        token_a, _ = _register_and_login(client, "dlown")
        token_b, _ = _register_and_login(client, "dloth")
        up_res = _upload(client, token_a, "secret.txt", b"secret content")
        file_id = up_res.json()["id"]

        res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token_b}"},
        )
    assert res.status_code == 403


def test_download_nonexistent_file_returns_404():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dl404")
        res = client.get(
            "/files/99999999/download",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert res.status_code == 404


def test_download_content_disposition_contains_filename():
    filename = "named_file.txt"
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dlcd")
        up_res = _upload(client, token, filename, b"named content")
        file_id = up_res.json()["id"]

        res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert res.status_code == 200
    assert filename in res.headers.get("content-disposition", "")
