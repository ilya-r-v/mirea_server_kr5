from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.schemas import RoomUsers

router = APIRouter(tags=["websocket"])


class RoomManager:
    def __init__(self):
        self._rooms: dict[str, list[tuple[str, WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self._rooms:
            self._rooms[room_id] = []
        self._rooms[room_id].append((username, websocket))
        await self.broadcast(room_id, {
            "type": "join",
            "room_id": room_id,
            "username": username,
        })

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self._rooms:
            self._rooms[room_id] = [
                (u, ws) for u, ws in self._rooms[room_id]
                if not (u == username and ws is websocket)
            ]
            if not self._rooms[room_id]:
                del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        for _, ws in self._rooms.get(room_id, []):
            await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return [u for u, _ in self._rooms.get(room_id, [])]


room_manager = RoomManager()


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str = ""):
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long",
                    })
                else:
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    })
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str):
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))