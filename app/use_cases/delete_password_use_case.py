# ユースケース層 - パスワードエントリ削除
# フロー: インフラ層で現在のエントリ取得 → ドメイン層で削除可否確認 → インフラ層に削除を依頼
# 削除の具体的な手段（論理削除かどうかなど）はインフラ層の実装詳細であり、このクラスは知らない。
from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository


class DeletePasswordUseCase:
    """パスワードエントリを削除するユースケース"""

    def __init__(self, repository: PasswordRepository) -> None:
        self._repository = repository

    def execute(self, title: str) -> PasswordEntry:
        # ① インフラ層から現在のエントリを取得する
        existing = self._repository.find_by_title(title)
        if existing is None:
            raise ValueError(f"タイトル '{title}' のエントリが見つかりません")

        # ② ドメイン層での削除可否確認
        #    現時点では特別な業務制約はないが、将来的にドメインルール（例: 削除禁止フラグなど）
        #    が追加される場合はここで existing に対してドメインメソッドを呼び出す

        # ③ インフラ層に削除を依頼する
        return self._repository.delete(title)
