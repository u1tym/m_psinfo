# ユースケース層 - パスワードエントリ更新
# フロー: インフラ層で現在のエントリ取得 → ドメインエンティティで更新処理 → インフラ層に永続化
from dataclasses import dataclass

from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository
from app.domain.services.password_entry_service import PasswordEntryService


@dataclass
class UpdatePasswordInput:
    """更新ユースケースへの入力データ"""
    current_title: str    # 更新対象を特定するための現在のタイトル（パスパラメータから取得）
    new_title: str        # 更新後のタイトル（変更しない場合は current_title と同値）
    userword: str
    psword: str
    site: str | None = None
    memo: str | None = None


class UpdatePasswordUseCase:
    """パスワードエントリを更新するユースケース"""

    def __init__(self, repository: PasswordRepository) -> None:
        self._repository = repository
        self._service = PasswordEntryService(repository)

    def execute(self, input_data: UpdatePasswordInput) -> PasswordEntry:
        # ① インフラ層から現在のエントリを取得する
        existing = self._repository.find_by_title(input_data.current_title)
        if existing is None:
            raise ValueError(f"タイトル '{input_data.current_title}' のエントリが見つかりません")

        # ② ドメインエンティティの apply_update() で更新後のエンティティを生成する
        #    生成時に PasswordEntry.__post_init__ が実行され、新しい値のバリデーションも行われる
        updated_entry = existing.apply_update(
            title=input_data.new_title,
            userword=input_data.userword,
            psword=input_data.psword,
            site=input_data.site,
            memo=input_data.memo,
        )

        # ③ ドメインサービスで業務ルール（タイトルの一意性）を検証する
        #    current_title を除外することで、タイトルを変更しない更新も正常に通過できる
        self._service.validate_for_update(input_data.current_title, updated_entry)

        # ④ インフラ層に更新の永続化を依頼する
        return self._repository.update(input_data.current_title, updated_entry)
