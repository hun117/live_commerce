from datetime import timedelta

from sqlalchemy import func, select

from app.models import ChatMessage, EventLog, Order, Product, utcnow
from app.ws.hub import hub


def count(db, live_id, event_type, since=None):
    q = select(func.count()).select_from(EventLog).where(
        EventLog.live_id == live_id, EventLog.event_type == event_type)
    if since:
        q = q.where(EventLog.occurred_at >= since)
    return db.scalar(q)


def live_stats(db, live_id):
    orders = db.execute(select(func.count(), func.coalesce(func.sum(Order.amount), 0)).where(
        Order.live_id == live_id, Order.status == "CONFIRMED")).one()
    return {
        "viewers": hub.viewers(live_id),
        "chats_per_min": count(db, live_id, "CHAT_SENT", utcnow() - timedelta(seconds=60)),
        "clicks": count(db, live_id, "PRODUCT_CLICKED"),
        "orders": orders[0],
        "order_amount": orders[1],
    }


async def push_stats(db, live_id):
    await hub.broadcast(live_id, {"type": "stats", **live_stats(db, live_id)}, role="admin")


def report(db, live):
    events = db.scalars(select(EventLog).where(EventLog.live_id == live.id)
                        .order_by(EventLog.occurred_at)).all()
    start = live.started_at or (events[0].occurred_at if events else utcnow())

    viewers, peak, current, minutes = set(), 0, 0, {}
    for e in events:
        if e.event_type == "LIVE_ENTER":
            viewers.add(e.session_id)
            current += 1
            peak = max(peak, current)
        elif e.event_type == "LIVE_EXIT":
            current = max(current - 1, 0)
        key = {"CHAT_SENT": "chats", "PRODUCT_CLICKED": "clicks", "ORDER_CONFIRMED": "orders"}.get(e.event_type)
        if key:
            m = max(int((e.occurred_at - start).total_seconds() // 60), 0)
            minutes.setdefault(m, {"minute": m, "chats": 0, "clicks": 0, "orders": 0})[key] += 1

    orders = db.scalars(select(Order).where(Order.live_id == live.id, Order.status == "CONFIRMED")).all()
    buyers = {o.session_id for o in orders}
    chatters = set(db.scalars(select(ChatMessage.session_id).where(ChatMessage.live_id == live.id)))
    per_product = []
    for p in db.scalars(select(Product).where(Product.id.in_([p.id for p in live.products]))):
        per_product.append({
            "product_id": p.id, "name": p.name,
            "clicks": sum(1 for e in events if e.event_type == "PRODUCT_CLICKED" and e.product_id == p.id),
            "orders": sum(1 for o in orders if o.product_id == p.id),
            "amount": sum(o.amount for o in orders if o.product_id == p.id),
        })
    last = max(minutes) if minutes else 0
    return {
        "unique_viewers": len(viewers),
        "peak_viewers": peak,
        "chats": sum(1 for e in events if e.event_type == "CHAT_SENT"),
        "chat_participation": round(len(chatters & viewers) / len(viewers), 3) if viewers else 0,
        "orders": len(orders),
        "buyers": len(buyers),
        "order_amount": sum(o.amount for o in orders),
        "conversion": round(len(buyers & viewers) / len(viewers), 3) if viewers else 0,
        "products": per_product,
        "timeline": [minutes.get(m, {"minute": m, "chats": 0, "clicks": 0, "orders": 0}) for m in range(last + 1)],
        "marks": [{"minute": max(int((e.occurred_at - start).total_seconds() // 60), 0),
                   "type": e.event_type, "product_id": e.product_id}
                  for e in events if e.event_type in ("PRODUCT_PINNED", "PRODUCT_UNPINNED")],
    }
