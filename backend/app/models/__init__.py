from datetime import datetime, timezone

from sqlalchemy import JSON, Column, ForeignKey, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)  # DB에는 UTC naive로 저장


live_product = Table(
    "live_product", Base.metadata,
    Column("live_id", ForeignKey("live.id"), primary_key=True),
    Column("product_id", ForeignKey("product.id"), primary_key=True),
)


class Product(Base):
    __tablename__ = "product"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    price: Mapped[int]
    stock: Mapped[int]
    image_url: Mapped[str] = mapped_column(default="")
    description: Mapped[str] = mapped_column(Text, default="")


class Live(Base):
    __tablename__ = "live"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    description: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(default="SCHEDULED")  # SCHEDULED | LIVE | ENDED
    source_type: Mapped[str] = mapped_column(default="CAMERA")  # CAMERA | MP4 | MOCK
    video_url: Mapped[str] = mapped_column(default="")  # MP4 방송의 영상
    scheduled_at: Mapped[datetime]
    started_at: Mapped[datetime | None]
    ended_at: Mapped[datetime | None]
    thumbnail_url: Mapped[str] = mapped_column(default="")
    replay_url: Mapped[str] = mapped_column(default="")
    is_home_pick: Mapped[bool] = mapped_column(default=False)
    featured_product_id: Mapped[int | None] = mapped_column(ForeignKey("product.id"))
    pinned_product_id: Mapped[int | None] = mapped_column(ForeignKey("product.id"))
    products: Mapped[list[Product]] = relationship(secondary=live_product, order_by=Product.id)


class PinHistory(Base):
    __tablename__ = "pin_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    live_id: Mapped[int] = mapped_column(ForeignKey("live.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"))
    pinned_at: Mapped[datetime] = mapped_column(default=utcnow)
    unpinned_at: Mapped[datetime | None]


class ChatMessage(Base):
    __tablename__ = "chat_message"
    id: Mapped[int] = mapped_column(primary_key=True)
    live_id: Mapped[int] = mapped_column(ForeignKey("live.id"))
    session_id: Mapped[str]
    nickname: Mapped[str]
    text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    live_id: Mapped[int] = mapped_column(ForeignKey("live.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"))
    session_id: Mapped[str]
    nickname: Mapped[str]
    quantity: Mapped[int]
    amount: Mapped[int]
    status: Mapped[str] = mapped_column(default="CONFIRMED")  # 모의 주문은 생성 즉시 확정
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


class EventLog(Base):
    """나중에 Kafka 토픽으로 옮길 원본 이벤트 (spec 5절)."""
    __tablename__ = "event_log"
    event_id: Mapped[str] = mapped_column(primary_key=True)
    event_type: Mapped[str] = mapped_column(index=True)
    live_id: Mapped[int] = mapped_column(index=True)
    occurred_at: Mapped[datetime] = mapped_column(default=utcnow)
    session_id: Mapped[str | None]
    product_id: Mapped[int | None]
    order_id: Mapped[int | None]
    pinned_product_id: Mapped[int | None]
    payload: Mapped[dict | None] = mapped_column(JSON)
