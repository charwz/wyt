#!/bin/bash

# HR System Setup and Test Script
# This script sets up the development environment and runs tests

set -e

echo "🚀 HR System Setup and Test Script"
echo "==================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}➜ $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "docker-compose.yml" ]; then
    print_error "Please run this script from the project root directory"
    exit 1
fi

# Step 1: Check Docker and Docker Compose
print_info "Step 1: Checking Docker and Docker Compose..."

if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_success "Docker and Docker Compose are installed"

# Step 2: Start infrastructure services
print_info "Step 2: Starting infrastructure services (PostgreSQL, Redis)..."

docker-compose up -d db redis

# Wait for services to be ready
print_info "Waiting for services to be ready..."
sleep 5

# Check if PostgreSQL is ready
until docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; do
    print_info "Waiting for PostgreSQL..."
    sleep 2
done

print_success "Infrastructure services are ready"

# Step 3: Setup Python environment
print_info "Step 3: Setting up Python environment..."

cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
print_info "Installing dependencies..."
pip install -q -r requirements.txt
pip install -q -r requirements-dev.txt

print_success "Python environment is ready"

# Step 4: Setup test database
print_info "Step 4: Setting up test database..."

# Create test database
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/hr_system_test"

# Run migrations
print_info "Running database migrations..."
alembic upgrade head || echo "Migration may have already been applied"

print_success "Test database is ready"

# Step 5: Run tests
print_info "Step 5: Running tests..."

echo ""
echo "=========================================="
echo "Running Unit Tests"
echo "=========================================="

# Run tax calculation tests
pytest tests/test_salary_calculation.py -v --tb=short

# Run integration tests
pytest tests/test_integration.py -v --tb=short

echo ""
echo "=========================================="
echo "Test Summary"
echo "=========================================="

# Step 6: Start the application (optional)
echo ""
print_info "Step 6: Starting the application..."
echo ""
echo "You can now start the application with:"
echo ""
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  uvicorn app.main:app --reload"
echo ""
echo "Or using Docker Compose:"
echo ""
echo "  docker-compose up -d"
echo ""
echo "API Documentation will be available at:"
echo "  - Swagger UI: http://localhost:8000/docs"
echo "  - ReDoc: http://localhost:8000/redoc"
echo ""

print_success "Setup complete!"
