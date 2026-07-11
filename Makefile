# 分析環境のセットアップと日常タスク。`make help` で一覧表示。

.DEFAULT_GOAL := help

# uv のデフォルトインストール先。インストール直後のシェルでも見つかるようにする
export PATH := $(HOME)/.local/bin:$(PATH)

.PHONY: help setup test lint check fetch build notebook streamlit

help: ## ターゲット一覧を表示
	@grep -E '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

setup: ## 分析環境を一発構築 (uv が無ければインストール -> 依存同期 -> hook 有効化 -> 動作確認)
	@command -v uv >/dev/null 2>&1 || { \
		echo "uv が見つからないためインストールします..."; \
		curl -LsSf https://astral.sh/uv/install.sh | sh; \
	}
	uv sync
	git config core.hooksPath .githooks
	uv run pytest
	@echo "セットアップ完了。'make help' でタスク一覧を確認できます。"

test: ## テストを実行
	uv run pytest

lint: ## Lint (ruff) を実行
	uv run ruff check

check: lint test ## Lint + テスト (pre-push 相当)

fetch: ## 全データセットの raw を再取得 (e-Stat / 国連 WPP / 世界銀行 WDI / 国交省)
	uv run python scripts/fetch_jp_gov_stats.py
	uv run python scripts/fetch_world_stats.py
	uv run python scripts/fetch_property_price_index.py

build: ## raw から processed (Parquet) を再生成
	uv run python scripts/build_jp_gov_stats.py
	uv run python scripts/build_world_stats.py
	uv run python scripts/build_property_price_index.py
	uv run python scripts/build_sample_dataset.py

notebook: ## JupyterLab を起動 (http://localhost:8888)
	uv run jupyter lab

streamlit: ## Streamlit アプリを起動 (http://localhost:8501)
	uv run streamlit run apps/streamlit/app.py
