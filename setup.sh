#!/bin/bash
# Complete setup script for Mazmun Project
# Runs everything from scratch to running server

set -e  # Exit on error

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║          MAZMUN - PDF Search System Setup                      ║"
echo "║          Complete Installation & Startup                       ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Functions
print_step() {
    echo -e "${BLUE}▶ $1${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Step 1: Check Python
print_step "Step 1/8: Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 not found. Please install Python 3.8+"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
print_success "Found: $PYTHON_VERSION"
echo ""

# Step 2: Create virtual environment
print_step "Step 2/8: Creating virtual environment..."
if [ -d "venv" ]; then
    print_warning "Virtual environment already exists, skipping..."
else
    python3 -m venv venv
    print_success "Virtual environment created"
fi
echo ""

# Step 3: Activate virtual environment
print_step "Step 3/8: Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"
echo ""

# Step 4: Upgrade pip
print_step "Step 4/8: Upgrading pip..."
pip install --upgrade pip -q
print_success "Pip upgraded"
echo ""

# Step 5: Install dependencies
print_step "Step 5/8: Installing dependencies..."
echo "   This may take 3-5 minutes..."
pip install -r requirements.txt -q
print_success "All dependencies installed"
echo ""

# Step 6: Download AI models
print_step "Step 6/8: Downloading AI models (~200MB)..."
echo "   This may take 2-5 minutes depending on internet speed..."
python download_models.py
if [ $? -eq 0 ]; then
    print_success "AI models downloaded and cached"
else
    print_error "Failed to download models"
    exit 1
fi
echo ""

# Step 7: Create migrations for main app
print_step "Step 7/9: Creating migrations for main app..."
python manage.py makemigrations main
if [ $? -eq 0 ]; then
    print_success "Migrations created"
else
    print_warning "No new migrations to create"
fi
echo ""

# Step 8: Run all migrations
print_step "Step 8/9: Running database migrations..."
python manage.py migrate
if [ $? -eq 0 ]; then
    print_success "Database migrations completed"
else
    print_error "Failed to run migrations"
    exit 1
fi
echo ""

# Step 9: Verify migrations
print_step "Step 9/9: Verifying setup..."
python manage.py check
if [ $? -eq 0 ]; then
    print_success "System check passed"
else
    print_error "System check failed"
    exit 1
fi
echo ""

# Summary
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                    SETUP COMPLETED! 🎉                         ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 Installation Summary:"
echo "   ✓ Virtual environment created"
echo "   ✓ Dependencies installed"
echo "   ✓ AI models downloaded (~200MB)"
echo "   ✓ Database migrated"
echo ""
echo "🚀 Starting Django server..."
echo ""
echo "   Server will start at: http://127.0.0.1:8000/"
echo "   Press Ctrl+C to stop"
echo ""
echo "════════════════════════════════════════════════════════════════"
echo ""

# Start server
python manage.py runserver
