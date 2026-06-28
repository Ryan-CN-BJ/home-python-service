SERVICE ?= user-service
MODULE = $(subst -,_,$(SERVICE))
ALEMBIC_DIR = services/$(SERVICE)

.PHONY: help install dev migrate makemigrations migrate-down migrate-current migrate-history lint format clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## 安装所有依赖（含开发工具）
	uv sync --all-packages --group dev

dev: ## 启动开发服务器（自动重载）
	uv run --package $(SERVICE) uvicorn $(MODULE).main:app --reload --host 0.0.0.0 --port 8000

shell: ## 进入 Python REPL（已加载项目依赖）
	uv run --package $(SERVICE) python

makemigrations: ## 自动生成迁移文件, usage: make makemigrations m="create user table"
	cd $(ALEMBIC_DIR) && uv run alembic revision --autogenerate -m "$(m)"

migrate: ## 执行所有待应用的迁移
	cd $(ALEMBIC_DIR) && uv run alembic upgrade head

migrate-down: ## 回滚一步迁移
	cd $(ALEMBIC_DIR) && uv run alembic downgrade -1

migrate-current: ## 查看当前迁移版本
	cd $(ALEMBIC_DIR) && uv run alembic current

migrate-history: ## 查看迁移历史
	cd $(ALEMBIC_DIR) && uv run alembic history

lint: ## 代码检查（ruff）
	uv run ruff check .

format: ## 代码格式化（ruff）
	uv run ruff format .

clean: ## 清理缓存文件
	rm -rf .venv/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
