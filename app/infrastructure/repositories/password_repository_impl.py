# インフラストラクチャ層 - リポジトリ実装（PostgreSQL）
# PasswordRepository インターフェースの具体的な DB 操作実装。
# title を業務キーとして操作し、DB の id / deleted_count / aid はここにだけ存在を知らせる。
# aid はリポジトリ生成時に固定し、当該アカウントの行のみを対象とする。
# 上位層（ドメイン・ユースケース・コントローラ）は id / deleted_count を一切知らない。
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository
from app.infrastructure.database.models import PasswordModel


def _to_entity(model: PasswordModel) -> PasswordEntry:
    """ORMモデルをドメインエンティティに変換するプライベート関数

    id / deleted_count は DB の管理カラムであり、業務概念ではないためエンティティに含めない。
    この変換をインフラ層内に閉じ込めることで、上位層が ORM モデルに依存しない構造を保つ。
    """
    return PasswordEntry(
        title=model.title,
        userword=model.userword,
        psword=model.psword,
        site=model.site,
        memo=model.memo,
    )


def _next_deleted_count(db: Session, aid: int, title: str) -> int:
    """同一アカウント・同一タイトルの論理削除済みと重複しない、1 以上の最小整数を返す

    uq_master_title 制約（aid, title, deleted_count の複合ユニーク）に違反しないための
    値算出ロジック。deleted_count の概念はこの関数とその呼び出し元にのみ存在する。

    例: 既存の deleted_count が {1, 3} の場合 → 2 を返す
    """
    rows = (
        db.query(PasswordModel.deleted_count)
        .filter(
            PasswordModel.aid == aid,
            PasswordModel.title == title,
            PasswordModel.deleted_count > 0,
        )
        .all()
    )
    existing = {row.deleted_count for row in rows}
    count = 1
    while count in existing:
        count += 1
    return count


class PasswordRepositoryImpl(PasswordRepository):
    """PasswordRepository の PostgreSQL 実装"""

    def __init__(self, db: Session, aid: int) -> None:
        # FastAPI の依存性注入でリクエストごとに生成されたセッションを受け取る
        self._db = db
        self._aid = aid

    def create(self, entry: PasswordEntry) -> PasswordEntry:
        model = PasswordModel(
            aid=self._aid,
            title=entry.title,
            userword=entry.userword,
            psword=entry.psword,
            site=entry.site,
            memo=entry.memo,
            deleted_count=0,  # 新規登録は必ず有効状態（未削除）で作成する
        )
        self._db.add(model)
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def update(self, current_title: str, entry: PasswordEntry) -> PasswordEntry:
        # title（業務キー）と deleted_count == 0（有効なエントリ）で対象を特定する
        # DB の id は上位層が知らないため、インフラ層が内部的に解決する
        model = (
            self._db.query(PasswordModel)
            .filter(
                PasswordModel.aid == self._aid,
                PasswordModel.title == current_title,
                PasswordModel.deleted_count == 0,
            )
            .first()
        )
        if model is None:
            raise ValueError(f"タイトル '{current_title}' のエントリが見つかりません")

        model.title = entry.title
        model.userword = entry.userword
        model.psword = entry.psword
        model.site = entry.site
        model.memo = entry.memo
        self._db.commit()
        self._db.refresh(model)
        return _to_entity(model)

    def delete(self, title: str) -> PasswordEntry:
        """論理削除による削除処理

        物理削除は行わず deleted_count を更新することで「削除済み」状態にする。
        これは DB の実装詳細であり、呼び出し元（ユースケース層）は知らなくてよい。
        """
        model = (
            self._db.query(PasswordModel)
            .filter(
                PasswordModel.aid == self._aid,
                PasswordModel.title == title,
                PasswordModel.deleted_count == 0,
            )
            .first()
        )
        if model is None:
            raise ValueError(f"タイトル '{title}' のエントリが見つかりません")

        # 削除前のエンティティを保持し、削除後のレスポンス用に返す
        deleted_entry = _to_entity(model)
        # 同一タイトルの削除済みレコードと重複しない deleted_count 値を算出してセットする
        model.deleted_count = _next_deleted_count(self._db, self._aid, model.title)
        self._db.commit()
        return deleted_entry

    def find_by_title(self, title: str) -> PasswordEntry | None:
        # deleted_count == 0 のレコードのみを取得（有効なエントリのみ）
        model = (
            self._db.query(PasswordModel)
            .filter(
                PasswordModel.aid == self._aid,
                PasswordModel.title == title,
                PasswordModel.deleted_count == 0,
            )
            .first()
        )
        return _to_entity(model) if model else None

    def find_all(self) -> list[PasswordEntry]:
        models = (
            self._db.query(PasswordModel)
            .filter(
                PasswordModel.aid == self._aid,
                PasswordModel.deleted_count == 0,
            )
            .order_by(PasswordModel.id)  # 登録順（ID昇順）で返す（id はインフラ内部でのみ使用）
            .all()
        )
        return [_to_entity(m) for m in models]

    def search(self, keyword: str) -> list[PasswordEntry]:
        like_pattern = f"%{keyword}%"
        models = (
            self._db.query(PasswordModel)
            .filter(
                PasswordModel.aid == self._aid,
                PasswordModel.deleted_count == 0,
                # ilike は PostgreSQL の大文字小文字を区別しない LIKE 検索
                # title / userword / site / memo のいずれかにキーワードが含まれれば合致
                or_(
                    PasswordModel.title.ilike(like_pattern),
                    PasswordModel.userword.ilike(like_pattern),
                    PasswordModel.site.ilike(like_pattern),
                    PasswordModel.memo.ilike(like_pattern),
                ),
            )
            .order_by(PasswordModel.id)
            .all()
        )
        return [_to_entity(m) for m in models]

    def title_exists(self, title: str, exclude_title: str | None = None) -> bool:
        query = self._db.query(PasswordModel).filter(
            PasswordModel.aid == self._aid,
            PasswordModel.title == title,
            PasswordModel.deleted_count == 0,
        )
        if exclude_title is not None:
            # 自エントリのタイトルを除外することで、タイトル未変更の更新も正常に通過できる
            query = query.filter(PasswordModel.title != exclude_title)
        return query.first() is not None
