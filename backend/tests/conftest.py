import os
import tempfile

os.environ["DB_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["ADMIN_PASSWORD"] = "test-admin"
os.environ["MEDIA_HOOK_HOSTS"] = "testclient"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.seed import seed_if_empty  # noqa: E402

ADMIN = {"X-Admin-Token": "test-admin"}


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_if_empty(db)
    with TestClient(app) as c:
        yield c


def recv(ws, type_, **match):
    """type_이고 match 값이 같은 메시지가 올 때까지 받는다."""
    while True:
        msg = ws.receive_json()
        if msg["type"] == type_ and all(msg.get(k) == v for k, v in match.items()):
            return msg
