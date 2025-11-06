#!/bin/bash

# Morocco Education Opportunities Platform - Deployment Script

set -e

echo "🎓 Morocco Education Opportunities Platform - Deployment"
echo "======================================================"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data
mkdir -p logs

# Pull latest images
echo "📥 Pulling Docker images..."
docker-compose pull postgres

# Build and start services
echo "🏗️ Building and starting services..."
docker-compose up --build -d

# Wait for services to be healthy
echo "⏳ Waiting for services to start..."
sleep 30

# Check if services are running
echo "🔍 Checking service status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
else
    echo "❌ Some services failed to start. Check logs:"
    docker-compose logs
    exit 1
fi

# Load initial data
echo "📊 Loading initial data..."
sleep 10
docker-compose exec -T api python api/load_data.py

# Show service URLs
echo ""
echo "🎉 Deployment completed successfully!"
echo ""
echo "📱 Access your application:"
echo "   Frontend (Streamlit): http://localhost:8501"
echo "   Backend API:         http://localhost:8000"
echo "   API Documentation:   http://localhost:8000/docs"
echo ""
echo "🔧 Management commands:"
echo "   View logs:           docker-compose logs"
echo "   Stop services:       docker-compose down"
echo "   Restart services:    docker-compose restart"
echo "   Update application:  git pull && docker-compose up --build -d"
echo ""
echo "📚 Check README.md for detailed usage instructions."