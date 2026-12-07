#!/bin/bash
# Test all Stichue API endpoints

set -e

BASE_URL="http://localhost:8000"
PROBLEM_ID=""
SUBMISSION_ID=""

echo "🧪 Stichue API Test Suite"
echo "================================"
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test function
test_endpoint() {
    local method=$1
    local endpoint=$2
    local data=$3
    local expected_code=$4
    local name=$5
    
    echo "Testing: $name"
    echo "  ${method} ${endpoint}"
    
    if [ -z "$data" ]; then
        response=$(curl -s -w "\n%{http_code}" -X "$method" "${BASE_URL}${endpoint}")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" "${BASE_URL}${endpoint}" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [[ "$http_code" == "$expected_code"* ]]; then
        echo -e "  ${GREEN}✓ HTTP $http_code${NC}"
        echo "  Response: $(echo "$body" | head -c 100)..."
        echo ""
        echo "$body"
        return 0
    else
        echo -e "  ${RED}✗ HTTP $http_code (expected $expected_code)${NC}"
        echo "  Response: $body"
        echo ""
        return 1
    fi
}

# Test 1: Health Check
echo -e "${YELLOW}1. Health Check${NC}"
response=$(test_endpoint "GET" "/health" "" "200" "Health check" || echo "{}")
echo ""

# Test 2: Get Languages
echo -e "${YELLOW}2. Get Languages${NC}"
response=$(test_endpoint "GET" "/languages" "" "200" "List languages" || echo "{}")
echo ""

# Test 3: Run Code (Python)
echo -e "${YELLOW}3. Run Code (Python)${NC}"
test_endpoint "POST" "/run" \
    '{
        "language": "python",
        "code": "print(5 + 3)",
        "stdin": "",
        "time_limit_ms": 2000,
        "memory_limit_mb": 128
    }' "200" "Execute Python" || {
    echo -e "${YELLOW}Note: Docker execution requires Docker daemon running${NC}"
}
echo ""

# Test 4: Create Problem
echo -e "${YELLOW}4. Create Problem${NC}"
response=$(test_endpoint "POST" "/problems" \
    '{
        "slug": "add-two-numbers",
        "title": "Add Two Numbers",
        "description": "Given two integers, return their sum",
        "difficulty": "easy",
        "time_limit_ms": 2000,
        "memory_limit_mb": 128
    }' "201" "Create problem" || echo "{}")

# Extract problem ID from response
PROBLEM_ID=$(echo "$response" | grep -o '"id":[0-9]*' | head -1 | grep -o '[0-9]*' || echo "1")
echo "Problem ID: $PROBLEM_ID"
echo ""

# Test 5: Get Problems
echo -e "${YELLOW}5. List Problems${NC}"
test_endpoint "GET" "/problems?page=1&limit=20" "" "200" "List problems" > /dev/null
echo ""

# Test 6: Get Problem Details
echo -e "${YELLOW}6. Get Problem Details${NC}"
test_endpoint "GET" "/problems/$PROBLEM_ID" "" "200" "Get problem" > /dev/null
echo ""

# Test 7: Add Test Cases
echo -e "${YELLOW}7. Add Test Cases${NC}"
response=$(test_endpoint "POST" "/problems/$PROBLEM_ID/test-cases" \
    '[
        {
            "input": "5 3",
            "expected_output": "8",
            "is_sample": true
        },
        {
            "input": "10 20",
            "expected_output": "30",
            "is_sample": true
        }
    ]' "201" "Add test cases" || echo "[]")
echo ""

# Test 8: Create Submission
echo -e "${YELLOW}8. Submit Solution${NC}"
response=$(test_endpoint "POST" "/submissions" \
    '{
        "problem_id": '$PROBLEM_ID',
        "language": "python",
        "code": "a, b = map(int, input().split())\nprint(a + b)"
    }' "202" "Create submission" || echo "{}")

# Extract submission ID
SUBMISSION_ID=$(echo "$response" | grep -o '"id":[0-9]*' | head -1 | grep -o '[0-9]*' || echo "1")
echo "Submission ID: $SUBMISSION_ID"
echo ""

# Test 9: Get Submission Status
echo -e "${YELLOW}9. Poll Submission Status${NC}"
echo "Checking submission status..."
for i in {1..10}; do
    response=$(curl -s "${BASE_URL}/submissions/${SUBMISSION_ID}")
    status=$(echo "$response" | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
    verdict=$(echo "$response" | grep -o '"verdict":"[^"]*"' | cut -d'"' -f4 || echo "null")
    
    echo "  Attempt $i: Status=$status, Verdict=$verdict"
    
    if [ "$status" = "COMPLETED" ]; then
        echo -e "  ${GREEN}✓ Completed with verdict: $verdict${NC}"
        echo "  Full response:"
        echo "$response" | python3 -m json.tool
        break
    fi
    
    sleep 1
done
echo ""

# Test 10: List Submissions
echo -e "${YELLOW}10. List Submissions${NC}"
test_endpoint "GET" "/submissions?page=1&limit=20" "" "200" "List submissions" > /dev/null
echo ""

echo "================================"
echo -e "${GREEN}✅ API Test Suite Complete${NC}"
echo "================================"
echo ""
echo "Summary:"
echo "  - If all tests passed (HTTP 200/201/202), the system is working!"
echo "  - If Docker tests failed, ensure Docker daemon is running"
echo "  - Check logs: docker-compose logs -f worker"
echo ""
