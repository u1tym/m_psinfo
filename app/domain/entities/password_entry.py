# ドメイン層 - エンティティ定義
# このファイルはフレームワーク・外部ライブラリ・DB に一切依存しない純粋なビジネスオブジェクト。
# title が業務上の識別キー。DB の id/deleted_count はドメインが知る必要はない。
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PasswordEntry:
    """パスワード管理エンティティ

    業務上管理するパスワード情報を表すドメインオブジェクト。
    title が業務上の一意キーであり、フロントエンドとのやりとりもすべて title で行う。
    DB の id や deleted_count はインフラ層の実装詳細であり、このクラスは知らない。
    """

    title: str                # タイトル（業務上の識別キー。有効なエントリ内で一意）
    userword: str             # ユーザ名
    psword: str               # パスワード（改行を含む複数行テキストも許容）
    site: str | None = None   # 関連サイトURL（任意）
    memo: str | None = None   # 備考メモ（任意）

    def __post_init__(self) -> None:
        """業務上のフィールドバリデーション

        エンティティが生成されるたびに実行され、不正な状態での生成を防ぐ。
        """
        if not self.title or not self.title.strip():
            raise ValueError("タイトルは必須です")
        if not self.userword or not self.userword.strip():
            raise ValueError("ユーザ名は必須です")
        if not self.psword:
            raise ValueError("パスワードは必須です")

    def apply_update(
        self,
        title: str,
        userword: str,
        psword: str,
        site: str | None,
        memo: str | None,
    ) -> PasswordEntry:
        """更新後の新しいエントリインスタンスを返す

        エンティティはイミュータブルに扱い、更新は新インスタンスの生成で表現する。
        生成時に __post_init__ が実行されるため、更新値のバリデーションも行われる。
        """
        return PasswordEntry(
            title=title,
            userword=userword,
            psword=psword,
            site=site,
            memo=memo,
        )
