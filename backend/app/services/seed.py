import json
from datetime import timedelta
from pathlib import Path

from sqlalchemy import select

from app.models import Live, Product, utcnow

SEED = Path(__file__).resolve().parents[3] / "data" / "seed" / "seed.json"


def seed_if_empty(db):
    if db.scalar(select(Product.id).limit(1)):
        return
    data = json.loads(SEED.read_text(encoding="utf-8"))
    products = [Product(**p) for p in data["products"]]
    db.add_all(products)
    now = utcnow()
    for item in data["lives"]:
        at = now + timedelta(hours=item["offset_hours"])
        ended = item["status"] == "ENDED"
        db.add(Live(
            title=item["title"], description=item["description"], status=item["status"],
            source_type=item["source_type"], video_url=item.get("video_url", ""),
            replay_url=item.get("replay_url", ""), scheduled_at=at,
            started_at=at if item["status"] != "SCHEDULED" else None,
            ended_at=at + timedelta(hours=1) if ended else None,
            is_home_pick=item.get("home_pick", False),
            products=[products[i - 1] for i in item["products"]],
            featured_product_id=None,
            thumbnail_url=products[item["featured"] - 1].image_url,
        ))
    db.flush()
    for live, item in zip(db.scalars(select(Live).order_by(Live.id)), data["lives"]):
        live.featured_product_id = products[item["featured"] - 1].id
    db.commit()
