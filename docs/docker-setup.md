# Docker セットアップガイド

Docker を使用して予約管理システム全体を起動する方法を説明します。

## 🐳 含まれるサービス

- **PostgreSQL**: データベース（ポート 5432）
- **Strapi**: Headless CMS 管理画面（ポート 1337）
- **FastAPI**: 予約確定 API（ポート 8000）

---

## 📋 前提条件

以下がインストールされていることを確認してください：

- Docker Desktop 4.0 以上
- Docker Compose V2

### インストール確認

```bash
docker --version
docker compose version
```

---

## 🚀 クイックスタート

### 1. プロジェクトのクローン/ダウンロード

```bash
cd /path/to/Strapi-booking-demo
```

### 2. 環境変数の設定

```bash
cp .env.docker .env
```

`.env` ファイルを編集して、セキュアな値に変更します（本番環境では必須）：

```env
POSTGRES_PASSWORD=your_secure_password
JWT_SECRET=your_random_jwt_secret
ADMIN_JWT_SECRET=your_random_admin_jwt_secret
API_TOKEN_SALT=your_random_salt
APP_KEYS=your_random_app_keys
```

### 3. Strapi プロジェクトの初期化

初回のみ、Strapi プロジェクトを作成します：

```bash
# Strapi プロジェクトを作成（PostgreSQL用）
npx create-strapi-app@latest strapi-backend \
  --no-run \
  --quickstart=false \
  --dbclient=postgres \
  --dbhost=localhost \
  --dbport=5432 \
  --dbname=strapi \
  --dbusername=strapi \
  --dbpassword=strapi
```

または、すでに Strapi プロジェクトがある場合はスキップしてください。

### 4. Docker Compose でサービスを起動

```bash
# すべてのサービスを起動
docker compose up -d

# ログを確認
docker compose logs -f
```

起動完了まで 1-2 分かかります。

### 5. サービスの確認

各サービスが起動したことを確認：

```bash
# サービスの状態を確認
docker compose ps

# ヘルスチェック
curl http://localhost:8000/health        # FastAPI
curl http://localhost:1337/_health       # Strapi
```

ブラウザでアクセス：
- **Strapi 管理画面**: http://localhost:1337/admin
- **FastAPI ドキュメント**: http://localhost:8000/docs

---

## 🔧 初期設定

### 6. Strapi の管理者アカウントを作成

http://localhost:1337/admin にアクセスし、管理者アカウントを作成します。

### 7. コンテンツタイプの作成

Strapi 管理画面の **Content-Type Builder** で以下を作成：

#### Store（店舗）
- name (Text) ✓
- address (Text) ✓
- open_time (Time) ✓
- close_time (Time) ✓

#### Staff（スタッフ）
- name (Text) ✓
- store (Relation: Many to One - Store) ✓
- working_days (JSON)

#### Menu（メニュー）
- name (Text) ✓
- duration_min (Number) ✓
- price (Number) ✓

#### TimeSlot（予約枠）
- date (Date) ✓
- start_time (Time) ✓
- end_time (Time) ✓
- staff (Relation: Many to One - Staff) ✓
- is_available (Boolean - default: true) ✓

#### Reservation（予約）
- customer_name (Text) ✓
- customer_email (Email) ✓
- date (Date) ✓
- start_time (Time) ✓
- end_time (Time) ✓
- staff (Relation: Many to One - Staff) ✓
- menu (Relation: Many to One - Menu) ✓
- status (Enumeration: pending, confirmed, canceled) ✓

### 8. API トークンの作成

1. **Settings** → **API Tokens** → **Create new API Token**
2. Name: `FastAPI Integration`
3. Token duration: `Unlimited`
4. Token type: `Full access`
5. **トークンをコピー**

### 9. API トークンを環境変数に設定

`.env` ファイルを編集：

```env
STRAPI_API_TOKEN=先ほどコピーしたトークン
```

### 10. FastAPI コンテナを再起動

```bash
docker compose restart fastapi
```

### 11. API 権限の設定

**Settings** → **Users & Permissions plugin** → **Roles** → **Public**

以下にチェック：
- **reservation**: find, findOne, create, update
- **time-slot**: find, findOne, update
- **staff**: find, findOne
- **menu**: find, findOne
- **store**: find, findOne

### 12. TimeSlot 自動生成の設定

