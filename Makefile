.PHONY: up down build migrate test lint backend-test frontend-lint

up:
	docker compose up -d

down:
	docker compose down

build:
	docker compose build

migrate:
	cd backend && alembic upgrade head

test: backend-test

backend-test:
	cd backend && pip install -e ".[dev]" && pytest -v

backend-lint:
	cd backend && ruff check src tests && ruff format --check src tests

frontend-lint:
	cd frontend && npm run lint

lint: backend-lint frontend-lint
