#!/bin/bash

# HR System Quick Start Script
# This script quickly sets up and runs the HR system for demonstration

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

print_header() {
    echo -e "${BLUE}
╔═══════════════════════════════════════════════════════════╗
║              HR System - Quick Start                      ║
║                                                           ║
║  FastAPI Backend + PostgreSQL + Redis                     ║
╚═══════════════════════════════════════════════════════════╝${NC}"
}

# Print header
print_header
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_success "Docker and Docker Compose are installed"
echo ""

# Navigate to project directory
cd "$(dirname "$0")/.."

# Step 1: Create environment file
print_info "Step 1: Setting up environment configuration..."

if [ ! -f ".env" ]; then
    cp .env.example .env

    # Generate a random secret key
    SECRET_KEY=$(openssl rand -hex 32)

    # Update .env file
    sed -i.bak "s/SECRET_KEY=.*/SECRET_KEY=$SECRET_KEY/" .env
    sed -i.bak "s/DEBUG=.*/DEBUG=false/" .env
    rm -f .env.bak

    print_success "Environment file created with secure secret key"
else
    print_success "Environment file already exists"
fi
echo ""

# Step 2: Build and start services
print_info "Step 2: Building and starting services..."

docker-compose down -v 2>/dev/null || true  # Clean up previous runs
docker-compose build --no-cache
docker-compose up -d db redis

print_success "Infrastructure services started (PostgreSQL, Redis)"
echo ""

# Step 3: Wait for services to be ready
print_info "Step 3: Waiting for services to be ready..."

# Wait for PostgreSQL
echo -n "Waiting for PostgreSQL..."
for i in {1..30}; do
    if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
        echo " Ready!"
        break
    fi
    sleep 1
    echo -n "."
done

# Check if PostgreSQL is ready
if ! docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
    print_error "PostgreSQL failed to start"
    docker-compose logs db
    exit 1
fi

print_success "PostgreSQL is ready"
echo ""

# Step 4: Run database migrations
print_info "Step 4: Running database migrations..."

# Wait a bit more for database to be fully ready
sleep 3

# Run migrations
docker-compose run --rm backend alembic upgrade head

print_success "Database migrations completed"
echo ""

# Step 5: Start the backend service
print_info "Step 5: Starting the backend service..."

docker-compose up -d backend

# Wait for backend to be ready
sleep 5

# Check if backend is responding
if curl -s http://localhost:8000/health > /dev/null; then
    print_success "Backend service is running"
else
    print_error "Backend service failed to start"
    docker-compose logs backend
    exit 1
fi
echo ""

# Step 6: Final status
print_header
echo ""
print_success "HR System is now running!"
echo ""
echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Access Information:                                      ║${NC}"
echo -e "${BLUE}╠═══════════════════════════════════════════════════════════╣${NC}"
echo -e "${BLUE}║  API Documentation:   http://localhost:8000/docs          ║${NC}"
echo -e "${BLUE}║  Health Check:        http://localhost:8000/health        ║${NC}"
echo -e "${BLUE}║  API Base URL:        http://localhost:8000/api/v1        ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}Default Admin Credentials:${NC}"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo -e "${YELLOW}Useful Commands:${NC}"
echo "  View logs:        docker-compose logs -f backend"
echo "  Stop system:      docker-compose down"
echo "  Run tests:        docker-compose exec backend pytest"
echo "  Database shell:   docker-compose exec db psql -U postgres"
echo ""
echo -e "${GREEN}Enjoy using HR System!${NC}"
echo ""
