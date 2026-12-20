from collections import defaultdict

from fastapi import WebSocket


class Hub:
    """방송별 WebSocket 연결. role은 viewer 또는 admin."""

    def __init__(self):
        self.rooms: dict[int, dict[WebSocket, str]] = defaultdict(dict)

    def viewers(self, live_id: int) -> int:
        return sum(1 for role in self.rooms[live_id].values() if role == "viewer")

    async def broadcast(self, live_id: int, msg: dict, role: str | None = None):
        for ws, r in list(self.rooms[live_id].items()):
            if role is None or r == role:
                try:
                    await ws.send_json(msg)
                except Exception:
                    self.rooms[live_id].pop(ws, None)


hub = Hub()