`strapi-backend/src/index.js` を編集（詳細は `docs/strapi-setup.md` を参照）

その後、Strapi を再起動：

```bash
docker compose restart strapi
```

### 13. 初期データの作成

**Content Manager** で以下を作成：

- Store を1件
- Staff を1件
- Menu を1件

TimeSlot は自動生成されます。

---

## 📝 Docker コマンド一覧

### サービスの起動・停止

```bash
# 起動
docker compose up -d

# 停止
docker compose down

# 停止してデータも削除
docker compose down -v

# 再起動
docker compose restart

# 特定のサービスのみ再起動
docker compose restart fastapi
docker compose restart strapi
```

### ログの確認

```bash
# 全サービスのログ
docker compose logs -f

# 特定のサービスのログ
docker compose logs -f fastapi
docker compose logs -f strapi
docker compose logs -f postgres
```

### サービスの状態確認

```bash
# コンテナの状態
docker compose ps

# リソース使用状況
docker stats
```

### コンテナ内でコマンドを実行

```bash
# FastAPI コンテナ内でコマンド実行
docker compose exec fastapi python -c "print('Hello')"

# Strapi コンテナ内でコマンド実行
docker compose exec strapi npm run strapi version

# PostgreSQL に接続
docker compose exec postgres psql -U strapi -d strapi
```

### データのバックアップ

```bash
# PostgreSQL のバックアップ
docker compose exec postgres pg_dump -U strapi strapi > backup.sql

# リストア
docker compose exec -T postgres psql -U strapi strapi < backup.sql
```

---

## 🔍 トラブルシューティング

### Strapi が起動しない

```bash
# ログを確認
docker compose logs strapi

# コンテナを再ビルド
docker compose up -d --build strapi

# node_modules をクリア
docker compose down -v
docker volume rm strapi-booking-demo_strapi-node-modules
docker compose up -d
```

### FastAPI が起動しない

```bash
# ログを確認
docker compose logs fastapi

# イメージを再ビルド
docker compose build --no-cache fastapi
docker compose up -d fastapi
```

### PostgreSQL の接続エラー

```bash
# PostgreSQL が起動しているか確認
docker compose ps postgres

# PostgreSQL のログを確認
docker compose logs postgres

# ヘルスチェック
docker compose exec postgres pg_isready -U strapi
```

### ポートが既に使用されている

エラー: `Bind for 0.0.0.0:1337 failed: port is already allocated`

```bash
# 使用中のポートを確認
lsof -i :1337
lsof -i :8000
lsof -i :5432

# docker-compose.yml のポート番号を変更
# 例: "1337:1337" → "13370:1337"
```

### データをリセットしたい

```bash
# 全データを削除して再起動
docker compose down -v
docker compose up -d
```

---

## 🏗️ 開発モード

開発時にコードの変更を自動反映させる：

### FastAPI の開発モード

`docker-compose.yml` の fastapi セクションは既にボリュームマウントされているため、コード変更が自動反映されます。

### Strapi の開発モード

同様に `strapi-backend` ディレクトリがマウントされているため、変更は自動反映されます。

---

## 📦 本番環境へのデプロイ

### 環境変数の設定

本番環境用の `.env` ファイルを作成：

```env
NODE_ENV=production
POSTGRES_PASSWORD=secure_random_password
JWT_SECRET=secure_random_jwt_secret
ADMIN_JWT_SECRET=secure_random_admin_jwt_secret
API_TOKEN_SALT=secure_random_salt
APP_KEYS=secure_random_app_keys
STRAPI_API_TOKEN=production_api_token
```

### docker-compose.prod.yml

本番用の設定ファイルを作成：

```yaml
version: '3.8'

services:
  postgres:
    restart: always
    
  strapi:
    restart: always
    environment:
      NODE_ENV: production
    command: sh -c "npm run build && npm run start"
    
  fastapi:
    restart: always
```

起動：

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

---

## 🎯 次のステップ

✅ Docker で起動できたら：

1. Strapi の管理画面でマスタデータを登録
2. FastAPI のドキュメントで API をテスト
3. フロントエンド（Next.js など）を開発
4. 本番環境にデプロイ

詳細は他のドキュメントを参照：
- [クイックスタート](./quick-start.md)
- [Strapi セットアップ](./strapi-setup.md)
- [設計ドキュメント](./archtechture.md)

