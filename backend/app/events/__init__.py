from uuid import uuid4

from app.models import EventLog


def emit(db, event_type: str, live_id: int, **fields):
    """이벤트를 event_log에 남긴다. Kafka로 옮길 때 이 함수만 바꾼다 (commit은 호출한 쪽)."""
    db.add(EventLog(event_id=str(uuid4()), event_type=event_type, live_id=live_id, **fields))
