.PHONY: help install dev backend frontend test lint clean docker-up docker-down

help:
	@echo "乡医智守 - 可用命令"
	@echo "  make install      安装前后端依赖"
	@echo "  make dev          启动本地开发服务器"
	@echo "  make backend      仅启动后端"
	@echo "  make frontend     仅启动前端"
	@echo "  make docker-up    启动 Docker 容器"
	@echo "  make docker-down  停止 Docker 容器"
	@echo "  make test         运行测试"
	@echo "  make lint         代码检查"
	@echo "  make clean        清理缓存"

install:
	cd backend && pip install -e .
	cd frontend && pnpm install

dev:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
	cd frontend && pnpm dev

backend:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

frontend:
	cd frontend && pnpm dev

docker-up:
	docker compose -f docker/docker-compose.yml up -d

docker-down:
	docker compose -f docker/docker-compose.yml down

test:
	cd backend && pytest
	cd frontend && pnpm test

lint:
	cd backend && ruff check .
	cd frontend && pnpm lint

clean:
	cd backend && find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	cd frontend && pnpm clean
