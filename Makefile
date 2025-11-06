.PHONY: help build up down restart logs test clean backup

# Default target
help:
	@echo "Morocco Education Opportunities Platform - Development Commands"
	@echo "================================================================"
	@echo ""
	@echo "Available commands:"
	@echo "  make build     - Build Docker images"
	@echo "  make up        - Start all services"
	@echo "  make down      - Stop all services"
	@echo "  make restart   - Restart all services"
	@echo "  make logs      - View application logs"
	@echo "  make test      - Run application tests"
	@echo "  make clean     - Clean up Docker resources"
	@echo "  make backup    - Create database backup"
	@echo "  make deploy    - Full deployment (build + up + test)"
	@echo ""
	@echo "URLs:"
	@echo "  Frontend:   http://localhost:8501"
	@echo "  API:        http://localhost:8000"
	@echo "  API Docs:   http://localhost:8000/docs"

# Build Docker images
build:
	@echo "🏗️ Building Docker images..."
	docker-compose build

# Start services
up:
	@echo "🚀 Starting services..."
	docker-compose up -d
	@echo "⏳ Waiting for services to start..."
	@sleep 30
	@echo "✅ Services started!"
	@echo "   Frontend: http://localhost:8501"
	@echo "   API: http://localhost:8000"

# Stop services
down:
	@echo "🛑 Stopping services..."
	docker-compose down

# Restart services
restart: down up

# View logs
logs:
	@echo "📋 Viewing application logs..."
	docker-compose logs -f

# Run tests
test:
	@echo "🧪 Running application tests..."
	python test_app.py

# Clean up Docker resources
clean:
	@echo "🧹 Cleaning up Docker resources..."
	docker-compose down -v
	docker system prune -f

# Create database backup
backup:
	@echo "💾 Creating database backup..."
	./backup_db.sh

# Full deployment
deploy: build up
	@echo "⏳ Waiting for services to initialize..."
	@sleep 45
	@echo "🧪 Running tests..."
	@python test_app.py
	@echo "🎉 Deployment completed!"

# Development setup
dev-setup:
	@echo "🔧 Setting up development environment..."
	pip install -r requirements.txt
	@echo "✅ Development environment ready!"

# Load data manually
load-data:
	@echo "📊 Loading data..."
	docker-compose exec api python api/load_data.py

# Database shell
db-shell:
	@echo "🗄️ Connecting to database..."
	docker-compose exec postgres psql -U postgres -d education_app

# API shell
api-shell:
	@echo "🔧 Connecting to API container..."
	docker-compose exec api bash

# Show status
status:
	@echo "📊 Service Status:"
	@docker-compose ps