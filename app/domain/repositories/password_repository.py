# ドメイン層 - リポジトリインターフェース定義
# 業務操作をメソッドとして定義する抽象クラス。
# title が業務上の識別キーであり、すべての操作は title で対象を特定する。
# DB の id は業務・ユースケース層が意識しないため、このインターフェースに含めない。
from abc import ABC, abstractmethod

from app.domain.entities.password_entry import PasswordEntry


class PasswordRepository(ABC):
    """パスワードリポジトリのインターフェース

    ユースケース層・ドメインサービスはこの抽象クラスのみを参照する。
    DB 実装を差し替えても上位層のコードを変更する必要がない（依存性逆転の原則）。
    """

    @abstractmethod
    def create(self, entry: PasswordEntry) -> PasswordEntry:
        """新規パスワードエントリを登録する

        Returns:
            永続化後のエンティティ（内容は引数と同一だが永続化済み）
        """
        ...

    @abstractmethod
    def update(self, current_title: str, entry: PasswordEntry) -> PasswordEntry:
        """既存パスワードエントリを更新する

        Args:
            current_title: 更新対象を特定するための現在のタイトル
            entry: 更新後の内容を持つエンティティ（title が変更されている場合もある）

        対象エントリが存在しない場合は ValueError を送出する。
        """
        ...

    @abstractmethod
    def delete(self, title: str) -> PasswordEntry:
        """パスワードエントリを削除する

        削除の具体的な手段（物理削除・論理削除など）は実装クラスに委ねる。

        Returns:
            削除されたエントリの内容
        """
        ...

    @abstractmethod
    def find_by_title(self, title: str) -> PasswordEntry | None:
        """タイトルでパスワードエントリを取得する

        有効（削除されていない）なエントリのみを返す。
        見つからない場合は None を返す。
        """
        ...

    @abstractmethod
    def find_all(self) -> list[PasswordEntry]:
        """有効な全パスワードエントリを取得する"""
        ...

    @abstractmethod
    def search(self, keyword: str) -> list[PasswordEntry]:
        """キーワードで有効なパスワードエントリを検索する

        title / userword / site / memo を対象に大文字小文字を区別しない部分一致検索を行う。
        """
        ...

    @abstractmethod
    def title_exists(self, title: str, exclude_title: str | None = None) -> bool:
        """有効なエントリ内に同一タイトルが存在するか確認する

        ドメインサービスからタイトルの一意性チェックに使用される。

        Args:
            title: チェック対象のタイトル
            exclude_title: 更新時に自エントリを除外するための現在のタイトル（登録時は None）
        """
        ...
