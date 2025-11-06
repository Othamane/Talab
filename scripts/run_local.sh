#!/bin/bash

# Talab Local Development Runner
# Runs the application locally without Docker for development

set -e

echo "🎓 Talab Local Development Server"
echo "================================="

# Configuration
API_PORT=8000
STREAMLIT_PORT=8501
PYTHON_CMD="python"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[Talab]${NC} $1"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to check if command exists
check_command() {
    if ! command -v $1 &> /dev/null; then
        print_error "$1 is not installed. Please install $1 first."
        exit 1
    fi
}

# Function to check if port is available
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        print_warning "Port $1 is already in use. Please stop the service using this port."
        return 1
    fi
    return 0
}

# Function to setup virtual environment
setup_venv() {
    VENV_DIR="venv"
    
    if [ ! -d "$VENV_DIR" ]; then
        print_status "Creating virtual environment..."
        $PYTHON_CMD -m venv $VENV_DIR
        print_success "Virtual environment created"
    else
        print_status "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    print_status "Activating virtual environment..."
    source $VENV_DIR/bin/activate
    
    # Update pip to latest version
    print_status "Updating pip..."
    python -m pip install --upgrade pip > /dev/null 2>&1
    
    print_success "Virtual environment activated"
}

# Function to install requirements
install_requirements() {
    if [ -f "requirements.txt" ]; then
        print_status "Installing Python dependencies in virtual environment..."
        python -m pip install -r requirements.txt
        print_success "Dependencies installed"
    else
        print_warning "requirements.txt not found. Make sure you're in the project root."
    fi
}

# Function to setup environment
setup_environment() {
    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            print_status "Creating .env file from .env.example..."
            cp .env.example .env
            print_warning "Please edit .env file with your local settings before continuing."
            print_status "Press any key to continue after editing .env..."
            read -n 1 -s
        else
            print_status "Creating basic .env file..."
            cat > .env << EOF
# Talab Local Development Environment
APP_NAME=Talab
DEBUG=true

# Database (PostgreSQL - update if needed)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=talab_db
DB_USER=postgres
DB_PASSWORD=postgres

# API
API_HOST=localhost
API_PORT=$API_PORT
API_URL=http://localhost:$API_PORT

# Streamlit
STREAMLIT_PORT=$STREAMLIT_PORT
EOF
            print_success "Basic .env file created"
        fi
    fi
    
    # Export environment variables
    export $(grep -v '^#' .env | xargs)
}

# Function to check database connection
check_database() {
    print_status "Checking database connection..."
    
    # Try to connect to PostgreSQL
    if command -v psql &> /dev/null; then
        if PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d postgres -c "\q" 2>/dev/null; then
            print_success "Database connection successful"
            
            # Check if database exists
            if PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -lqt | cut -d \| -f 1 | grep -qw $DB_NAME; then
                print_success "Database $DB_NAME exists"
            else
                print_warning "Database $DB_NAME does not exist"
                print_status "Creating database $DB_NAME..."
                PGPASSWORD=$DB_PASSWORD createdb -h $DB_HOST -p $DB_PORT -U $DB_USER $DB_NAME
                print_success "Database created"
                
                # Initialize database if init.sql exists
                if [ -f "database/init.sql" ]; then
                    print_status "Initializing database schema..."
                    PGPASSWORD=$DB_PASSWORD psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f database/init.sql
                    print_success "Database initialized"
                fi
            fi
        else
            print_error "Cannot connect to PostgreSQL. Make sure PostgreSQL is running."
            print_status "To start PostgreSQL locally:"
            print_status "  - macOS: brew services start postgresql"
            print_status "  - Ubuntu: sudo systemctl start postgresql"
            print_status "  - Or use Docker: docker run -d --name postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres"
            exit 1
        fi
    else
        print_warning "psql command not found. Install PostgreSQL client or use Docker for database."
    fi
}

# Function to load data
load_data() {
    if [ -f "api/load_data.py" ]; then
        print_status "Loading initial data..."
        cd api
        python load_data.py
        cd ..
        print_success "Data loaded successfully"
    else
        print_warning "api/load_data.py not found. Skipping data loading."
    fi
}

# Function to start API server
start_api() {
    print_status "Starting FastAPI server on port $API_PORT..."
    
    if [ -f "api/main.py" ]; then
        cd api
        # Start API in background (using activated python from venv)
        python -m uvicorn main:app --host 0.0.0.0 --port $API_PORT --reload &
        API_PID=$!
        cd ..
        
        # Wait for API to start
        sleep 3
        
        # Check if API is running
        if curl -s http://localhost:$API_PORT/health > /dev/null 2>&1; then
            print_success "FastAPI server started (PID: $API_PID)"
        else
            print_error "Failed to start FastAPI server"
            return 1
        fi
    else
        print_error "api/main.py not found"
        return 1
    fi
}

