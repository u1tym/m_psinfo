# コントローラ層 - Pydantic スキーマ定義
# HTTP リクエスト/レスポンスのデータ構造とバリデーションを定義する。
# FastAPI が OpenAPI ドキュメント（Swagger UI）を自動生成するために利用する。
# ドメインエンティティ（PasswordEntry）とは別クラスとして定義し、
# HTTP の都合でドメイン層が影響を受けないようにする。
# id はフロントエンドに渡さず、フロントエンドからも受け取らない。
from pydantic import BaseModel, Field


class PasswordCreateRequest(BaseModel):
    """パスワードエントリ登録リクエスト"""

    title: str = Field(..., description="タイトル（有効なエントリ内で一意）")
    userword: str = Field(..., description="ユーザ名")
    psword: str = Field(..., description="パスワード（複数行可）")
    site: str | None = Field(default=None, description="サイトのURL")
    memo: str | None = Field(default=None, description="メモ")


class PasswordUpdateRequest(BaseModel):
    """パスワードエントリ更新リクエスト

    パスパラメータの title が更新対象の識別キー。
    title フィールドに更新後のタイトルを指定する（変更しない場合は現在のタイトルをそのまま渡す）。
    """

    title: str = Field(..., description="更新後のタイトル（変更しない場合は現在のタイトルと同じ値）")
    userword: str = Field(..., description="ユーザ名")
    psword: str = Field(..., description="パスワード（複数行可）")
    site: str | None = Field(default=None, description="サイトのURL")
    memo: str | None = Field(default=None, description="メモ")


class PasswordResponse(BaseModel):
    """パスワードエントリレスポンス

    id はDBの内部管理キーであり、フロントエンドとのやりとりには使わない。
    title が業務上の識別キーとなる。
    """

    title: str = Field(..., description="タイトル")
    userword: str = Field(..., description="ユーザ名")
    psword: str = Field(..., description="パスワード")
    site: str | None = Field(default=None, description="サイトのURL")
    memo: str | None = Field(default=None, description="メモ")

    model_config = {"from_attributes": True}


class PasswordListResponse(BaseModel):
    """パスワードエントリ一覧レスポンス"""

    total: int = Field(..., description="件数")
    items: list[PasswordResponse] = Field(..., description="エントリ一覧")


class ErrorResponse(BaseModel):
    """エラーレスポンス

    HTTPException の detail フィールドと対応する構造。
    Swagger UI のエラーレスポンス例として利用される。
    """

    detail: str = Field(..., description="エラーメッセージ")
