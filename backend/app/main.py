from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import admin, health, lives, media
from app.core.db import Base, SessionLocal, engine
from app.services.seed import seed_if_empty
from app.ws import live


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    yield


app = FastAPI(title="live_commerce", lifespan=lifespan)
for r in (health.router, lives.router, admin.router, admin.guarded, media.router):
    app.include_router(r, prefix="/api")
app.include_router(live.router)
