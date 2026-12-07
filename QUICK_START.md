# Stichue Quick Start - Option A (Host Machine)

## ✅ System Status: RUNNING

Your system is currently operational with all services running.

## In 30 Seconds

**API is live at**: `http://localhost:8000`

**OpenAPI docs**: `http://localhost:8000/docs`

**Check health:**
```bash
curl http://localhost:8000/health
```

## Common Tasks

### 1. Run the Integration Test
```bash
bash TEST_OPTION_A.sh
```

This will:
- Create a test problem
- Add test cases
- Submit Python code
- Execute the code
- Show results

### 2. Create a Problem Manually
```bash
curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "my-first-problem",
    "title": "My First Problem",
    "description": "A simple test problem",
    "difficulty": "easy"
  }'
```

### 3. Add Test Cases
```bash
# Replace PROBLEM_ID with the ID from above
curl -X POST http://localhost:8000/problems/PROBLEM_ID/test-cases \
  -H "Content-Type: application/json" \
  -d '[
    {"input": "5", "expected_output": "10", "is_sample": true},
    {"input": "3", "expected_output": "6", "is_sample": true}
  ]'
```

### 4. Submit Code
```bash
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": PROBLEM_ID,
    "language": "python",
    "code": "n = int(input())\nprint(n * 2)"
  }'
```

### 5. Check Results
```bash
# Replace SUBMISSION_ID with the ID from above
curl http://localhost:8000/submissions/SUBMISSION_ID
```

## Logs

```bash
# API logs
tail -f api.log

# Worker 1 logs
tail -f worker1.log

# Worker 2 logs
tail -f worker2.log

# Database logs
docker-compose -f docker-compose.prod.yml logs -f postgres

# Redis logs
docker-compose -f docker-compose.prod.yml logs -f redis
```

## Stop Services

```bash
# Kill all workers and API
pkill -f "uvicorn app.main"
pkill -f "python3 -m app.queue"

# Stop database and cache
docker-compose -f docker-compose.prod.yml down
```

## Start Services

```bash
# Start database and cache (wait 5-10 seconds)
docker-compose -f docker-compose.prod.yml up -d

# Start API
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &

# Start 2 workers
nohup python3 -m app.queue > worker1.log 2>&1 &
nohup python3 -m app.queue > worker2.log 2>&1 &

# Wait for startup
sleep 3

# Verify
curl http://localhost:8000/health
```

## Available Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | System health check |
| GET | `/languages` | Supported languages |
| POST | `/problems` | Create problem |
| GET | `/problems` | List problems |
| GET | `/problems/{id}` | Get problem details |
| POST | `/problems/{id}/test-cases` | Add test cases |
| POST | `/submissions` | Submit solution |
| GET | `/submissions/{id}` | Get submission status |
| GET | `/submissions` | List submissions |

## Supported Languages

- python
- java
- cpp
- javascript
- c

## Next: What to Do?

### Option 1: Keep Testing Option A
- It works! Use it for local development
- Perfect for prototyping and testing
- Simple deployment model

### Option 2: Enable Docker Code Execution
- Read `ENABLE_DOCKER_EXECUTION.md`
- Choose between:
  - **Option B**: Docker containers can execute code (better isolation)
  - **Option C**: Kubernetes (enterprise-grade)

### Option 3: Deploy to Production
- Read `PRODUCTION_READY.md`
- Add authentication
- Set up monitoring
- Configure load balancing

## Troubleshooting

**Something not working?**

1. Check if services are running:
```bash
curl http://localhost:8000/health
docker-compose -f docker-compose.prod.yml ps
ps aux | grep -E "uvicorn|app.queue"
```

2. Check logs for errors:
```bash
tail -20 api.log
tail -20 worker1.log
```

3. Verify ports are available:
```bash
lsof -i :8000   # API
lsof -i :5432   # PostgreSQL
lsof -i :6379   # Redis
```

4. Restart services:
```bash
# See "Start Services" section above
```

## Questions?

Refer to:
- `CURRENT_STATUS.md` - Detailed system status
- `OPTION_A_DEPLOYMENT.md` - Deployment details
- `ENABLE_DOCKER_EXECUTION.md` - Option B/C setup
- `PRODUCTION_READY.md` - Production features

---

**Happy coding! 🚀**
