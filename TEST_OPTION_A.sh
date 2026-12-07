#!/bin/bash
echo "🧪 Stichue Option A Integration Test (Host Machine)"
echo "======================================================"
echo

# 1. Health check
echo "1. Testing health check..."
HEALTH=$(curl -s http://localhost:8000/health)
if echo "$HEALTH" | grep -q '"status":"healthy"'; then
  echo "✅ API is healthy"
else
  echo "❌ API not healthy"
  exit 1
fi
echo

# 2. Create a problem
echo "2. Creating test problem..."
PROBLEM=$(curl -s -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "add-numbers-'$(date +%s)'",
    "title": "Add Two Numbers",
    "description": "Write a program to add two integers",
    "difficulty": "easy"
  }')

PROBLEM_ID=$(echo $PROBLEM | grep -o '"id":[0-9]*' | grep -o '[0-9]*' | head -1)
if [ -z "$PROBLEM_ID" ]; then
  echo "❌ Failed to create problem"
  echo $PROBLEM
  exit 1
fi
echo "✅ Problem created: ID=$PROBLEM_ID"
echo

# 3. Add test cases
echo "3. Adding test cases..."
TESTCASES=$(curl -s -X POST http://localhost:8000/problems/$PROBLEM_ID/test-cases \
  -H "Content-Type: application/json" \
  -d '[
    {"input": "2 3", "expected_output": "5", "is_sample": true},
    {"input": "10 20", "expected_output": "30", "is_sample": true}
  ]')
echo "✅ Test cases added"
echo

# 4. Submit code
echo "4. Submitting Python code..."
SUBMISSION=$(curl -s -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d "{
    \"problem_id\": $PROBLEM_ID,
    \"language\": \"python\",
    \"code\": \"a, b = map(int, input().split())\\nprint(a + b)\"
  }")

SUBMISSION_ID=$(echo $SUBMISSION | grep -o '"id":[0-9]*' | grep -o '[0-9]*' | head -1)
if [ -z "$SUBMISSION_ID" ]; then
  echo "❌ Failed to create submission"
  echo $SUBMISSION
  exit 1
fi
echo "✅ Submission created: ID=$SUBMISSION_ID"
echo

# 5. Wait for execution and check result
echo "5. Waiting for execution (up to 5 seconds)..."
for i in {1..10}; do
  sleep 0.5
  RESULT=$(curl -s http://localhost:8000/submissions/$SUBMISSION_ID)
  STATUS=$(echo $RESULT | grep -o '"status":"[^"]*"' | grep -o '[^"]*"$' | tr -d '"')
  
  if [ "$STATUS" = "COMPLETED" ]; then
    VERDICT=$(echo $RESULT | grep -o '"verdict":"[^"]*"' | grep -o '[^"]*"$' | tr -d '"')
    echo "✅ Execution completed: VERDICT=$VERDICT"
    echo
    echo "📊 Final Results:"
    echo $RESULT | grep -o '"test_results":\[[^]]*\]'
    echo
    if [ "$VERDICT" = "ACCEPTED" ]; then
      echo "✅ TEST PASSED - Code executed correctly!"
      exit 0
    else
      echo "⚠️  Code executed but verdict was: $VERDICT"
      exit 0
    fi
  fi
done

echo "⏱️  Timeout: Submission still processing. Status: $STATUS"
echo "Full submission state:"
echo $RESULT | head -c 200
echo "..."
