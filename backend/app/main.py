from fastapi import FastAPI

from app.api import health

app = FastAPI(title="live_commerce")
app.include_router(health.router, prefix="/api")
