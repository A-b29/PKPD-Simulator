#!/bin/bash
# PKPD Simulator Network Configuration Test
# Tests connectivity between frontend and backend

echo "==================================="
echo "PKPD Simulator Network Test"
echo "==================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
BACKEND_URL="http://localhost:8000"
FRONTEND_URL="http://localhost:3000"

echo "Configuration:"
echo "  Backend URL: $BACKEND_URL"
echo "  Frontend URL: $FRONTEND_URL"
echo ""

# Test 1: Backend Health Check
echo "Test 1: Backend Health Check"
echo "Command: curl $BACKEND_URL/api/health"
echo ""

if response=$(curl -s -w "\n%{http_code}" "$BACKEND_URL/api/health" 2>/dev/null); then
    body=$(echo "$response" | head -1)
    status=$(echo "$response" | tail -1)
    
    if [ "$status" = "200" ]; then
        echo -e "${GREEN}✓ Backend is running (HTTP $status)${NC}"
        echo "Response: $body"
    else
        echo -e "${RED}✗ Backend returned HTTP $status${NC}"
        echo "Response: $body"
    fi
else
    echo -e "${RED}✗ Cannot connect to backend at $BACKEND_URL${NC}"
    echo "Make sure backend is running:"
    echo "  cd backend"
    echo "  uvicorn app.main:app --reload --port 8000"
fi
echo ""

# Test 2: Drug Database
echo "Test 2: Drug Database"
echo "Command: curl $BACKEND_URL/api/drugs"
echo ""

if response=$(curl -s -w "\n%{http_code}" "$BACKEND_URL/api/drugs" 2>/dev/null); then
    status=$(echo "$response" | tail -1)
    body=$(echo "$response" | head -1)
    
    if [ "$status" = "200" ]; then
        # Count drugs in response
        drug_count=$(echo "$body" | grep -o '"[a-z_]*"' | wc -l)
        echo -e "${GREEN}✓ Successfully loaded drug database (HTTP $status)${NC}"
        echo "Found ~$((drug_count / 10)) drugs"
    else
        echo -e "${RED}✗ Failed to load drugs (HTTP $status)${NC}"
    fi
else
    echo -e "${RED}✗ Cannot connect to drug endpoint${NC}"
fi
echo ""

# Test 3: Check Frontend Environment
echo "Test 3: Frontend Environment"
if [ -f "frontend/.env.local" ]; then
    echo -e "${GREEN}✓ frontend/.env.local exists${NC}"
    echo "Content:"
    cat frontend/.env.local | sed 's/^/  /'
else
    echo -e "${YELLOW}⚠ frontend/.env.local not found${NC}"
    echo "Create it with:"
    echo "  cp frontend/.env.local.example frontend/.env.local"
fi
echo ""

# Test 4: Check if Frontend is Running
echo "Test 4: Frontend Status"
if curl -s -o /dev/null -w "%{http_code}" "$FRONTEND_URL" 2>/dev/null | grep -q "200\|302"; then
    echo -e "${GREEN}✓ Frontend is running at $FRONTEND_URL${NC}"
else
    echo -e "${YELLOW}⚠ Cannot reach frontend${NC}"
    echo "To start frontend:"
    echo "  cd frontend"
    echo "  npm run dev"
fi
echo ""

# Summary
echo "==================================="
echo "Test Summary"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Ensure backend is running:"
echo "   cd backend && uvicorn app.main:app --reload"
echo ""
echo "2. Ensure frontend is running:"
echo "   cd frontend && npm run dev"
echo ""
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo "4. Open DevTools (F12) > Console to see [API] logs"
echo ""
echo "5. Try loading the page - drugs should load automatically"
echo ""
