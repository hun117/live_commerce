from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.api.deps import get_or_404, is_admin, require_admin
from app.core.db import get_db
from app.models import Live, Product
from app.schemas import LiveIn, LoginIn, PinIn, ProductIn, live_out, product_out
from app.services.lives import set_pin, set_status
from app.services.stats import live_stats, report

router = APIRouter(prefix="/admin")
guarded = APIRouter(prefix="/admin", dependencies=[Depends(require_admin)])


@router.post("/login", status_code=204)
def login(body: LoginIn):
    if not is_admin(body.password):
        raise HTTPException(401, "비밀번호가 틀렸습니다")


@guarded.get("/products")
def list_products(db=Depends(get_db)):
    return [product_out(p) for p in db.scalars(select(Product).order_by(Product.id))]


@guarded.post("/products", status_code=201)
def create_product(body: ProductIn, db=Depends(get_db)):
    p = Product(**body.model_dump())
    db.add(p)
    db.commit()
    return product_out(p)


@guarded.put("/products/{product_id}")
def update_product(product_id: int, body: ProductIn, db=Depends(get_db)):
    p = get_or_404(db, Product, product_id)
    for k, v in body.model_dump().items():
        setattr(p, k, v)
    db.commit()
    return product_out(p)


def apply_live(db, live, body: LiveIn):
    data = body.model_dump()
    ids = data.pop("product_ids")
    live.products = list(db.scalars(select(Product).where(Product.id.in_(ids))))
    if data["featured_product_id"] not in [None, *ids]:
        raise HTTPException(400, "대표 상품은 판매 상품 중에서 골라야 합니다")
    if data["is_home_pick"]:  # 홈 상단 방송은 하나만
        for other in db.scalars(select(Live).where(Live.is_home_pick, Live.id != live.id)):
            other.is_home_pick = False
    for k, v in data.items():
        setattr(live, k, v.replace(tzinfo=None) if k == "scheduled_at" else v)
    if not live.thumbnail_url and live.products:
        live.thumbnail_url = live.products[0].image_url


@guarded.post("/lives", status_code=201)
def create_live(body: LiveIn, db=Depends(get_db)):
    live = Live(title=body.title, scheduled_at=body.scheduled_at)
    db.add(live)
    apply_live(db, live, body)
    db.commit()
    return live_out(live, detail=True)


@guarded.put("/lives/{live_id}")
def update_live(live_id: int, body: LiveIn, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    apply_live(db, live, body)
    db.commit()
    return live_out(live, detail=True)


@guarded.post("/lives/{live_id}/start")
async def start_live(live_id: int, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    if live.source_type == "CAMERA":
        raise HTTPException(400, "카메라 방송은 송출이 시작되면 자동으로 LIVE가 됩니다")
    await set_status(db, live, "LIVE")
    return live_out(live, detail=True)


@guarded.post("/lives/{live_id}/end")
async def end_live(live_id: int, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    await set_status(db, live, "ENDED")
    return live_out(live, detail=True)


@guarded.post("/lives/{live_id}/pin")
async def pin(live_id: int, body: PinIn, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    if body.product_id is not None and body.product_id not in [p.id for p in live.products]:
        raise HTTPException(400, "이 방송의 상품이 아닙니다")
    await set_pin(db, live, body.product_id)
    return {"pinned_product_id": live.pinned_product_id}


@guarded.get("/lives/{live_id}/stats")
def stats(live_id: int, db=Depends(get_db)):
    get_or_404(db, Live, live_id)
    return live_stats(db, live_id)


@guarded.get("/lives/{live_id}/report")
def live_report(live_id: int, db=Depends(get_db)):
    live = get_or_404(db, Live, live_id)
    return live_out(live, detail=True) | {"report": report(db, live)}
