#!/bin/bash
# Local Testing Guide for CAN 2025 RAG Chatbot

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  CAN 2025 RAG Chatbot - Local Testing Guide                   ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}This guide demonstrates local testing of the chatbot${NC}"
echo "with demo mode active (no Azure credentials required)."
echo ""

# Step 1: Kill existing processes
echo -e "${YELLOW}Step 1: Cleaning up existing processes...${NC}"
pkill -f "manage.py runserver" 2>/dev/null || true
pkill -f "vite" 2>/dev/null || true
pkill -f "npm run start" 2>/dev/null || true
sleep 2
echo -e "${GREEN}✓ Cleaned up${NC}"
echo ""

# Step 2: Start Django backend
echo -e "${YELLOW}Step 2: Starting Django backend...${NC}"
cd backend
source .venv/bin/activate
python manage.py migrate 2>&1 | grep -E "Applied|No migrations"
python manage.py runserver 127.0.0.1:8000 &
DJANGO_PID=$!
sleep 3

# Test health endpoint
if curl -s http://127.0.0.1:8000/api/health/ | grep -q "ok"; then
    echo -e "${GREEN}✓ Django backend running on http://127.0.0.1:8000${NC}"
    echo -e "   Health check: ${GREEN}✓ OK${NC}"
else
    echo -e "${YELLOW}⚠ Backend not responding yet, retrying...${NC}"
    sleep 2
fi
echo ""

# Step 3: Start React frontend
echo -e "${YELLOW}Step 3: Starting React frontend...${NC}"
cd ../frontend
npm run start > /dev/null 2>&1 &
REACT_PID=$!
sleep 5

# Detect which port React is using
if curl -s http://localhost:3000/ > /dev/null 2>&1; then
    REACT_PORT="3000"
    echo -e "${GREEN}✓ React frontend running on http://localhost:3000${NC}"
elif curl -s http://localhost:3001/ > /dev/null 2>&1; then
    REACT_PORT="3001"
    echo -e "${GREEN}✓ React frontend running on http://localhost:3001${NC}"
else
    echo -e "${YELLOW}⚠ Frontend not responding yet${NC}"
    REACT_PORT="3000"
fi
echo ""

# Step 4: Display available endpoints
echo -e "${YELLOW}Step 4: Available Test Endpoints${NC}"
echo ""
echo -e "${BLUE}API Endpoints:${NC}"
echo "  Health Check:      curl http://127.0.0.1:8000/api/health/"
echo "  API Documentation: http://127.0.0.1:8000/api/docs/"
echo "  Admin Panel:       http://127.0.0.1:8000/admin/"
echo ""
echo -e "${BLUE}Frontend:${NC}"
echo "  Web Interface:     http://localhost:${REACT_PORT}/"
echo ""

# Step 5: Test API endpoints
echo -e "${YELLOW}Step 5: Testing API Endpoints${NC}"
echo ""

# Test health
echo -n "  Health Endpoint:   "
if curl -s http://127.0.0.1:8000/api/health/ | grep -q "ok"; then
    echo -e "${GREEN}✓ OK${NC}"
else
    echo -e "${YELLOW}⚠ No response${NC}"
fi

# Test chat endpoint (demo mode)
echo -n "  Chat Endpoint:     "
CHAT_RESPONSE=$(curl -s -X POST http://127.0.0.1:8000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"user_query": "Who are the favorites?", "language": "en"}' 2>/dev/null)

if echo "$CHAT_RESPONSE" | grep -q "text"; then
    echo -e "${GREEN}✓ OK${NC}"
    echo ""
    echo -e "${BLUE}Sample Response:${NC}"
    echo "$CHAT_RESPONSE" | python -m json.tool 2>/dev/null | head -20
else
    echo -e "${YELLOW}⚠ Error${NC}"
fi

echo ""
echo -e "${YELLOW}Step 6: Frontend Testing${NC}"
echo ""
echo "  Open your browser and visit:"
echo -e "  ${GREEN}http://localhost:${REACT_PORT}${NC}"
echo ""
echo "  Try these queries:"
echo "  • 'Who are the favorites?'"
echo "  • 'Tell me about the teams'"
echo "  • 'When is the schedule?'"
echo "  • (Switch language in UI)"
echo ""

# Step 7: Additional commands
echo -e "${YELLOW}Step 7: Additional Commands${NC}"
echo ""
echo "  Load sample data:"
echo "    cd backend && python manage.py shell < load_sample_data.py"
echo ""
echo "  Create admin user:"
echo "    cd backend && python manage.py createsuperuser"
echo ""
echo "  Run tests:"
echo "    cd backend && python manage.py test chatbot.tests"
echo ""
echo "  Stop servers:"
echo "    kill $DJANGO_PID $REACT_PID"
echo ""

# Step 8: Demo mode notice
echo -e "${YELLOW}Step 8: Demo Mode Information${NC}"
echo ""
echo -e "${GREEN}✓ Running in DEMO MODE${NC}"
echo "  The RAG service is using mock responses because Azure OpenAI"
echo "  credentials are not configured."
echo ""
echo "  To enable full AI responses:"
echo "  1. Configure Azure resources (see AZURE-DEPLOYMENT.md)"
echo "  2. Set environment variables in .env:"
echo "     - AZURE_OPENAI_ENDPOINT"
echo "     - AZURE_OPENAI_KEY"
echo "     - AZURE_SEARCH_ENDPOINT"
echo "     - AZURE_SEARCH_KEY"
echo "     - AZURE_COSMOS_ENDPOINT"
echo "     - AZURE_COSMOS_KEY"
echo "  3. Restart the backend"
echo ""

# Step 9: Monitoring
echo -e "${YELLOW}Step 9: Monitoring${NC}"
echo ""
echo "  View Django logs:"
echo "    tail -f backend/debug.log"
echo ""
echo "  View browser console (DevTools):"
echo "    Press F12 in your browser"
echo ""

# Step 10: Keep servers running
echo -e "${YELLOW}Step 10: Server Status${NC}"
echo ""
echo -e "  Django Backend  (PID $DJANGO_PID): ${GREEN}Running${NC}"
echo -e "  React Frontend  (PID $REACT_PID):  ${GREEN}Running${NC}"
echo ""
echo "  Press Ctrl+C to stop servers"
echo ""

# Wait for user to exit
wait
