from sqlalchemy import select

from app.core.db import SessionLocal
from app.models import EventLog
from tests.conftest import ADMIN, recv


def events(type_):
    with SessionLocal() as db:
        return db.scalars(select(EventLog).where(EventLog.event_type == type_)).all()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_lives_list_and_detail(client):
    lives = client.get("/api/lives").json()
    assert len(lives) == 5
    assert sum(l["is_home_pick"] for l in lives) == 1
    assert all(l["viewers"] == 0 for l in lives)
    assert all(l["featured_product"] for l in lives)
    detail = client.get("/api/lives/1").json()
    assert detail["stream_path"] == "live/1"
    assert [p["id"] for p in detail["products"]] == [1, 2, 3]
    assert client.get("/api/lives/999").status_code == 404


def test_admin_requires_token(client):
    assert client.get("/api/admin/products").status_code == 401
    assert client.get("/api/admin/products", headers={"X-Admin-Token": "wrong"}).status_code == 401
    assert client.get("/api/admin/products", headers=ADMIN).status_code == 200
    assert client.post("/api/admin/login", json={"password": "wrong"}).status_code == 401
    assert client.post("/api/admin/login", json={"password": "test-admin"}).status_code == 204


def test_create_live_keeps_one_home_pick(client):
    body = {"title": "새 방송", "scheduled_at": "2026-12-25T10:00:00Z", "product_ids": [1, 2],
            "featured_product_id": 2, "is_home_pick": True}
    created = client.post("/api/admin/lives", json=body, headers=ADMIN).json()
    assert created["featured_product"]["id"] == 2
    picks = [l["id"] for l in client.get("/api/lives").json() if l["is_home_pick"]]
    assert picks == [created["id"]]
    bad = body | {"featured_product_id": 5}
    assert client.post("/api/admin/lives", json=bad, headers=ADMIN).status_code == 400


def order(client, live_id, product_id, qty):
    return client.post(f"/api/lives/{live_id}/orders", json={
        "product_id": product_id, "quantity": qty, "session_id": "s1", "nickname": "구매자"})


def test_order_stock_and_rules(client):
    assert order(client, 2, 4, 10).status_code == 201
    assert order(client, 2, 4, 10).status_code == 201
    assert order(client, 2, 4, 1).status_code == 409  # 재고 20 소진
    assert client.get("/api/lives/2").json()["products"][0]["stock"] == 0
    assert order(client, 1, 1, 1).status_code == 409  # 예정 방송
    assert order(client, 2, 1, 1).status_code == 400  # 다른 방송 상품
    assert len(events("ORDER_CONFIRMED")) == 2
    mine = client.get("/api/orders", params={"session_id": "s1"}).json()
    assert len(mine) == 2 and mine[0]["amount"] == 890000


def test_media_auth(client):
    def auth(**body):
        return client.post("/api/media/auth", json=body).status_code
    assert auth(action="publish", path="live/1", token="") == 401
    assert auth(action="publish", path="live/1", token="wrong") == 401
    assert auth(action="publish", path="live/1", query="token=test-admin") == 401  # 쿼리는 받지 않는다
    assert auth(action="publish", path="other", token="test-admin") == 401
    assert auth(action="publish", path="live/1", token="test-admin") == 200
    assert auth(action="read", path="live/1", token="") == 200


def test_media_hooks_set_status(client, monkeypatch):
    assert client.post("/api/media/ready", params={"path": "live/1"}).status_code == 204
    assert client.get("/api/lives/1").json()["status"] == "LIVE"
    assert client.post("/api/media/notready", params={"path": "live/1"}).status_code == 204
    live = client.get("/api/lives/1").json()
    assert live["status"] == "ENDED"
    assert live["replay_url"].startswith("/playback/get?path=live/1&start=")
    import app.api.media as media
    monkeypatch.setattr(media, "MEDIA_HOOK_HOSTS", set())
    assert client.post("/api/media/ready", params={"path": "live/4"}).status_code == 403


def test_websocket_chat_pin_stats_and_report(client):
    with client.websocket_connect("/ws/lives/2?session_id=admin&role=admin") as admin, \
         client.websocket_connect("/ws/lives/2?session_id=v1&nickname=시청자") as viewer:
        admin.send_json({"type": "auth", "token": "test-admin"})
        recv(admin, "stats", viewers=1)
        viewer.send_json({"type": "chat", "text": "사이즈 문의요"})
        assert recv(viewer, "chat")["text"] == "사이즈 문의요"
        recv(admin, "stats", chats_per_min=1)

        assert client.post("/api/admin/lives/2/pin", json={"product_id": 5}, headers=ADMIN).status_code == 200
        assert recv(viewer, "pin")["product_id"] == 5
        client.post("/api/lives/2/clicks", json={"product_id": 5, "session_id": "v1"})
        assert client.post("/api/lives/2/orders", json={
            "product_id": 5, "quantity": 2, "session_id": "v1", "nickname": "시청자"}).status_code == 201
        assert recv(viewer, "stock")["stock"] == 23

    assert events("PRODUCT_CLICKED")[0].pinned_product_id == 5
    assert events("CHAT_SENT")[0].session_id == "v1"
    r = client.get("/api/admin/lives/2/report", headers=ADMIN).json()["report"]
    assert (r["unique_viewers"], r["peak_viewers"], r["chats"], r["orders"], r["buyers"]) == (1, 1, 1, 1, 1)
    assert r["conversion"] == 1.0 and r["order_amount"] == 118000
    assert {"product_id": 5, "name": "전기 그릴 팬", "clicks": 1, "orders": 1, "amount": 118000} in r["products"]
    assert r["marks"][0]["type"] == "PRODUCT_PINNED"


def test_websocket_admin_needs_token(client):
    import pytest
    from starlette.websockets import WebSocketDisconnect
    with client.websocket_connect("/ws/lives/2?session_id=x&role=admin") as ws:
        ws.send_json({"type": "auth", "token": "wrong"})
        with pytest.raises(WebSocketDisconnect) as e:
            ws.receive_json()
    assert e.value.code == 4401
