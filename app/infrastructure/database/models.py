# インフラストラクチャ層 - SQLAlchemy ORMモデル定義
# psinfo.master テーブルの構造を Python クラスとしてマッピングする。
# ドメインエンティティ（PasswordEntry）とは別クラスとして定義し、
# ORM の都合でドメイン層を汚染しない設計を維持する。
from sqlalchemy import Boolean, Column, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """全 ORM モデルの基底クラス。SQLAlchemy 2.x のスタイルに準拠。"""
    pass


class AccountModel(Base):
    """public.accounts — JWT の username と突合して aid を解決するために使用する。

    パスワード API が参照するのは id / username / is_deleted のみ。
    """

    __tablename__ = "accounts"

    id: int = Column(Integer, primary_key=True)
    username: str = Column(String, nullable=False)
    is_deleted: bool = Column(Boolean, nullable=False)


class PasswordModel(Base):
    """psinfo.master テーブルのORMモデル

    schema="psinfo" を指定することで PostgreSQL のスキーマを明示的に参照する。
    テーブル定義の詳細は API_DB_SPEC.md を参照。
    """

    __tablename__ = "master"
    # PostgreSQL の psinfo スキーマを指定（デフォルトの public スキーマではない）
    __table_args__ = {"schema": "psinfo"}

    id: int = Column(Integer, primary_key=True, autoincrement=True)
    aid: int = Column(Integer, nullable=False)
    title: str = Column(Text, nullable=False)
    userword: str = Column(Text, nullable=False)
    psword: str = Column(Text, nullable=False)  # 改行を含む複数行テキストも格納可能
    site: str | None = Column(Text, nullable=True)
    memo: str | None = Column(Text, nullable=True)
    # 0: 未削除、1以上: 論理削除済み（uq_master_title: aid, title, deleted_count の一部）
    deleted_count: int = Column(Integer, nullable=False, default=0)
