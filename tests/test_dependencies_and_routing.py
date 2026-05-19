import pytest
from fastapi.testclient import TestClient

USER_HEADERS = {"X-User-Id": "10", "X-User-Role": "user"}
ADMIN_HEADERS = {"X-User-Id": "1", "X-User-Role": "admin"}
OTHER_USER_HEADERS = {"X-User-Id": "99", "X-User-Role": "user"}

VALID_TASK = {"title": "Test task", "status": "todo", "priority": 2}


def test_users_me(client: TestClient):
    resp = client.get("/users/me", headers=USER_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 10
    assert data["role"] == "user"


def test_users_me_no_auth(client: TestClient):
    resp = client.get("/users/me")
    assert resp.status_code == 401


def test_regular_user_forbidden_admin_stats(client: TestClient):
    resp = client.get("/admin/stats", headers=USER_HEADERS)
    assert resp.status_code == 403


def test_admin_gets_stats(client: TestClient):
    client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    client.post("/tasks", json={**VALID_TASK, "status": "done"}, headers=USER_HEADERS)

    resp = client.get("/admin/stats", headers=ADMIN_HEADERS)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 2
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_others_task(client: TestClient):
    create_resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    resp = client.delete(f"/tasks/{task_id}", headers=OTHER_USER_HEADERS)
    assert resp.status_code == 404


def test_admin_can_delete_any_task(client: TestClient):
    create_resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    resp = client.delete(f"/admin/tasks/{task_id}", headers=ADMIN_HEADERS)
    assert resp.status_code == 204


def test_admin_delete_nonexistent_task(client: TestClient):
    resp = client.delete("/admin/tasks/9999", headers=ADMIN_HEADERS)
    assert resp.status_code == 404


def test_swagger_tags_present(client: TestClient):
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    tags = {route["tags"][0] for route in resp.json()["paths"].values()
            for route in route.values() if "tags" in route}
    assert "tasks" in tags
    assert "users" in tags
    assert "admin" in tags