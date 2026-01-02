#!/bin/bash
# Setup and run both backend and frontend for CAN 2025 Chatbot

set -e

echo "🏆 CAN 2025 RAG Chatbot - Setup & Run Script"
echo "=============================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Backend setup
echo -e "${BLUE}[1/4] Setting up Backend...${NC}"
cd backend

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate
echo "Installing dependencies..."
pip install -r requirements.txt > /dev/null 2>&1

if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

echo "Running migrations..."
python manage.py migrate > /dev/null 2>&1

echo -e "${GREEN}✓ Backend ready${NC}"

# Start backend in background
echo -e "${BLUE}[2/4] Starting Django server on port 8000...${NC}"
python manage.py runserver 127.0.0.1:8000 > /tmp/django.log 2>&1 &
DJANGO_PID=$!
echo "Django PID: $DJANGO_PID"

# Wait for Django to be ready
sleep 3
if ! ps -p $DJANGO_PID > /dev/null; then
    echo "Failed to start Django server"
    cat /tmp/django.log
    exit 1
fi

cd ..

# Frontend setup
echo -e "${BLUE}[3/4] Setting up Frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install > /dev/null 2>&1
fi

echo -e "${GREEN}✓ Frontend ready${NC}"

# Start frontend
echo -e "${BLUE}[4/4] Starting React dev server on port 3000...${NC}"
npm run start &
REACT_PID=$!
echo "React PID: $REACT_PID"

cd ..

# Success message
echo ""
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo ""
echo "Services running:"
echo "  - Frontend:  http://localhost:3000"
echo "  - Backend:   http://localhost:8000"
echo "  - API Docs:  http://localhost:8000/api/docs/"
echo "  - Admin:     http://localhost:8000/admin/"
echo ""
echo "To stop:"
echo "  kill $DJANGO_PID $REACT_PID"
echo ""
echo "To load sample data:"
echo "  cd backend"
echo "  python manage.py shell < ../load_sample_data.py"
echo ""

# Keep script running
wait
