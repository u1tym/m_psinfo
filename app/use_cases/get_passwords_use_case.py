# ユースケース層 - パスワードエントリ取得・検索
# 一覧取得・キーワード検索・タイトル単件取得の3パターンを担う。
# 取得処理は業務変換ロジックがないため、インフラ層への委譲がメインとなる。
from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository


class GetPasswordsUseCase:
    """パスワードエントリの一覧取得・検索を行うユースケース"""

    def __init__(self, repository: PasswordRepository) -> None:
        self._repository = repository

    def execute_all(self) -> list[PasswordEntry]:
        """有効な全エントリを取得する"""
        # ① インフラ層からデータを取得する（ドメインエンティティとして返ってくる）
        return self._repository.find_all()

    def execute_search(self, keyword: str) -> list[PasswordEntry]:
        """キーワードでエントリを検索する（タイトル・ユーザ名・サイト・メモを対象）

        空白のみのキーワードは「検索なし」として扱い、全件取得と同等の動作にする。
        """
        if not keyword.strip():
            return self._repository.find_all()
        # ① インフラ層に検索を依頼する
        return self._repository.search(keyword)

    def execute_find_by_title(self, title: str) -> PasswordEntry | None:
        """タイトルで単一エントリを取得する

        Returns:
            見つかった場合は PasswordEntry、有効なエントリが存在しない場合は None
        """
        # ① インフラ層から対象エンティティを取得する
        return self._repository.find_by_title(title)
