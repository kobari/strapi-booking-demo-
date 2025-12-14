# Makefile for Strapi Booking Demo

.PHONY: help setup up down restart logs clean build test

# デフォルトターゲット
.DEFAULT_GOAL := help

help: ## このヘルプメッセージを表示
	@echo "利用可能なコマンド:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## 初期セットアップ（環境変数とStrapi作成）
	@echo "環境変数ファイルを作成中..."
	@if [ ! -f .env ]; then cp .env.docker .env; echo ".env ファイルを作成しました。必要に応じて編集してください。"; fi
	@echo "Strapiプロジェクトの作成について、docs/docker-setup.md を参照してください"

up: ## すべてのサービスを起動
	docker compose up -d
	@echo ""
	@echo "サービスが起動しました！"
	@echo "- Strapi: http://localhost:1337/admin"
	@echo "- FastAPI: http://localhost:8000/docs"
	@echo ""
	@echo "ログを見るには: make logs"

down: ## すべてのサービスを停止
	docker compose down

restart: ## すべてのサービスを再起動
	docker compose restart
	@echo "サービスを再起動しました"

restart-api: ## FastAPIのみ再起動
	docker compose restart fastapi
	@echo "FastAPIを再起動しました"

restart-strapi: ## Strapiのみ再起動
	docker compose restart strapi
	@echo "Strapiを再起動しました"

logs: ## すべてのログを表示
	docker compose logs -f

logs-api: ## FastAPIのログを表示
	docker compose logs -f fastapi

logs-strapi: ## Strapiのログを表示
	docker compose logs -f strapi

logs-db: ## PostgreSQLのログを表示
	docker compose logs -f postgres

ps: ## サービスの状態を確認
	docker compose ps

build: ## イメージを再ビルド
	docker compose build --no-cache

clean: ## すべてのコンテナとボリュームを削除（データも削除）
	@echo "警告: すべてのデータが削除されます。続行しますか？ [y/N]"
	@read ans; [ "$$ans" = "y" ] && docker compose down -v || echo "キャンセルしました"

shell-api: ## FastAPIコンテナにシェルで接続
	docker compose exec fastapi sh

shell-strapi: ## Strapiコンテナにシェルで接続
	docker compose exec strapi sh

shell-db: ## PostgreSQLに接続
	docker compose exec postgres psql -U strapi -d strapi

backup-db: ## データベースをバックアップ
	@mkdir -p backups
	docker compose exec postgres pg_dump -U strapi strapi > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "バックアップが完了しました: backups/backup_$$(date +%Y%m%d_%H%M%S).sql"

restore-db: ## データベースをリストア（BACKUP_FILE=path/to/backup.sql を指定）
	@if [ -z "$(BACKUP_FILE)" ]; then echo "使用方法: make restore-db BACKUP_FILE=backups/backup.sql"; exit 1; fi
	docker compose exec -T postgres psql -U strapi strapi < $(BACKUP_FILE)
	@echo "リストアが完了しました"

dev: ## 開発モードで起動（ログを表示）
	docker compose up

test-api: ## FastAPI のヘルスチェック
	@curl -s http://localhost:8000/health || echo "FastAPIが起動していません"

test-strapi: ## Strapi のヘルスチェック
	@curl -s http://localhost:1337/_health || echo "Strapiが起動していません"

install-local: ## ローカル開発用にPython依存関係をインストール
	pip install -r requirements.txt

run-local-api: ## FastAPIをローカルで実行（Strapiはコンテナで動作）
	@if [ ! -f .env ]; then echo ".envファイルが見つかりません"; exit 1; fi
	STRAPI_URL=http://localhost:1337 uvicorn app.main:app --reload

