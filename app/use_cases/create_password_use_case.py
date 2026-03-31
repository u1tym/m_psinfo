# ユースケース層 - パスワードエントリ登録
# ユースケースは「何をするか」の手順を定義するオーケストレーター。
# 業務ルールはドメイン層（PasswordEntry / PasswordEntryService）が持つ。
from dataclasses import dataclass

from app.domain.entities.password_entry import PasswordEntry
from app.domain.repositories.password_repository import PasswordRepository
from app.domain.services.password_entry_service import PasswordEntryService


@dataclass
class CreatePasswordInput:
    """登録ユースケースへの入力データ

    コントローラ層のリクエストスキーマをドメイン層に引き渡すための中間オブジェクト。
    Pydantic モデルをユースケース層に持ち込まないことで層の分離を保つ。
    """
    title: str
    userword: str
    psword: str
    site: str | None = None
    memo: str | None = None


class CreatePasswordUseCase:
    """パスワードエントリを新規登録するユースケース"""

    def __init__(self, repository: PasswordRepository) -> None:
        self._repository = repository
        # ドメインサービスにリポジトリを渡す（ドメインサービス内で業務ルールが使用する）
        self._service = PasswordEntryService(repository)

    def execute(self, input_data: CreatePasswordInput) -> PasswordEntry:
        # ① ドメインエンティティを生成する
        #    PasswordEntry.__post_init__ でフィールドの業務バリデーションが実行される
        entry = PasswordEntry(
            title=input_data.title,
            userword=input_data.userword,
            psword=input_data.psword,
            site=input_data.site,
            memo=input_data.memo,
        )

        # ② ドメインサービスで業務ルール（タイトルの一意性）を検証する
        #    インフラ層への問い合わせはドメインサービスの内部で行われる
        self._service.validate_for_create(entry)

        # ③ インフラ層に永続化を依頼する
        return self._repository.create(entry)
