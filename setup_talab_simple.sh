#!/bin/bash

# Talab - Simple Project Structure Setup
# Creates exactly what's needed, nothing more

set -e

echo "🎓 Setting up Talab (طلب) - Simple Structure"
echo "============================================="

# Check if we're in the right directory or create new one
if [ "$1" != "" ]; then
    PROJECT_DIR="$1"
else
    PROJECT_DIR="talab"
fi



# Create the exact structure you specified
echo "🏗️ Creating folder structure..."

# Main directories
mkdir -p streamlit_app
mkdir -p api
mkdir -p data
mkdir -p docker
mkdir -p database
mkdir -p tests
mkdir -p scripts

echo "📝 Creating essential files..."

# Streamlit app
touch streamlit_app/main.py

# API
touch api/main.py
touch api/load_data.py

# Data
touch data/scholarships.csv
touch data/study_opportunities.csv

# Docker
touch docker/docker-compose.yml
touch docker/Dockerfile.api
touch docker/Dockerfile.streamlit

# Database
touch database/init.sql

# Tests
touch tests/test_app.py

# Scripts
touch scripts/deploy.sh
touch scripts/backup_db.sh

# Root files
touch Makefile
touch requirements.txt
touch .env.example
touch README.md

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x scripts/*.sh

# Create simple .env.example
cat > .env.example << 'EOF'
# Talab Environment Configuration
APP_NAME=Talab
DEBUG=true

# Database
DB_HOST=postgres
DB_PORT=5432
DB_NAME=talab_db
DB_USER=postgres
DB_PASSWORD=your-secure-password

# API
API_HOST=0.0.0.0
API_PORT=8000
API_URL=http://api:8000

# Streamlit
STREAMLIT_PORT=8501
EOF

# Create simple .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.so
.venv/
venv/
.env

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Database
*.db
backups/
EOF

echo ""
echo "✅ Talab project structure created!"
echo ""
echo "📁 Structure created:"
echo "talab/"
echo "├── streamlit_app/"
echo "│   └── main.py"
echo "├── api/"
echo "│   ├── main.py"
echo "│   └── load_data.py"
echo "├── data/"
echo "│   ├── scholarships.csv"
echo "│   └── study_opportunities.csv"
echo "├── docker/"
echo "│   ├── docker-compose.yml"
echo "│   ├── Dockerfile.api"
echo "│   └── Dockerfile.streamlit"
echo "├── database/"
echo "│   └── init.sql"
echo "├── tests/"
echo "│   └── test_app.py"
echo "├── scripts/"
echo "│   ├── deploy.sh"
echo "│   └── backup_db.sh"
echo "├── Makefile"
echo "├── requirements.txt"
echo "├── .env.example"
echo "└── README.md"
echo ""
echo "🔧 Next Steps:"
echo "1. Copy your existing code into the appropriate files"
echo "2. Update .env.example and copy to .env"
echo "3. Add your dependencies to requirements.txt"
echo "4. Deploy with your existing scripts"
echo ""
echo "🎓 Ready for Talab development!"