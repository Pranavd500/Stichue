# Stichue - Deployment Guide

## Current Status
✅ **Production-Ready for Development/Demo**
- API Server: Fully functional
- Database: PostgreSQL with auto-migrations
- Job Queue: Redis with 2 worker processes
- All CRUD operations working
- Submission workflow operational (queuing works, execution pending Docker fix)

## System Architecture

### Services
1. **API** (FastAPI, localhost:8000)
   - 10 endpoints across 5 routers
   - Auto-generated OpenAPI docs at `/docs`
   - Full CRUD for problems and submissions

2. **PostgreSQL** (localhost:5432)
   - Problems, TestCases, Submissions tables
   - Automatic schema creation on startup
   - Persistent data in Docker volume

3. **Redis** (localhost:6379)
   - Job queue for submission processing
   - 2 worker processes consuming jobs
   - Blocking queue with timeout

4. **Workers** (2 instances)
   - Listen for jobs on Redis queue
   - Process submissions against test cases
   - Update database with results

## Running the System

### Start Everything
```bash
cd /Users/pranav/Documents/stichue
docker-compose up -d
```

### Check Status
```bash
docker-compose ps
# Should show: api, postgres, redis, worker, worker-2 all running
```

### View Logs
```bash
# API logs
docker-compose logs api -f

# Worker logs
docker-compose logs worker-1 -f
docker-compose logs worker-2 -f

# Database logs
docker-compose logs postgres -f
```

### Stop Everything
```bash
docker-compose down
```

## API Endpoints

### Health Check
```bash
GET /health
# Response: {"status":"healthy","dependencies":{"database":"ok","redis":"ok"}}
```

### Languages
```bash
GET /languages
# Response: List of supported languages (Python, JavaScript, C++)
```

### Problems
```bash
# Create
POST /problems
{
  "slug": "problem-id",
  "title": "Problem Title",
  "description": "Problem description",
  "difficulty": "easy|medium|hard"
}

# List
GET /problems?difficulty=easy&page=1&limit=20

# Get one
GET /problems/{id}
```

### Test Cases
```bash
# Add test cases
POST /problems/{id}/test-cases
[
  {
    "input": "test input",
    "expected_output": "expected output",
    "is_sample": true
  }
]
```

### Submissions
```bash
# Create
POST /submissions
{
  "problem_id": 1,
  "language": "python",
  "code": "print('hello')"
}

# Check status
GET /submissions/{id}

# List
GET /submissions?page=1
```

## Database Schema

### Problems
- id (PK)
- slug (unique)
- title
- description
- difficulty (easy/medium/hard)
- time_limit_ms (default: 2000)
- memory_limit_mb (default: 128)
- created_at, updated_at

### TestCases
- id (PK)
- problem_id (FK)
- input
- expected_output
- is_sample
- order_index

### Submissions
- id (PK)
- problem_id (FK)
- language
- source_code
- status (QUEUED/RUNNING/COMPLETED/FAILED)
- verdict (ACCEPTED/WRONG_ANSWER/etc)
- created_at, started_at, finished_at

### SubmissionResults
- id (PK)
- submission_id (FK)
- test_case_id (FK)
- verdict
- stdout, stderr
- time_ms, memory_kb

## Configuration

### Environment Variables
Configured in `docker-compose.yml`:
- `DATABASE_URL`: PostgreSQL connection
- `REDIS_URL`: Redis connection
- `DEBUG`: Debug logging (true/false)

### Limits (configurable in `app/core/config.py`)
- Code size limit: 64 KB
- Output size limit: 64 KB
- Default time limit: 2000 ms
- Default memory limit: 128 MB
- Rate limiting: 5 requests/minute

## Example Workflow

```bash
# 1. Create a problem
PROBLEM=$(curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "sum-numbers",
    "title": "Sum Two Numbers",
    "description": "Add two integers",
    "difficulty": "easy"
  }')
PROBLEM_ID=$(echo $PROBLEM | jq '.id')

# 2. Add test cases
curl -X POST http://localhost:8000/problems/$PROBLEM_ID/test-cases \
  -H "Content-Type: application/json" \
  -d '[
    {"input": "2 3", "expected_output": "5", "is_sample": true},
    {"input": "10 20", "expected_output": "30", "is_sample": true}
  ]'

# 3. Submit solution
SUBMISSION=$(curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d "{
    \"problem_id\": $PROBLEM_ID,
    \"language\": \"python\",
    \"code\": \"a, b = map(int, input().split())\\nprint(a + b)\"
  }")
SUBMISSION_ID=$(echo $SUBMISSION | jq '.id')

# 4. Check status
curl http://localhost:8000/submissions/$SUBMISSION_ID

# 5. Watch worker process it
docker logs stichue-worker-1 -f
```

## Known Limitations

### Docker Execution
❌ Code execution currently unavailable (Docker socket access issue in containers)
- Submissions queue successfully
- Workers receive jobs but can't execute
- **Workaround**: See Option 2 below

### Next Steps for Full Functionality
1. Enable Docker code execution
2. Add authentication
3. Add user management
4. Add problem tags/categories
5. Add leaderboards

