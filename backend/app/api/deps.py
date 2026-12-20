import secrets

from fastapi import Header, HTTPException

from app.core.config import ADMIN_PASSWORD


def is_admin(token: str | None) -> bool:
    return bool(token) and secrets.compare_digest(token, ADMIN_PASSWORD)


def require_admin(x_admin_token: str | None = Header(default=None)):
    # shortcut: 관리자 비밀번호 하나를 토큰으로 사용, 관리자가 여럿이 되면 계정·세션으로 교체
    if not is_admin(x_admin_token):
        raise HTTPException(401, "관리자 비밀번호가 필요합니다")


def get_or_404(db, model, id_):
    obj = db.get(model, id_)
    if not obj:
        raise HTTPException(404, f"{model.__name__} {id_} 없음")
    return obj
