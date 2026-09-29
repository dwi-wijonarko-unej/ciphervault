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


def test_create_api_key_returns_prefixed_raw_key():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "apik_create")
        res = client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "test-key"},
        )
    assert res.status_code == 200
    body = res.json()
    assert body["key"].startswith("cv_")
    assert body["key_prefix"].startswith("cv_")
    assert len(body["key_prefix"]) == 12
    assert body["is_active"] is True
    assert body["label"] == "test-key"


def test_list_api_keys_returns_created_keys():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "apik_list")
        client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "key-one"},
        )
        client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "key-two"},
        )
        res = client.get("/api-keys", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    body = res.json()
    labels = [k["label"] for k in body["keys"]]
    assert "key-one" in labels
    assert "key-two" in labels


def test_revoke_api_key_removes_it_from_list():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "apik_rev")
        create_res = client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "to-revoke"},
        )
        key_id = create_res.json()["id"]

        revoke_res = client.delete(
            f"/api-keys/{key_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert revoke_res.status_code == 204

        list_res = client.get("/api-keys", headers={"Authorization": f"Bearer {token}"})
        ids = [k["id"] for k in list_res.json()["keys"]]
    assert key_id not in ids


def test_auth_via_x_api_key_header():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "apik_auth")
        create_res = client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "auth-key"},
        )
        raw_key = create_res.json()["key"]

        res = client.get("/auth/me", headers={"X-API-Key": raw_key})
    assert res.status_code == 200
    assert "username" in res.json()


def test_invalid_api_key_returns_401():
    with TestClient(app) as client:
        res = client.get(
            "/auth/me", headers={"X-API-Key": "cv_totallyinvalidkey00000000000000"}
        )
    assert res.status_code == 401


def test_revoked_api_key_no_longer_authenticates():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "apik_revauth")
        create_res = client.post(
            "/api-keys",
            headers={"Authorization": f"Bearer {token}"},
            json={"label": "revoke-auth-test"},
        )
        raw_key = create_res.json()["key"]
        key_id = create_res.json()["id"]

        # Confirm it works before revoke
        assert (
            client.get("/auth/me", headers={"X-API-Key": raw_key}).status_code == 200
        )

        client.delete(
            f"/api-keys/{key_id}",
            headers={"Authorization": f"Bearer {token}"},
        )

        res = client.get("/auth/me", headers={"X-API-Key": raw_key})
    assert res.status_code == 401
