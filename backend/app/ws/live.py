from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.api.deps import is_admin
from app.core.db import SessionLocal
from app.events import emit
from app.models import ChatMessage, Live
from app.schemas import iso
from app.services.stats import push_stats
from app.ws.hub import hub

router = APIRouter()


@router.websocket("/ws/lives/{live_id}")
async def live_socket(ws: WebSocket, live_id: int, session_id: str, nickname: str = "익명",
                      role: str = "viewer"):
    nickname = nickname.strip()[:20] or "익명"
    session_id = session_id[:64]
    with SessionLocal() as db:
        if not db.get(Live, live_id):
            await ws.close(code=4404)
            return
        await ws.accept()
        # 관리자는 첫 메시지로 토큰을 보낸다. URL 쿼리는 nginx·uvicorn 접근 로그에 남기 때문
        if role == "admin":
            try:
                ok = is_admin((await ws.receive_json()).get("token"))
            except (WebSocketDisconnect, ValueError, AttributeError):
                return
            if not ok:
                await ws.close(code=4401)
                return
        else:
            role = "viewer"
        hub.rooms[live_id][ws] = role
        if role == "viewer":
            emit(db, "LIVE_ENTER", live_id, session_id=session_id)
            db.commit()
        await hub.broadcast(live_id, {"type": "viewer_count", "count": hub.viewers(live_id)})
        await push_stats(db, live_id)
        try:
            while True:
                msg = await ws.receive_json()
                text = str(msg.get("text", "")).strip()[:200]
                if msg.get("type") != "chat" or not text:
                    continue
                chat = ChatMessage(live_id=live_id, session_id=session_id, nickname=nickname, text=text)
                db.add(chat)
                live = db.get(Live, live_id)
                emit(db, "CHAT_SENT", live_id, session_id=session_id,
                     pinned_product_id=live.pinned_product_id, payload={"text": text})
                db.commit()
                await hub.broadcast(live_id, {"type": "chat", "nickname": nickname, "text": text,
                                              "created_at": iso(chat.created_at), "admin": role == "admin"})
                await push_stats(db, live_id)
        except (WebSocketDisconnect, ValueError):
            pass
        finally:
            hub.rooms[live_id].pop(ws, None)
            if role == "viewer":
                emit(db, "LIVE_EXIT", live_id, session_id=session_id)
                db.commit()
            await hub.broadcast(live_id, {"type": "viewer_count", "count": hub.viewers(live_id)})
            await push_stats(db, live_id)
