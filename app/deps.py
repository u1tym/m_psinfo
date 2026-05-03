# FastAPI 依存性 — JWT の username と DB の accounts を突合して aid を渡す。
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.infrastructure.database.connection import get_db
from app.infrastructure.database.models import AccountModel
from app.jwt_auth import get_verified_username


def get_current_account_id(
    request: Request,
    db: Session = Depends(get_db),
) -> int:
    """検証済み JWT の username に対応する public.accounts.id を返す。"""
    username = get_verified_username(request)
    row = (
        db.query(AccountModel)
        .filter(
            AccountModel.username == username,
            AccountModel.is_deleted.is_(False),
        )
        .first()
    )
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ユーザーが見つからないか無効です",
        )
    return row.id
