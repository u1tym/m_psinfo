# インフラストラクチャ層 - データベース接続設定
# .env から接続情報を読み込み、SQLAlchemy エンジンとセッションファクトリを生成する。
import os
from collections.abc import Generator

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# .env ファイルを環境変数に読み込む（既に設定済みの環境変数は上書きしない）
load_dotenv()

# 環境変数が未設定の場合はデフォルト値を使用する
_DB_SERVER = os.getenv("DB_SERVER", "localhost")
_DB_PORT = os.getenv("DB_PORT", "5432")
_DB_DATABASE = os.getenv("DB_DATABASE", "tamtdb")
_DB_USERNAME = os.getenv("DB_USERNAME", "tamtuser")
_DB_PASSWORD = os.getenv("DB_PASSWORD", "TAMTTAMT")

# psycopg2 ドライバを使った PostgreSQL 接続 URL を組み立てる
DATABASE_URL = (
    f"postgresql+psycopg2://{_DB_USERNAME}:{_DB_PASSWORD}"
    f"@{_DB_SERVER}:{_DB_PORT}/{_DB_DATABASE}"
)

# echo=False にすることで本番環境で SQL ログを抑制する（デバッグ時は True に変更可）
engine = create_engine(DATABASE_URL, echo=False)

# autocommit=False: トランザクションを明示的にコミットするまで反映しない
# autoflush=False: クエリ前の自動フラッシュを無効にし、意図しない SQL 発行を防ぐ
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """FastAPIの依存性注入用DBセッションジェネレータ

    各リクエストに1つのセッションを割り当て、レスポンス送信後に必ずクローズする。
    try/finally により例外発生時もセッションリークを防ぐ。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
