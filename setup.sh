#!/bin/bash
set -e

echo "========================================================="
echo "WebVault Setup script for Unix / Linux / macOS"
echo "========================================================="

# Create directories
echo "Creating backend uploads, exports, and logs directories..."
mkdir -p webvault-backend/uploads
mkdir -p webvault-backend/exports
mkdir -p webvault-backend/logs

# Copy .env if not exists
if [ ! -f .env ]; then
    echo "Copying .env.example to .env..."
    cp .env.example .env
fi

# Setup backend virtual environment
echo "Setting up Python virtual environment..."
cd webvault-backend
if [ ! -d venv ]; then
    python3 -m venv venv
fi
source venv/bin/activate

echo "Installing Python requirements..."
python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Installing Playwright browsers..."
playwright install

echo "Running database migrations..."
alembic stamp head || true
alembic upgrade head

echo "Seeding database..."
python app/utils/seed.py

cd ..

# Setup frontend
echo "Setting up frontend..."
cd webvault-frontend
echo "Installing Node modules..."
npm install

echo "========================================================="
echo "Setup Completed Successfully!"
echo "========================================================="
echo ""
echo "To run the application:"
echo "1. In one terminal, start the Backend API:"
echo "   cd webvault-backend"
echo "   source venv/bin/activate"
echo "   uvicorn main:app --reload --port 8000"
echo ""
echo "2. In another terminal, start the Frontend:"
echo "   cd webvault-frontend"
echo "   npm run dev"
echo "========================================================="
cd ..
