from datetime import datetime

from pydantic import BaseModel, Field


class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0)
    stock: int = Field(ge=0)
    image_url: str = ""
    description: str = ""


class LiveIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = ""
    source_type: str = Field(default="CAMERA", pattern="^(CAMERA|MP4|MOCK)$")
    video_url: str = ""
    scheduled_at: datetime
    thumbnail_url: str = ""
    is_home_pick: bool = False
    product_ids: list[int] = []
    featured_product_id: int | None = None


class PinIn(BaseModel):
    product_id: int | None  # None이면 고정 해제


class OrderIn(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=10)
    session_id: str = Field(min_length=1, max_length=64)
    nickname: str = Field(min_length=1, max_length=20)


class ClickIn(BaseModel):
    product_id: int
    session_id: str = Field(min_length=1, max_length=64)


class LoginIn(BaseModel):
    password: str


def product_out(p):
    return {"id": p.id, "name": p.name, "price": p.price, "stock": p.stock,
            "image_url": p.image_url, "description": p.description}


def iso(dt):
    return dt.isoformat() + "Z" if dt else None


def live_out(live, detail=False):
    featured = next((p for p in live.products if p.id == live.featured_product_id), None)
    out = {
        "id": live.id, "title": live.title, "description": live.description,
        "status": live.status, "source_type": live.source_type,
        "scheduled_at": iso(live.scheduled_at), "started_at": iso(live.started_at),
        "ended_at": iso(live.ended_at), "thumbnail_url": live.thumbnail_url,
        "replay_url": live.replay_url, "is_home_pick": live.is_home_pick,
        "featured_product": product_out(featured) if featured else None,
        "product_count": len(live.products),
    }
    if detail:
        out |= {"video_url": live.video_url, "stream_path": f"live/{live.id}",
                "pinned_product_id": live.pinned_product_id,
                "featured_product_id": live.featured_product_id,
                "products": [product_out(p) for p in live.products]}
    return out
