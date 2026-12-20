import re
from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.deps import get_or_404, is_admin
from app.core.config import MEDIA_HOOK_HOSTS
from app.core.db import get_db
from app.models import Live
from app.services.lives import set_status

router = APIRouter(prefix="/media")


@router.post("/auth")
async def auth(request: Request):
    """MediaMTX HTTP 인증. 송출(publish)은 관리자 토큰이 있어야 허용한다."""
    body = await request.json()
    if body.get("action") == "publish":
        # shortcut: HTTP 내부망이라 토큰이 평문으로 오간다, 외부 공개 전에 HTTPS(plan.md 이후 항목)
        if not is_admin(body.get("token") or "") or not re.fullmatch(r"live/\d+", body.get("path", "")):
            raise HTTPException(401)
    return {}


def hook_live(request: Request, path: str, db):
    if request.client.host not in MEDIA_HOOK_HOSTS:
        raise HTTPException(403)
    m = re.fullmatch(r"live/(\d+)", path)
    if not m:
        raise HTTPException(400)
    return get_or_404(db, Live, int(m.group(1)))


@router.post("/ready", status_code=204)
async def ready(request: Request, path: str, db=Depends(get_db)):
    live = hook_live(request, path, db)
    if live.status != "ENDED":
        await set_status(db, live, "LIVE")


@router.post("/notready", status_code=204)
async def notready(request: Request, path: str, db=Depends(get_db)):
    # shortcut: 송출이 끊기면 바로 종료 처리, 잠깐 끊겼다 다시 붙는 경우를 살리려면 유예 시간 추가
    live = hook_live(request, path, db)
    if live.status == "LIVE":
        await set_status(db, live, "ENDED")
