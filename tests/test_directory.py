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


def test_create_root_folder():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_create")
        res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "My Documents"},
        )
    assert res.status_code == 200
    body = res.json()
    assert body["name"] == "My Documents"
    assert body["is_directory"] is True
    assert body["parent_id"] is None


def test_create_subfolder_inside_parent():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_sub")
        parent_res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "Parent"},
        )
        parent_id = parent_res.json()["id"]

        sub_res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "Child", "parent_id": parent_id},
        )
    assert sub_res.status_code == 200
    body = sub_res.json()
    assert body["parent_id"] == parent_id
    assert body["name"] == "Child"


def test_list_directory_contents_returns_items_and_breadcrumb():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_list")
        folder_res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "Listed Folder"},
        )
        folder_id = folder_res.json()["id"]

        up_res = _upload(client, token, "folder_file.txt", b"in folder")
        file_id = up_res.json()["id"]
        client.patch(
            f"/files/{file_id}/move",
            headers=_auth(token),
            json={"target_parent_id": folder_id},
        )

        res = client.get(
            f"/files/directories?parent_id={folder_id}",
            headers=_auth(token),
        )
    assert res.status_code == 200
    body = res.json()
    assert "items" in body
    assert "current_path" in body
    assert body["total"] >= 1
    # breadcrumb should contain the folder
    path_names = [crumb["name"] for crumb in body["current_path"]]
    assert "Listed Folder" in path_names


def test_delete_folder_returns_success_message():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_del")
        folder_res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "To Delete"},
        )
        folder_id = folder_res.json()["id"]

        del_res = client.delete(
            f"/files/directories/{folder_id}",
            headers=_auth(token),
        )
    assert del_res.status_code == 200
    assert "deleted" in del_res.json()["message"].lower()


def test_move_file_into_folder():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_move")
        folder_res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "Target Folder"},
        )
        folder_id = folder_res.json()["id"]

        up_res = _upload(client, token, "moveme.txt", b"move me")
        file_id = up_res.json()["id"]

        move_res = client.patch(
            f"/files/{file_id}/move",
            headers=_auth(token),
            json={"target_parent_id": folder_id},
        )
    assert move_res.status_code == 200
    assert "moved" in move_res.json()["message"].lower()


def test_duplicate_folder_name_in_same_parent_returns_409():
    with TestClient(app) as client:
        token, _ = _register_and_login(client, "dir_dup")
        client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "DuplicateFolderName"},
        )
        res = client.post(
            "/files/directories",
            headers=_auth(token),
            json={"name": "DuplicateFolderName"},
        )
    assert res.status_code == 409
