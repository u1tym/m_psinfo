# コントローラ層 - FastAPI ルーター定義
# HTTP リクエストを受け取り、ユースケース層を呼び出し、レスポンスを返す責務を持つ。
# title が業務上の識別キーであり、パスパラメータにも title を使用する。
# id はフロントエンドに渡さないため、リクエスト・レスポンスのどちらにも含めない。
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.deps import get_current_account_id
from app.controllers.schemas.password_schema import (
    ErrorResponse,
    PasswordCreateRequest,
    PasswordListResponse,
    PasswordResponse,
    PasswordUpdateRequest,
)
from app.domain.entities.password_entry import PasswordEntry
from app.infrastructure.database.connection import get_db
from app.infrastructure.repositories.password_repository_impl import (
    PasswordRepositoryImpl,
)
from app.use_cases.create_password_use_case import (
    CreatePasswordInput,
    CreatePasswordUseCase,
)
from app.use_cases.delete_password_use_case import DeletePasswordUseCase
from app.use_cases.get_passwords_use_case import GetPasswordsUseCase
from app.use_cases.update_password_use_case import (
    UpdatePasswordInput,
    UpdatePasswordUseCase,
)

router = APIRouter()


def _entry_to_response(entry: PasswordEntry) -> PasswordResponse:
    """ドメインエンティティをレスポンススキーマに変換するプライベート関数

    コントローラ内の各エンドポイントで共通利用し、変換ロジックの重複を避ける。
    id / deleted_count はDBの内部管理値のためレスポンスには含めない。
    """
    return PasswordResponse(
        title=entry.title,
        userword=entry.userword,
        psword=entry.psword,
        site=entry.site,
        memo=entry.memo,
    )


@router.post(
    "/passwords",
    response_model=PasswordResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse}},
    summary="パスワードエントリ登録",
)
def create_password(
    body: PasswordCreateRequest,
    db: Session = Depends(get_db),
    aid: int = Depends(get_current_account_id),
) -> PasswordResponse:
    """新しいパスワードエントリを登録します。"""
    use_case = CreatePasswordUseCase(PasswordRepositoryImpl(db, aid))
    try:
        entry = use_case.execute(
            CreatePasswordInput(
                title=body.title,
                userword=body.userword,
                psword=body.psword,
                site=body.site,
                memo=body.memo,
            )
        )
    except ValueError as e:
        # ドメイン層・ドメインサービスからの業務ルール違反を HTTP ステータスに変換する
        msg = str(e)
        code = (
            status.HTTP_409_CONFLICT
            if "既に登録" in msg or "既に他の" in msg
            else status.HTTP_422_UNPROCESSABLE_ENTITY
        )
        raise HTTPException(status_code=code, detail=msg) from e
    return _entry_to_response(entry)


@router.put(
    "/passwords/{title}",
    response_model=PasswordResponse,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
    summary="パスワードエントリ更新",
)
def update_password(
    title: str,                   # パスパラメータ: 更新対象の現在のタイトル（URL エンコード対応）
    body: PasswordUpdateRequest,
    db: Session = Depends(get_db),
    aid: int = Depends(get_current_account_id),
) -> PasswordResponse:
    """指定タイトルのパスワードエントリを更新します。

    title にはURLエンコードされた現在のタイトルを指定します（例: "My Entry" → "My%20Entry"）。
    ボディの title フィールドで更新後のタイトルを指定します。
    """
    use_case = UpdatePasswordUseCase(PasswordRepositoryImpl(db, aid))
    try:
        entry = use_case.execute(
            UpdatePasswordInput(
                current_title=title,
                new_title=body.title,
                userword=body.userword,
                psword=body.psword,
                site=body.site,
                memo=body.memo,
            )
        )
    except ValueError as e:
        msg = str(e)
        # エラーメッセージの内容でステータスコードを振り分ける
        code = (
            status.HTTP_404_NOT_FOUND
            if "見つかりません" in msg
            else status.HTTP_409_CONFLICT
        )
        raise HTTPException(status_code=code, detail=msg) from e
    return _entry_to_response(entry)


@router.delete(
    "/passwords/{title}",
    response_model=PasswordResponse,
    responses={404: {"model": ErrorResponse}},
    summary="パスワードエントリ削除",
)
def delete_password(
    title: str,
    db: Session = Depends(get_db),
    aid: int = Depends(get_current_account_id),
) -> PasswordResponse:
    """指定タイトルのパスワードエントリを削除します。"""
    use_case = DeletePasswordUseCase(PasswordRepositoryImpl(db, aid))
    try:
        entry = use_case.execute(title)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e)) from e
    return _entry_to_response(entry)


@router.get(
    "/passwords",
    response_model=PasswordListResponse,
    summary="パスワードエントリ一覧取得",
)
def list_passwords(
    # keyword が None の場合は全件取得、文字列が渡された場合は検索を行う
    keyword: str | None = Query(
        default=None,
        description="検索キーワード（タイトル・ユーザ名・サイト・メモを対象）",
    ),
    db: Session = Depends(get_db),
    aid: int = Depends(get_current_account_id),
) -> PasswordListResponse:
    """有効なパスワードエントリ一覧を取得します。keyword を指定すると絞り込み検索を行います。"""
    use_case = GetPasswordsUseCase(PasswordRepositoryImpl(db, aid))
    entries = use_case.execute_search(keyword) if keyword else use_case.execute_all()
    items = [_entry_to_response(e) for e in entries]
    return PasswordListResponse(total=len(items), items=items)


@router.get(
    "/passwords/{title}",
    response_model=PasswordResponse,
    responses={404: {"model": ErrorResponse}},
    summary="パスワードエントリ単件取得",
)
def get_password(
    title: str,
    db: Session = Depends(get_db),
    aid: int = Depends(get_current_account_id),
) -> PasswordResponse:
    """指定タイトルのパスワードエントリを取得します。"""
    use_case = GetPasswordsUseCase(PasswordRepositoryImpl(db, aid))
    entry = use_case.execute_find_by_title(title)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"タイトル '{title}' のエントリが見つかりません",
        )
    return _entry_to_response(entry)
