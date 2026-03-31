# ドメイン層 - ドメインサービス定義
# 単一エンティティでは表現できない業務ルールをここに置く。
# リポジトリインターフェース（ドメイン層）のみに依存し、インフラ層・フレームワークは一切知らない。
from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository


class PasswordEntryService:
    """パスワードエントリに関する業務ルールを持つドメインサービス

    複数エンティティや永続化状態の参照が必要な業務ルールを担う。
    ユースケース層はこのサービスを通じてドメインの業務ロジックを呼び出す。
    """

    def __init__(self, repository: PasswordRepository) -> None:
        # リポジトリはインターフェース型で受け取る（依存性逆転の原則）
        self._repository = repository

    def validate_for_create(self, entry: PasswordEntry) -> None:
        """登録時の業務ルールを検証する

        新規エントリのタイトルが既存の有効なエントリと重複しないことを確認する。
        エンティティ自体のフィールドバリデーションは PasswordEntry.__post_init__ が担う。
        """
        if self._repository.title_exists(entry.title):
            raise ValueError(f"タイトル '{entry.title}' は既に登録されています")

    def validate_for_update(self, current_title: str, updated_entry: PasswordEntry) -> None:
        """更新時の業務ルールを検証する

        更新後のタイトルが、自エントリ以外の有効なエントリと重複しないことを確認する。
        current_title を除外することで、タイトルを変更しない更新も正常に通過できる。
        """
        if self._repository.title_exists(
            updated_entry.title, exclude_title=current_title
        ):
            raise ValueError(
                f"タイトル '{updated_entry.title}' は既に他のエントリで使用されています"
            )
