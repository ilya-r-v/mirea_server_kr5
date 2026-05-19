import pytest
from fastapi.testclient import TestClient
from app.routers.websocket import room_manager


@pytest.fixture(autouse=True)
def clear_rooms():
    room_manager._rooms.clear()
    yield
    room_manager._rooms.clear()


def test_connect_to_room(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "join"
        assert msg["username"] == "alice"
        assert msg["room_id"] == "python"


def test_send_and_receive_message(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "Привет!"})
        msg = ws.receive_json()
        assert msg["type"] == "message"
        assert msg["username"] == "alice"
        assert msg["text"] == "Привет!"


def test_two_clients_same_room(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws1:
        ws1.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws2:
            ws1.receive_json()
            ws2.receive_json()

            ws1.send_json({"type": "message", "text": "Hello Bob"})
            msg1 = ws1.receive_json()
            msg2 = ws2.receive_json()

            assert msg1["text"] == "Hello Bob"
            assert msg2["text"] == "Hello Bob"


def test_different_rooms_no_cross_messages(client: TestClient):
    with client.websocket_connect("/ws/rooms/room_a?username=alice") as ws_a:
        ws_a.receive_json()
        with client.websocket_connect("/ws/rooms/room_b?username=bob") as ws_b:
            ws_b.receive_json()
            ws_a.send_json({"type": "message", "text": "Secret"})
            msg = ws_a.receive_json()
            assert msg["text"] == "Secret"
            users_a = client.get("/rooms/room_a/users").json()["users"]
            users_b = client.get("/rooms/room_b/users").json()["users"]
            assert "alice" in users_a
            assert "alice" not in users_b


def test_long_message_returns_error(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        ws.send_json({"type": "message", "text": "a" * 301})
        msg = ws.receive_json()
        assert msg["type"] == "error"
        assert "too long" in msg["detail"].lower()


def test_user_removed_after_disconnect(client: TestClient):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()

    resp = client.get("/rooms/python/users")
    assert resp.status_code == 200
    assert "alice" not in resp.json()["users"]


def test_connect_without_username_closes(client: TestClient):
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/python?username=   ") as ws:
            ws.receive_json()