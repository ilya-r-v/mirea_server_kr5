import pytest
from fastapi.testclient import TestClient

USER_HEADERS = {"X-User-Id": "10"}
OTHER_USER_HEADERS = {"X-User-Id": "99"}

VALID_TASK = {
    "title": "Написать тесты",
    "description": "Интеграционные тесты",
    "status": "todo",
    "priority": 3,
}


def test_create_task_success(client: TestClient):
    resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == VALID_TASK["title"]
    assert data["owner_id"] == 10
    assert data["id"] == 1


def test_create_task_short_title(client: TestClient):
    resp = client.post("/tasks", json={**VALID_TASK, "title": "ab"}, headers=USER_HEADERS)
    assert resp.status_code == 422


def test_create_task_no_auth(client: TestClient):
    resp = client.post("/tasks", json=VALID_TASK)
    assert resp.status_code == 401


def test_user_sees_only_own_tasks(client: TestClient):
    client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    client.post("/tasks", json=VALID_TASK, headers=OTHER_USER_HEADERS)

    resp = client.get("/tasks", headers=USER_HEADERS)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["owner_id"] == 10


def test_filter_by_status(client: TestClient):
    client.post("/tasks", json={**VALID_TASK, "status": "todo"}, headers=USER_HEADERS)
    client.post("/tasks", json={**VALID_TASK, "status": "done"}, headers=USER_HEADERS)

    resp = client.get("/tasks?status=todo", headers=USER_HEADERS)
    assert all(t["status"] == "todo" for t in resp.json())


def test_filter_by_min_priority(client: TestClient):
    client.post("/tasks", json={**VALID_TASK, "priority": 1}, headers=USER_HEADERS)
    client.post("/tasks", json={**VALID_TASK, "priority": 4}, headers=USER_HEADERS)

    resp = client.get("/tasks?min_priority=3", headers=USER_HEADERS)
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == 4


def test_update_task_status(client: TestClient):
    create_resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    resp = client.patch(f"/tasks/{task_id}/status", json={"status": "done"}, headers=USER_HEADERS)
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_get_task_404_wrong_owner(client: TestClient):
    create_resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    resp = client.get(f"/tasks/{task_id}", headers=OTHER_USER_HEADERS)
    assert resp.status_code == 404


def test_get_task_404_nonexistent(client: TestClient):
    resp = client.get("/tasks/9999", headers=USER_HEADERS)
    assert resp.status_code == 404


def test_delete_task_success(client: TestClient):
    create_resp = client.post("/tasks", json=VALID_TASK, headers=USER_HEADERS)
    task_id = create_resp.json()["id"]

    resp = client.delete(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert resp.status_code == 204

    get_resp = client.get(f"/tasks/{task_id}", headers=USER_HEADERS)
    assert get_resp.status_code == 404


def test_health_endpoint(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "env" in data