# Function to start Streamlit
start_streamlit() {
    print_status "Starting Streamlit server on port $STREAMLIT_PORT..."
    
    if [ -f "streamlit_app/main.py" ]; then
        cd streamlit_app
        # Start Streamlit in background (using activated python from venv)
        python -m streamlit run main.py --server.port $STREAMLIT_PORT --server.address 0.0.0.0 &
        STREAMLIT_PID=$!
        cd ..
        
        # Wait for Streamlit to start
        sleep 5
        
        print_success "Streamlit server started (PID: $STREAMLIT_PID)"
    else
        print_error "streamlit_app/main.py not found"
        return 1
    fi
}

# Function to open browser
open_browser() {
    sleep 2
    print_status "Opening Talab in your browser..."
    
    # Detect OS and open browser
    case "$(uname -s)" in
        Darwin*) open http://localhost:$STREAMLIT_PORT ;;
        Linux*) xdg-open http://localhost:$STREAMLIT_PORT ;;
        CYGWIN*|MINGW*) start http://localhost:$STREAMLIT_PORT ;;
        *) print_warning "Please open http://localhost:$STREAMLIT_PORT in your browser" ;;
    esac
}

# Function to cleanup on exit
cleanup() {
    print_status "Stopping Talab servers..."
    
    if [ ! -z "$API_PID" ]; then
        kill $API_PID 2>/dev/null || true
        print_success "API server stopped"
    fi
    
    if [ ! -z "$STREAMLIT_PID" ]; then
        kill $STREAMLIT_PID 2>/dev/null || true
        print_success "Streamlit server stopped"
    fi
    
    print_success "Talab stopped successfully"
    exit 0
}

# Main function
main() {
    print_status "Starting Talab in development mode..."
    print_status "Press Ctrl+C to stop all servers"
    echo ""
    
    # Check prerequisites
    check_command "python"
    check_command "pip"
    
    # Check if we're in the right directory
    if [ ! -d "api" ] || [ ! -d "streamlit_app" ]; then
        print_error "Please run this script from the Talab project root directory"
        exit 1
    fi
    
    # Check ports
    if ! check_port $API_PORT; then
        exit 1
    fi
    
    if ! check_port $STREAMLIT_PORT; then
        exit 1
    fi
    
    # Setup environment
    setup_environment
    
    # Setup virtual environment and install dependencies
    if [ "$1" != "--skip-install" ]; then
        setup_venv
        install_requirements
    else
        # Still need to activate venv even if skipping install
        if [ -d "venv" ]; then
            print_status "Activating existing virtual environment..."
            source venv/bin/activate
            print_success "Virtual environment activated"
        else
            print_warning "No virtual environment found. Run without --skip-install first."
            exit 1
        fi
    fi
    
    # Check database
    if [ "$1" != "--skip-db" ]; then
        check_database
        
        # Load data if requested
        if [ "$1" = "--load-data" ] || [ "$2" = "--load-data" ]; then
            load_data
        fi
    fi
    
    # Start servers
    if start_api; then
        if start_streamlit; then
            print_success "🎉 Talab is running!"
            echo ""
            print_status "📱 Frontend: http://localhost:$STREAMLIT_PORT"
            print_status "🔧 API: http://localhost:$API_PORT"
            print_status "📚 API Docs: http://localhost:$API_PORT/docs"
            echo ""
            
            # Open browser if not disabled
            if [ "$1" != "--no-browser" ]; then
                open_browser
            fi
            
            # Wait for user to stop
            trap cleanup SIGINT SIGTERM
            wait
        else
            cleanup
            exit 1
        fi
    else
        cleanup
        exit 1
    fi
}

# Handle command line arguments
case "$1" in
    -h|--help)
        echo "Talab Local Development Server"
        echo ""
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "This script automatically creates and manages a Python virtual environment."
        echo ""
        echo "Options:"
        echo "  --skip-install    Skip installing Python dependencies (still activates venv)"
        echo "  --skip-db         Skip database setup and checks"
        echo "  --load-data       Load initial data into database"
        echo "  --no-browser      Don't open browser automatically"
        echo "  -h, --help        Show this help message"
        echo ""
        echo "Examples:"
        echo "  $0                      # Full setup: create venv, install deps, run"
        echo "  $0 --skip-install       # Use existing venv, skip dependency installation"
        echo "  $0 --load-data          # Load data during startup"
        echo "  $0 --skip-db --no-browser  # Quick start without DB check"
        echo ""
        echo "Virtual Environment:"
        echo "  - Automatically creates 'venv/' directory if it doesn't exist"
        echo "  - Activates virtual environment before running servers"
        echo "  - All Python packages are installed in isolated environment"
        exit 0
        ;;
    *)
        main "$@"
        ;;
esac