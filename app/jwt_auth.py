# JWT（Cookie 運搬）から検証済み username を取得する。
# JWT_USERNAME_TECH_SPEC.md の手順に沿う（検証なしデコードは認可に使わない）。
import os
from typing import Any

import jwt
from fastapi import HTTPException, Request, status


def get_verified_username(request: Request) -> str:
    """Cookie から JWT を取り出し署名検証後、username クレームを返す。"""
    cookie_name = os.getenv("COOKIE_NAME", "access_token")
    raw = request.cookies.get(cookie_name)
    if not raw:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="認証が必要です",
        )

    secret = os.getenv("JWT_SECRET_KEY") or os.getenv("SECRET_KEY")
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="認証設定が不完全です",
        )

    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    try:
        payload: dict[str, Any] = jwt.decode(
            raw,
            secret,
            algorithms=[algorithm],
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="無効なトークンです",
        ) from None

    username = payload.get("username")
    if not isinstance(username, str) or not username.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="ユーザー名をトークンから取得できませんでした",
        )
    return username.strip()
