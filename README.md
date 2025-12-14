# FastAPI 予約管理システム

Strapi + FastAPI による予約管理システムの FastAPI 実装です。

## 概要

このプロジェクトは、Strapi（Headless CMS）をバックエンドに、FastAPI で予約確定 API を実装した予約管理システムです。TimeSlot ロック方式により同時予約を防止します。

## 🐳 Docker で動かす（推奨）

Docker を使用すると、すべての依存関係が自動的にセットアップされます。

### クイックスタート

```bash
# 環境変数ファイルを作成
cp .env.docker .env

# すべてのサービスを起動
docker compose up -d

# ログを確認
docker compose logs -f
```

詳細は **[Docker セットアップガイド](docs/docker-setup.md)** を参照してください。

### Makefile コマンド（便利）

```bash
make setup    # 初期セットアップ
make up       # サービスを起動
make logs     # ログを表示
make down     # サービスを停止
make help     # コマンド一覧を表示
```

## 機能

- 予約作成（TimeSlot ロック方式による同時予約防止）
- 予約取得
- 予約キャンセル

## アーキテクチャ

```
[ Web / Mobile App ]
        ↓
[ FastAPI ]  ← 予約可否判定 / ロック / トランザクション
        ↓
[ Strapi ]   ← 管理画面 / マスタ / CRUD
        ↓
[ PostgreSQL ]
```

## ローカル環境でのセットアップ（Docker なし）

Docker を使用しない場合の手順です。

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`.env.example` を `.env` にコピーして、環境変数を設定します。

```bash
cp .env.example .env
```

`.env` ファイルを編集して、Strapi の URL と API トークンを設定します：

```env
STRAPI_URL=http://localhost:1337
STRAPI_API_TOKEN=your_strapi_api_token_here
```

### 3. アプリケーションの起動

```bash
uvicorn app.main:app --reload
```

アプリケーションは `http://localhost:8000` で起動します。

## API ドキュメント

FastAPI の自動生成ドキュメントが利用可能です：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API エンドポイント

### 予約作成

```http
POST /api/reservations
Content-Type: application/json

{
  "customer_name": "田中太郎",
  "customer_email": "tanaka@example.com",
  "date": "2025-01-15",
  "start_time": "10:00:00",
  "end_time": "11:00:00",
  "staff_id": 1,
  "menu_id": 1
}
```

### 予約取得

```http
GET /api/reservations/{reservation_id}
```

### 予約キャンセル

```http
PUT /api/reservations/{reservation_id}/cancel
```

## プロジェクト構造

```
Strapi-booking-demo/
├── app/
│   ├── main.py           # FastAPI アプリケーション
│   ├── models.py         # Pydantic モデル
│   ├── services.py       # ビジネスロジック
│   ├── strapi_client.py  # Strapi API クライアント
│   └── config.py         # 設定管理
├── docs/
│   └── archtechture.md   # 設計ドキュメント
├── requirements.txt      # 依存関係
├── .env.example          # 環境変数テンプレート
└── README.md             # このファイル
```

## 同時予約防止の仕組み

### TimeSlot ロック方式（推奨）

1. **TimeSlot 検索**: 利用可能な TimeSlot を検索
2. **TimeSlot ロック**: `is_available` を `false` に更新
3. **重複チェック**: 既存予約の有無を確認
4. **予約作成**: 予約レコードを作成

この方式により、複数のユーザーが同時に予約しようとしても、最初にロックを取得したユーザーのみが予約できます。

## Strapi 側の準備

このアプリケーションを動作させるには、以下の Strapi コンテンツタイプが必要です：

- **Store（店舗）**
- **Staff（スタッフ）**
- **Menu（メニュー）**
- **TimeSlot（予約枠）**
- **Reservation（予約）**

### 詳細なセットアップ手順

- **🐳 Docker セットアップ**: [`docs/docker-setup.md`](docs/docker-setup.md) - Docker での起動方法（推奨）
- **⚡ クイックスタート**: [`docs/quick-start.md`](docs/quick-start.md) - ローカル環境で最速で動かす手順
- **📋 詳細セットアップ**: [`docs/strapi-setup.md`](docs/strapi-setup.md) - Strapi の詳細な設定方法
- **🏗️ 設計ドキュメント**: [`docs/archtechture.md`](docs/archtechture.md) - システム全体の設計

## 開発

### コード構成

- `app/main.py`: FastAPI アプリケーションのエントリーポイント
- `app/models.py`: リクエスト/レスポンスの Pydantic モデル
- `app/services.py`: 予約処理のビジネスロジック
- `app/strapi_client.py`: Strapi API との通信
- `app/config.py`: 環境変数の管理

### エラーハンドリング

- `404 Not Found`: TimeSlot が見つからない
- `409 Conflict`: 予約が重複している
- `500 Internal Server Error`: 予約作成/キャンセルに失敗

## ライセンス

MIT

