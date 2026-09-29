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


def test_delete_file_removes_it_from_listing():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "fm_del")
        up_res = _upload(client, token, "todelete.txt", b"delete me")
        file_id = up_res.json()["id"]

        del_res = client.delete(f"/files/{file_id}", headers=_auth(token))
        assert del_res.status_code == 200
        assert "deleted" in del_res.json()["message"].lower()

        list_res = client.get("/files", headers=_auth(token))
        ids = [item["id"] for item in list_res.json()["items"]]
    assert file_id not in ids


def test_delete_file_by_wrong_user_returns_404():
    with TestClient(app) as client:
        token_a, _ = _register_and_login(client, "fm_dela")
        token_b, _ = _register_and_login(client, "fm_delb")

        up_res = _upload(client, token_a, "owned.txt", b"owned by A")
        file_id = up_res.json()["id"]

        res = client.delete(f"/files/{file_id}", headers=_auth(token_b))
    assert res.status_code == 404


def test_search_files_by_name():
    unique_name = f"findme_{uuid4().hex[:6]}.txt"
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "fm_search")
        _upload(client, token, unique_name, b"searchable content")
        _upload(client, token, "other_file.txt", b"other content")

        res = client.get(f"/files/search?q={unique_name}", headers=_auth(token))
    assert res.status_code == 200
    body = res.json()
    assert body["total"] >= 1
    names = [item["filename_original"] for item in body["items"]]
    assert any(unique_name in n for n in names)


def test_search_returns_empty_for_no_match():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "fm_empty")
        _upload(client, token, "myfile.txt", b"content")

        res = client.get(
            "/files/search?q=zzz_no_match_xyzxyz_99999",
            headers=_auth(token),
        )
    assert res.status_code == 200
    assert res.json()["total"] == 0


def test_verify_integrity_passes_for_valid_file():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "fm_verify")
        up_res = _upload(client, token, "verify.txt", b"integrity check content")
        file_id = up_res.json()["id"]

        res = client.post(f"/files/{file_id}/verify", headers=_auth(token))
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "passed" in body["message"].lower()
