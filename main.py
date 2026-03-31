# アプリケーションのエントリーポイント
# uvicorn main:app --reload で起動する
from fastapi import FastAPI

from app.controllers.password_router import router as password_router

app = FastAPI(
    title="パスワード管理API",
    description="パスワード情報を管理するためのRESTful API",
    version="1.0.0",
)

# /api/v1 プレフィックスを全エンドポイントに付与する
app.include_router(password_router, prefix="/api/v1", tags=["passwords"])


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """サーバの死活監視用エンドポイント。ロードバランサやコンテナのヘルスチェックに利用する。"""
    return {"status": "ok"}
