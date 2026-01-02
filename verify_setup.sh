#!/bin/bash
# Verification script to check CAN 2025 Chatbot setup

echo "🏆 CAN 2025 RAG Chatbot - Setup Verification"
echo "=============================================="
echo ""

# Track failures
FAILURES=0

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1 (MISSING)"
        ((FAILURES++))
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $1/"
    else
        echo -e "${RED}✗${NC} $1/ (MISSING)"
        ((FAILURES++))
    fi
}

check_command() {
    if command -v $1 &> /dev/null; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1 (NOT INSTALLED)"
        ((FAILURES++))
    fi
}

echo "Checking Python & Node..."
check_command python3
check_command npm
check_command git

echo ""
echo "Checking Backend Files..."
check_dir "backend/project"
check_dir "backend/chatbot"
check_file "backend/manage.py"
check_file "backend/requirements.txt"
check_file "backend/.env.example"
check_file "backend/chatbot/models.py"
check_file "backend/chatbot/views.py"
check_file "backend/chatbot/rag_service.py"

echo ""
echo "Checking Frontend Files..."
check_dir "frontend/src"
check_file "frontend/package.json"
check_file "frontend/vite.config.js"
check_file "frontend/index.html"
check_file "frontend/src/components/ChatBot.jsx"

echo ""
echo "Checking Infrastructure Files..."
check_dir "infrastructure"
check_file "infrastructure/main.tf"
check_file "infrastructure/variables.tf"

echo ""
echo "Checking Documentation..."
check_file "README.md"
check_file "QUICKSTART.md"
check_file "DEPLOYMENT.md"
check_file "API.md"
check_file "IMPLEMENTATION_SUMMARY.md"
check_file ".gitignore"

echo ""
echo "Checking Django Setup..."
if [ -d "backend/.venv" ]; then
    echo -e "${GREEN}✓${NC} backend/.venv/ (virtual environment)"
else
    echo -e "${YELLOW}!${NC} backend/.venv/ (not created - run: python3 -m venv backend/.venv)"
fi

if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✓${NC} backend/.env"
else
    echo -e "${YELLOW}!${NC} backend/.env (not created - run: cp backend/.env.example backend/.env)"
fi

echo ""
echo "Checking Frontend Setup..."
if [ -d "frontend/node_modules" ]; then
    echo -e "${GREEN}✓${NC} frontend/node_modules/ (npm dependencies)"
else
    echo -e "${YELLOW}!${NC} frontend/node_modules/ (not installed - run: cd frontend && npm install)"
fi

echo ""
echo "=============================================="

if [ $FAILURES -eq 0 ]; then
    echo -e "${GREEN}✅ All files present!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Set up backend:   cd backend && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    echo "2. Configure .env:   cp .env.example .env"
    echo "3. Run migrations:   python manage.py migrate"
    echo "4. Start server:     python manage.py runserver"
    echo "5. Set up frontend:  cd frontend && npm install && npm run start"
    echo ""
    echo "Or use the quick setup: ./start.sh"
else
    echo -e "${RED}❌ $FAILURES file(s) missing!${NC}"
    exit 1
fi
