from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update

from app.api.deps import get_or_404
from app.core.db import get_db
from app.events import emit
from app.models import ChatMessage, Live, Order, Product
from app.schemas import ClickIn, OrderIn, iso, live_out
from app.services.stats import push_stats
from app.ws.hub import hub

router = APIRouter()


@router.get("/lives")
def list_lives(db=Depends(get_db)):
    return [live_out(l) | {"viewers": hub.viewers(l.id)} for l in db.scalars(select(Live).order_by(Live.scheduled_at))]


@router.get("/lives/{live_id}")
def get_live(live_id: int, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    chats = db.scalars(select(ChatMessage).where(ChatMessage.live_id == live_id)
                       .order_by(ChatMessage.id.desc()).limit(50)).all()
    return live_out(live, detail=True) | {"recent_chats": [
        {"nickname": c.nickname, "text": c.text, "created_at": iso(c.created_at)} for c in reversed(chats)]}


@router.post("/lives/{live_id}/clicks", status_code=204)
async def click(live_id: int, body: ClickIn, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    emit(db, "PRODUCT_CLICKED", live_id, session_id=body.session_id, product_id=body.product_id,
         pinned_product_id=live.pinned_product_id)
    db.commit()
    await push_stats(db, live_id)


@router.post("/lives/{live_id}/orders", status_code=201)
async def create_order(live_id: int, body: OrderIn, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    if live.status != "LIVE":
        raise HTTPException(409, "진행 중인 방송에서만 주문할 수 있습니다")
    product = get_or_404(db, Product, body.product_id)
    if product not in live.products:
        raise HTTPException(400, "이 방송의 상품이 아닙니다")
    # 재고가 충분할 때만 차감: 동시 주문에도 재고가 음수가 되지 않는다
    sold = db.execute(update(Product).where(Product.id == product.id, Product.stock >= body.quantity)
                      .values(stock=Product.stock - body.quantity)).rowcount
    if not sold:
        db.rollback()
        raise HTTPException(409, "재고가 부족합니다")
    order = Order(live_id=live_id, product_id=product.id, session_id=body.session_id,
                  nickname=body.nickname, quantity=body.quantity, amount=product.price * body.quantity)
    db.add(order)
    db.flush()
    common = dict(session_id=body.session_id, product_id=product.id, order_id=order.id,
                  pinned_product_id=live.pinned_product_id)
    emit(db, "ORDER_CREATED", live_id, **common)
    emit(db, "ORDER_CONFIRMED", live_id, **common, payload={"amount": order.amount})
    db.commit()
    db.refresh(product)
    await hub.broadcast(live_id, {"type": "stock", "product_id": product.id, "stock": product.stock})
    await push_stats(db, live_id)
    return {"id": order.id, "amount": order.amount, "status": order.status}


@router.get("/orders")
def my_orders(session_id: str, db=Depends(get_db)):
    rows = db.execute(select(Order, Product.name, Live.title)
                      .join(Product, Order.product_id == Product.id).join(Live, Order.live_id == Live.id)
                      .where(Order.session_id == session_id).order_by(Order.id.desc())).all()
    return [{"id": o.id, "live_id": o.live_id, "live_title": title, "product_name": name,
             "quantity": o.quantity, "amount": o.amount, "status": o.status,
             "created_at": iso(o.created_at)} for o, name, title in rows]
