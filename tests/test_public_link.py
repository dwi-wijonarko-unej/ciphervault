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


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_create_public_link_returns_token():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_create")
        up_res = _upload(client, token, "pub.txt", b"public content")
        file_id = up_res.json()["id"]

        res = client.post(
            f"/files/{file_id}/public-link",
            headers=_auth(token),
            json={},
        )
    assert res.status_code == 200
    body = res.json()
    assert "token" in body
    assert body["token"].startswith("pl_")
    assert body["is_active"] is True


def test_public_link_downloads_file_without_auth():
    plaintext = b"Public link download - no auth required"
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_access")
        up_res = _upload(client, token, "dl.txt", plaintext)
        file_id = up_res.json()["id"]

        link_res = client.post(
            f"/files/{file_id}/public-link", headers=_auth(token), json={}
        )
        pub_token = link_res.json()["token"]

        res = client.get(f"/public/{pub_token}")
    assert res.status_code == 200
    assert res.content == plaintext


def test_public_link_wrong_password_returns_403():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_badpw")
        up_res = _upload(client, token, "pw.txt", b"protected content")
        file_id = up_res.json()["id"]

        link_res = client.post(
            f"/files/{file_id}/public-link",
            headers=_auth(token),
            json={"password": "correct_password"},
        )
        pub_token = link_res.json()["token"]

        res = client.get(f"/public/{pub_token}?password=wrong_password")
    assert res.status_code == 403


def test_public_link_correct_password_downloads():
    plaintext = b"Password protected content"
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_goodpw")
        up_res = _upload(client, token, "safe.txt", plaintext)
        file_id = up_res.json()["id"]

        link_res = client.post(
            f"/files/{file_id}/public-link",
            headers=_auth(token),
            json={"password": "mypassword"},
        )
        pub_token = link_res.json()["token"]

        res = client.get(f"/public/{pub_token}?password=mypassword")
    assert res.status_code == 200
    assert res.content == plaintext


def test_revoke_public_link_denies_future_access():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_revoke")
        up_res = _upload(client, token, "rev.txt", b"content")
        file_id = up_res.json()["id"]

        link_res = client.post(
            f"/files/{file_id}/public-link", headers=_auth(token), json={}
        )
        link_id = link_res.json()["id"]
        pub_token = link_res.json()["token"]

        revoke_res = client.delete(
            f"/public-links/{link_id}", headers=_auth(token)
        )
        assert revoke_res.status_code == 204

        res = client.get(f"/public/{pub_token}")
    assert res.status_code == 404


def test_public_link_max_access_limit_returns_410():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "pl_maxacc")
        up_res = _upload(client, token, "limited.txt", b"limited access")
        file_id = up_res.json()["id"]

        link_res = client.post(
            f"/files/{file_id}/public-link",
            headers=_auth(token),
            json={"max_access": 1},
        )
        pub_token = link_res.json()["token"]

        res1 = client.get(f"/public/{pub_token}")
        assert res1.status_code == 200

        res2 = client.get(f"/public/{pub_token}")
    assert res2.status_code == 410
