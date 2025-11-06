#!/bin/bash

# Database backup script for Morocco Education Opportunities Platform

set -e

BACKUP_DIR="./backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_NAME="education_app"
CONTAINER_NAME="morocco-education-app_postgres_1"

# Create backup directory if it doesn't exist
mkdir -p $BACKUP_DIR

echo "🗄️ Creating database backup..."

# Check if container is running
if ! docker ps | grep -q $CONTAINER_NAME; then
    echo "❌ Database container is not running. Starting services..."
    docker-compose up -d postgres
    sleep 10
fi

# Create backup
docker exec $CONTAINER_NAME pg_dump -U postgres $DB_NAME > $BACKUP_DIR/backup_${TIMESTAMP}.sql

if [ $? -eq 0 ]; then
    echo "✅ Database backup created: $BACKUP_DIR/backup_${TIMESTAMP}.sql"
    
    # Compress backup
    gzip $BACKUP_DIR/backup_${TIMESTAMP}.sql
    echo "✅ Backup compressed: $BACKUP_DIR/backup_${TIMESTAMP}.sql.gz"
    
    # Keep only last 10 backups
    ls -t $BACKUP_DIR/backup_*.sql.gz | tail -n +11 | xargs -r rm
    echo "🧹 Old backups cleaned up"
else
    echo "❌ Database backup failed"
    exit 1
fi

echo "📊 Current backups:"
ls -la $BACKUP_DIR/backup_*.sql.gz 2>/dev/null || echo "No backups found"