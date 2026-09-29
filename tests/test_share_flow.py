from __future__ import annotations

from uuid import uuid4

from fastapi.testclient import TestClient

from backend.main import app


def _register_and_login(
    client: TestClient, prefix: str
) -> tuple[str, int, str]:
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
    return (
        login_res.json()["access_token"],
        login_res.json()["user"]["id"],
        username,
    )


def _upload(client: TestClient, token: str, name: str, content: bytes):
    return client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": (name, content, "text/plain")},
    )


def test_share_and_recipient_can_download_identical_bytes():
    plaintext = b"Shared file - recipient must get identical bytes"
    with TestClient(app) as client:
        token_owner, _, _ = _register_and_login(client, "shr_own")
        token_recv, _, recv_username = _register_and_login(client, "shr_recv")

        up_res = _upload(client, token_owner, "shared.txt", plaintext)
        assert up_res.status_code == 200
        file_id = up_res.json()["id"]

        share_res = client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token_owner}"},
            json={"recipient_username": recv_username},
        )
        assert share_res.status_code == 200
        assert share_res.json()["recipient"]["username"] == recv_username

        down_res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token_recv}"},
        )
    assert down_res.status_code == 200
    assert down_res.content == plaintext


def test_share_with_self_returns_400():
    with TestClient(app) as client:
        token, _, username = _register_and_login(client, "shr_self")
        up_res = _upload(client, token, "self.txt", b"content")
        file_id = up_res.json()["id"]

        res = client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token}"},
            json={"recipient_username": username},
        )
    assert res.status_code == 400


def test_share_nonexistent_recipient_returns_404():
    with TestClient(app) as client:
        token, _, _ = _register_and_login(client, "shr_nouser")
        up_res = _upload(client, token, "file.txt", b"content")
        file_id = up_res.json()["id"]

        res = client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token}"},
            json={"recipient_username": "nonexistent_xyz_99999"},
        )
    assert res.status_code == 404


def test_duplicate_share_returns_409():
    with TestClient(app) as client:
        token_owner, _, _ = _register_and_login(client, "shr_dup1")
        _, _, recv_username = _register_and_login(client, "shr_dup2")

        up_res = _upload(client, token_owner, "dup.txt", b"content")
        file_id = up_res.json()["id"]

        client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token_owner}"},
            json={"recipient_username": recv_username},
        )
        res = client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token_owner}"},
            json={"recipient_username": recv_username},
        )
    assert res.status_code == 409


def test_revoke_share_denies_recipient_access():
    with TestClient(app) as client:
        token_owner, _, _ = _register_and_login(client, "shr_rev1")
        token_recv, _, recv_username = _register_and_login(client, "shr_rev2")

        up_res = _upload(client, token_owner, "revoke.txt", b"secret")
        file_id = up_res.json()["id"]

        share_res = client.post(
            f"/files/{file_id}/share",
            headers={"Authorization": f"Bearer {token_owner}"},
            json={"recipient_username": recv_username},
        )
        share_id = share_res.json()["id"]

        # Confirm recipient can download before revoke
        assert (
            client.get(
                f"/files/{file_id}/download",
                headers={"Authorization": f"Bearer {token_recv}"},
            ).status_code
            == 200
        )

        revoke_res = client.delete(
            f"/files/shares/{share_id}",
            headers={"Authorization": f"Bearer {token_owner}"},
        )
        assert revoke_res.status_code == 200

        # Access must now be denied
        res = client.get(
            f"/files/{file_id}/download",
            headers={"Authorization": f"Bearer {token_recv}"},
        )
    assert res.status_code == 403
