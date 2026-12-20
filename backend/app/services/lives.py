from app.events import emit
from app.models import PinHistory, utcnow
from app.ws.hub import hub


async def set_status(db, live, status):
    """방송 상태 변경과 이벤트·알림을 한 곳에서 처리한다."""
    if live.status == status:
        return
    now = utcnow()
    live.status = status
    if status == "LIVE":
        live.started_at = now
        emit(db, "LIVE_STARTED", live.id)
    elif status == "ENDED":
        live.ended_at = now
        if live.pinned_product_id:
            await set_pin(db, live, None)
        if live.source_type == "CAMERA" and live.started_at:
            secs = int((now - live.started_at).total_seconds()) + 1
            start = live.started_at.isoformat() + "Z"
            live.replay_url = f"/playback/get?path=live/{live.id}&start={start}&duration={secs}s&format=mp4"
        elif live.source_type == "MP4":
            live.replay_url = live.video_url
        emit(db, "LIVE_ENDED", live.id)
    db.commit()
    await hub.broadcast(live.id, {"type": "status", "status": status})


async def set_pin(db, live, product_id):
    now = utcnow()
    if live.pinned_product_id:
        last = db.query(PinHistory).filter_by(live_id=live.id, unpinned_at=None).first()
        if last:
            last.unpinned_at = now
        emit(db, "PRODUCT_UNPINNED", live.id, product_id=live.pinned_product_id)
    live.pinned_product_id = product_id
    if product_id:
        db.add(PinHistory(live_id=live.id, product_id=product_id, pinned_at=now))
        emit(db, "PRODUCT_PINNED", live.id, product_id=product_id)
    db.commit()
    await hub.broadcast(live.id, {"type": "pin", "product_id": product_id})
