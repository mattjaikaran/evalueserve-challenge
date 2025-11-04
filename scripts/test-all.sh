#!/bin/bash

# Test All - Run both backend and frontend tests
echo "🧪 Running All Tests - PearlCard Fare Calculator"
echo "================================================"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Track test results
BACKEND_RESULT=0
FRONTEND_RESULT=0

echo ""
echo -e "${BLUE}🐍 Running Backend Tests...${NC}"
echo "----------------------------"

cd backend
if python -m pytest -v --tb=short; then
    echo -e "${GREEN}✅ Backend tests passed!${NC}"
    BACKEND_RESULT=0
else
    echo -e "${RED}❌ Backend tests failed!${NC}"
    BACKEND_RESULT=1
fi

echo ""
echo -e "${BLUE}⚛️  Running Frontend Tests...${NC}"
echo "-----------------------------"

cd ../frontend
if bun run test; then
    echo -e "${GREEN}✅ Frontend tests passed!${NC}"
    FRONTEND_RESULT=0
else
    echo -e "${RED}❌ Frontend tests failed!${NC}"
    FRONTEND_RESULT=1
fi

echo ""
echo "================================================"
echo -e "${BLUE}📊 Test Results Summary${NC}"
echo "================================================"

if [ $BACKEND_RESULT -eq 0 ]; then
    echo -e "Backend:  ${GREEN}✅ PASSED${NC}"
else
    echo -e "Backend:  ${RED}❌ FAILED${NC}"
fi

if [ $FRONTEND_RESULT -eq 0 ]; then
    echo -e "Frontend: ${GREEN}✅ PASSED${NC}"
else
    echo -e "Frontend: ${RED}❌ FAILED${NC}"
fi

echo ""

# Overall result
OVERALL_RESULT=$((BACKEND_RESULT + FRONTEND_RESULT))

if [ $OVERALL_RESULT -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! Ready for deployment.${NC}"
    exit 0
else
    echo -e "${RED}💥 Some tests failed. Please fix before deployment.${NC}"
    exit 1
fi
