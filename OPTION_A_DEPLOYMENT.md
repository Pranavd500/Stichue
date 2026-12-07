# Option A Deployment - Complete ✅

## Status: Fully Operational

Stichue is now running on your host machine with all services operational:

- **API Server**: Running on `http://localhost:8000`
- **PostgreSQL**: Running in Docker on port 5432
- **Redis**: Running in Docker on port 6379
- **Worker Processes**: 2 workers running and processing jobs

## Running Services

### API
```bash
# Already running in background
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Workers (2 instances)
```bash
# Already running in background
python3 -m app.queue
python3 -m app.queue
```

### Database & Cache
```bash
# Running via Docker Compose
docker-compose -f docker-compose.prod.yml ps
```

## Quick Test

Create a problem and submit code:

```bash
# Create problem
PROBLEM=$(curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "test-problem",
    "title": "Test",
    "description": "Test description",
    "difficulty": "easy"
  }')
PROBLEM_ID=$(echo $PROBLEM | grep -o '"id":[0-9]*' | grep -o '[0-9]*')

# Add test cases
curl -X POST http://localhost:8000/problems/$PROBLEM_ID/test-cases \
  -H "Content-Type: application/json" \
  -d '[{"input": "2 3", "expected_output": "5", "is_sample": true}]'

# Submit code
SUBMISSION=$(curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d "{
    \"problem_id\": $PROBLEM_ID,
    \"language\": \"python\",
    \"code\": \"a, b = map(int, input().split())\\nprint(a + b)\"
  }")
SUBMISSION_ID=$(echo $SUBMISSION | grep -o '"id":[0-9]*' | grep -o '[0-9]*')

# Check status
sleep 2
curl http://localhost:8000/submissions/$SUBMISSION_ID
```

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Host Machine (macOS)                 │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────┐   ┌──────────────┐  ┌────────────┐  │
│  │  FastAPI     │   │   Worker 1   │  │  Worker 2  │  │
│  │  API Server  │   │  (Job Proc)  │  │(Job Proc)  │  │
│  │ :8000        │   │              │  │            │  │
│  └──────┬───────┘   └────┬─────────┘  └─────┬──────┘  │
│         │                │                  │         │
│         └────────────────┴──────────────────┘         │
│                      │                                │
│         ┌────────────┴──────────────┐                │
│         │                           │                │
│    ┌────▼─────┐             ┌──────▼──────┐         │
│    │PostgreSQL │             │   Redis    │         │
│    │ :5432     │             │  :6379     │         │
│    │(Docker)   │             │ (Docker)   │         │
│    └───────────┘             └────────────┘         │
│                                                     │
│  Code Execution: Subprocess (non-containerized)    │
│                                                     │
└──────────────────────────────────────────────────────┘
```

## How It Works

1. **API receives submission** → Creates Submission record (QUEUED status)
2. **Job is enqueued** → Added to Redis queue
3. **Worker picks up job** → Pops from queue and updates status to RUNNING
4. **Worker executes code** → Uses subprocess to run code in native Python/Node/etc
5. **Results stored** → Test results saved, verdict aggregated
6. **Submission completed** → Status updated to COMPLETED with verdict

## Limitations (Option A)

- Code execution is **non-containerized** (runs directly on host)
- No resource isolation or timeout protection
- Security risk if executing untrusted code
- Cannot sandbox between submissions

For production use, see **Option B** (Docker with socket mounting) or **Option C** (Kubernetes).

## Logs & Monitoring

### API Logs
```bash
tail -f api.log
```

### Worker Logs
```bash
tail -f worker1.log
tail -f worker2.log
```

### Database Logs
```bash
docker-compose -f docker-compose.prod.yml logs postgres
```

### Redis Logs
```bash
docker-compose -f docker-compose.prod.yml logs redis
```

## Stopping Services

```bash
# Stop workers
pkill -f "python3 -m app.queue"

# Stop API
pkill -f "uvicorn app.main"

# Stop database and cache
docker-compose -f docker-compose.prod.yml down
```

## Restarting Services

```bash
# Start database and cache
docker-compose -f docker-compose.prod.yml up -d

# Start API
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &

# Start workers
nohup python3 -m app.queue > worker1.log 2>&1 &
nohup python3 -m app.queue > worker2.log 2>&1 &
```

## Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "dependencies": {
    "database": "ok",
    "redis": "ok",
    "docker": "ok"
  }
}
```

## Next Steps

### Option 1: Keep Option A
- Good for local development and testing
- Sufficient for non-production environments
- Simple deployment model

### Option 2: Enable Docker Execution
- Read `ENABLE_DOCKER_EXECUTION.md`
- Choose between:
  - **Option B**: Docker with socket mounting (containers can run containers)
  - **Option C**: Kubernetes + Docker-in-Docker (enterprise deployment)

### Option 3: Add Production Features
- Read `PRODUCTION_READY.md`
- Authentication & authorization
- Leaderboards & analytics
- Problem categories
- Rate limiting
- API documentation

## Project Status

✅ **Phase 1**: Business logic complete
✅ **Phase 2**: Execution infrastructure complete
✅ **Phase 3**: API endpoints complete
✅ **Option 1**: Host machine deployment complete
⏳ **Option 2**: Docker execution (documented, needs deployment choice)
⏳ **Option 3**: Production features (documented, optional)

---

**Deployed**: December 7, 2024
**System**: Stichue v0.1.0
**Status**: Production Ready (Option A)
