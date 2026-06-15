.PHONY: help install dev prod test lint format clean docker-build docker-up docker-down

help:
	@echo "RAGX - Enterprise RAG System"
	@echo ""
	@echo "Available commands:"
	@echo "  make install          - Install dependencies"
	@echo "  make dev              - Run development server"
	@echo "  make prod             - Run production server"
	@echo "  make frontend         - Run Streamlit frontend"
	@echo "  make test             - Run test suite"
	@echo "  make test-cov         - Run tests with coverage"
	@echo "  make lint             - Run code linting"
	@echo "  make format           - Format code with black"
	@echo "  make clean            - Clean up cache files"
	@echo "  make setup            - Setup project structure"
	@echo "  make docker-build     - Build Docker image"
	@echo "  make docker-up        - Start Docker containers"
	@echo "  make docker-down      - Stop Docker containers"

install:
	pip install -r requirements.txt

dev:
	python main.py dev

prod:
	python main.py prod

frontend:
	streamlit run frontend/app.py

test:
	pytest -v

test-cov:
	pytest --cov=rag --cov=services --cov=api --cov-report=html --cov-report=term

lint:
	flake8 . --max-line-length=100

format:
	black .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} +
	rm -rf .coverage htmlcov .pytest_cache

setup:
	python setup.py

docker-build:
	docker build -t ragx:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

docker-rebuild:
	docker-compose down
	docker build -t ragx:latest .
	docker-compose up -d

.DEFAULT_GOAL := help
