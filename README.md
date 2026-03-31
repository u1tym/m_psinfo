# パスワード管理 API

FastAPI + PostgreSQL を用いたパスワード管理用 RESTful API です。
クリーンアーキテクチャを採用し、保守性・拡張性を重視した設計になっています。

---

## 目次

1. [必要な環境](#必要な環境)
2. [ディレクトリ構成](#ディレクトリ構成)
3. [セットアップ](#セットアップ)
4. [起動方法](#起動方法)
5. [API エンドポイント一覧](#api-エンドポイント一覧)
6. [アーキテクチャ説明](#アーキテクチャ説明)
7. [環境変数](#環境変数)

---

## 必要な環境

| ソフトウェア | バージョン |
|---|---|
| Python | 3.11 以上 |
| PostgreSQL | 14 以上 |

---

## ディレクトリ構成

```
m_ps/
├── .env                          # 環境変数（DB接続情報）
├── requirements.txt              # Python依存パッケージ
├── main.py                       # アプリケーションエントリーポイント
├── README.md                     # 本ファイル
├── API_DB_SPEC.md                # API・DB仕様書
└── app/
    ├── domain/                   # ドメイン層
    │   ├── entities/
    │   │   └── password_entry.py     # パスワードエントリエンティティ
    │   └── repositories/
    │       └── password_repository.py # リポジトリインターフェース
    ├── use_cases/                # ユースケース層
    │   ├── create_password_use_case.py
    │   ├── update_password_use_case.py
    │   ├── delete_password_use_case.py
    │   └── get_passwords_use_case.py
    ├── infrastructure/           # インフラストラクチャ層
    │   ├── database/
    │   │   ├── connection.py         # DB接続・セッション管理
    │   │   └── models.py             # SQLAlchemy ORMモデル
    │   └── repositories/
    │       └── password_repository_impl.py # リポジトリ実装
    └── controllers/              # コントローラ層
        ├── schemas/
        │   └── password_schema.py    # Pydantic リクエスト/レスポンススキーマ
        └── password_router.py        # FastAPI ルーター
```

---

## セットアップ

### 1. リポジトリの取得

```bash
cd m_ps
```

### 2. 仮想環境の作成と有効化

```bash
# 仮想環境作成
python -m venv .venv

# 有効化（Windows PowerShell）
.venv\Scripts\Activate.ps1

# 有効化（Mac / Linux）
source .venv/bin/activate
```

### 3. 依存パッケージのインストール

```bash
pip install -r requirements.txt
```

### 4. 環境変数の確認

`.env` ファイルが存在することを確認します。内容はデフォルトで以下のように設定されています。

```env
DB_SERVER=localhost
DB_DATABASE=tamtdb
DB_PORT=5432
DB_USERNAME=tamtuser
DB_PASSWORD=TAMTTAMT
```

接続先に合わせて変更してください。

### 5. データベースの確認

PostgreSQL に以下のスキーマ・テーブルが作成済みであることを確認してください。

```sql
CREATE SCHEMA psinfo;

CREATE TABLE psinfo.master (
    id            SERIAL  PRIMARY KEY,
    title         TEXT    NOT NULL,
    userword      TEXT    NOT NULL,
    psword        TEXT    NOT NULL,
    site          TEXT,
    memo          TEXT,
    deleted_count INT     NOT NULL DEFAULT 0
);

ALTER TABLE psinfo.master
    ADD CONSTRAINT uq_master_title UNIQUE (title, deleted_count);
```

---

## 起動方法

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

起動後、以下の URL にアクセスできます。

| URL | 説明 |
|---|---|
| http://localhost:8000/docs | Swagger UI（インタラクティブAPI仕様書） |
| http://localhost:8000/redoc | ReDoc（読みやすいAPI仕様書） |
| http://localhost:8000/health | ヘルスチェック |

---

## API エンドポイント一覧

すべてのエンドポイントは `/api/v1` プレフィックスを持ちます。
`id` はDBの内部管理キーであり、フロントエンドとのやりとりには使いません。業務上の識別は **title** で行います。

| メソッド | パス | 説明 |
|---|---|---|
| `POST` | `/api/v1/passwords` | パスワードエントリ登録 |
| `PUT` | `/api/v1/passwords/{title}` | パスワードエントリ更新 |
| `DELETE` | `/api/v1/passwords/{title}` | パスワードエントリ削除 |
| `GET` | `/api/v1/passwords` | 一覧取得（全件 or キーワード検索） |
| `GET` | `/api/v1/passwords/{title}` | 単件取得 |

> タイトルにスペースや日本語が含まれる場合はURLエンコードが必要です（例: `"Googleアカウント"` → `"Google%E3%82%A2%E3%82%AB%E3%82%A6%E3%83%B3%E3%83%88"`）。
> タイトルに `/` を含めることはできません。

### 登録 (POST /api/v1/passwords)

**リクエストボディ (JSON)**

```json
{
  "title": "Googleアカウント",
  "userword": "user@example.com",
  "psword": "MyP@ssword123",
  "site": "https://accounts.google.com",
  "memo": "メインアカウント"
}
```

**レスポンス (201 Created)**

```json
{
  "title": "Googleアカウント",
  "userword": "user@example.com",
  "psword": "MyP@ssword123",
  "site": "https://accounts.google.com",
  "memo": "メインアカウント"
}
```

### 更新 (PUT /api/v1/passwords/{title})

パスに現在のタイトル（URLエンコード済み）を指定します。ボディの `title` に更新後のタイトルを指定します（変更しない場合は現在のタイトルと同値）。

**リクエストボディ (JSON)**

```json
{
  "title": "Googleアカウント",
  "userword": "user@example.com",
  "psword": "NewP@ssword456",
  "site": "https://accounts.google.com",
  "memo": "パスワード変更済み"
}
```

### 削除 (DELETE /api/v1/passwords/{title})

ボディ不要。対象エントリを削除します（内部的には論理削除）。

### 一覧取得 (GET /api/v1/passwords)

クエリパラメータ `keyword` を指定すると、タイトル・ユーザ名・サイト・メモを対象とした部分一致検索を行います。

```
GET /api/v1/passwords           # 全件取得
GET /api/v1/passwords?keyword=Google  # キーワード検索
```

**レスポンス (200 OK)**

```json
{
  "total": 1,
  "items": [
    {
      "title": "Googleアカウント",
      "userword": "user@example.com",
      "psword": "MyP@ssword123",
      "site": "https://accounts.google.com",
      "memo": "メインアカウント"
    }
  ]
}
```

---

## アーキテクチャ説明

本プロジェクトはクリーンアーキテクチャを採用しています。各層の責務は以下の通りです。

```
[コントローラ層] ← HTTP リクエスト/レスポンスの変換
      ↓
[ユースケース層] ← ビジネスロジック（登録・更新・削除・検索）
      ↓
[ドメイン層]    ← エンティティ定義、リポジトリインターフェース
      ↓
[インフラ層]    ← DB接続、ORM、リポジトリ実装
```

- **依存方向は常に内側（ドメイン層）へ向かう**ため、DB や フレームワークを差し替えてもドメインロジックに影響しません。
- ユースケース層はドメイン層のインターフェース（抽象クラス）のみに依存し、具体的な実装（PostgreSQL など）は知りません。

---

## 環境変数

| 変数名 | 説明 | デフォルト値 |
|---|---|---|
| `DB_SERVER` | PostgreSQL サーバホスト | `localhost` |
| `DB_DATABASE` | データベース名 | `tamtdb` |
| `DB_PORT` | ポート番号 | `5432` |
| `DB_USERNAME` | ユーザ名 | `tamtuser` |
| `DB_PASSWORD` | パスワード | `TAMTTAMT` |
