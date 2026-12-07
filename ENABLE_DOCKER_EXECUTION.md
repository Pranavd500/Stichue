# Enabling Docker Code Execution - Option 2 Implementation Guide

## Current Status
✅ System is fully operational (Option 1)
⚠️ Code execution is queued but not executed (workers can't run Docker)

## The Issue
When running workers inside Docker containers, they cannot access the Docker daemon via socket even when mounted because:
1. Docker Python SDK has compatibility issues with socket mounting
2. Socket permissions may not allow container access
3. Network isolation prevents proper connection

## Solution: Use Docker CLI Instead of SDK
✅ Already implemented in `/app/runner/docker_runner.py`

### How It Works
Instead of Python Docker SDK:
```python
# OLD (broken in containers):
import docker
client = docker.from_env()

# NEW (works via CLI):
subprocess.run(["docker", "run", ...])
```

## Deployment Options

### Option A: Deploy on Host Machine (Recommended)
**Pros**: Works immediately, no changes needed
**Cons**: Not containerized

```bash
# 1. Install Python and Docker on host
pip install -r requirements.txt
docker install  # if not already installed

# 2. Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://localhost:5432/stichue
REDIS_URL=redis://localhost:6379
EOF

# 3. Start database and queue only in Docker
docker-compose up -d postgres redis

# 4. Run API and workers on host
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
python -m app.queue.worker &
python -m app.queue.worker &
```

### Option B: Use Docker with Proper Socket Mounting
**Pros**: Full containerization, production-like
**Cons**: Requires careful setup

```yaml
# docker-compose.yml - Worker service
worker:
  build:
    context: .
    dockerfile: Dockerfile.worker
  command: python -m app.queue
  volumes:
    # Mount socket with proper permissions
    - /var/run/docker.sock:/var/run/docker.sock
    # Also mount docker binary
    - /usr/bin/docker:/usr/bin/docker
    # Mount docker config
    - /root/.docker:/root/.docker
  environment:
    DOCKER_HOST: unix:///var/run/docker.sock
```

### Option C: Use Kubernetes with Docker-in-Docker (DinD)
**Pros**: Enterprise-grade, highly scalable
**Cons**: Complex setup

```yaml
# deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: stichue-worker
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: worker
        image: stichue-worker:latest
        env:
        - name: DOCKER_HOST
          value: "unix:///var/run/docker.sock"
        volumeMounts:
        - name: docker-socket
          mountPath: /var/run/docker.sock
      - name: docker
        image: docker:dind
        securityContext:
          privileged: true
      volumes:
      - name: docker-socket
        emptyDir: {}
```

## Testing Docker Execution Locally

### Quick Test
```bash
# Test if Docker CLI works
echo "2 3" | docker run --rm -i python:3.11 python -c "
a = int(input())
b = int(input())
print(a + b)
"
# Should output: 5
```

### Full Integration Test
```bash
# 1. Create problem
PROBLEM=$(curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "add-test",
    "title": "Add Numbers",
    "description": "Add two integers",
    "difficulty": "easy"
  }')
PROBLEM_ID=$(echo $PROBLEM | grep -o '"id":[0-9]*' | grep -o '[0-9]*')

# 2. Add test cases
curl -X POST http://localhost:8000/problems/$PROBLEM_ID/test-cases \
  -H "Content-Type: application/json" \
  -d '[
    {"input": "2 3", "expected_output": "5", "is_sample": true},
    {"input": "10 20", "expected_output": "30", "is_sample": true}
  ]'

# 3. Submit code
SUBMISSION=$(curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d "{
    \"problem_id\": $PROBLEM_ID,
    \"language\": \"python\",
    \"code\": \"a, b = map(int, input().split())\\nprint(a + b)\"
  }")
SUBMISSION_ID=$(echo $SUBMISSION | grep -o '"id":[0-9]*' | grep -o '[0-9]*')

# 4. Wait and check status
sleep 3
curl http://localhost:8000/submissions/$SUBMISSION_ID

# Should show: "status":"COMPLETED","verdict":"ACCEPTED"
```

## Troubleshooting

### "Docker daemon not accessible"
```bash
# Check if Docker is running
docker ps

# Check socket permissions
ls -la /var/run/docker.sock

# Fix permissions if needed
sudo chmod 666 /var/run/docker.sock
```

### "Permission denied"
```bash
# May need to add user to docker group
sudo usermod -aG docker $USER
# Then log out and back in
```

### "Image not found"
```bash
# Pull language images
docker pull python:3.11
docker pull node:20
docker pull gcc:13
```

### "Timeout during execution"
```bash
# Increase timeout in app/core/config.py
DEFAULT_TIME_LIMIT_MS = 5000  # was 2000

# Also check Docker daemon performance
docker stats
```

## Verification

### Check Worker Logs
```bash
# If worker is running and processing
docker logs stichue-worker-1 | grep -E "code_executed|job_received"

# Should see messages like:
# {"event":"job_received","submission_id":1}
# {"event":"code_executed","exit_code":0,"time_ms":245}
```

### Database Check
```bash
# Connect to database
psql postgresql://stichue:dev_password@localhost:5432/stichue

# Check submission results
SELECT * FROM submissions WHERE id = 1;
# Should show: status = COMPLETED, verdict = ACCEPTED

SELECT * FROM submission_results WHERE submission_id = 1;
# Should show: test results with verdicts
```

## Performance Tuning

### Optimize Docker Execution
```python
# In app/runner/docker_runner.py
# Tune these for your workload:

# CPU limit
"--cpus=0.5"  # Can increase to 1.0 or higher

# Memory limit
f"--memory={memory_limit_mb}m"  # Already configurable per problem

# PID limit
"--pids-limit=64"  # Prevent fork bombs

# Timeout
timeout_seconds  # Already configurable per problem
```

### Scale Workers
```yaml
# docker-compose.yml
# Add more workers:

worker-3:
  # Same config as worker, different name

worker-4:
  # Scales horizontally
```

## Production Deployment Checklist

- [ ] Docker execution tested and working
- [ ] Authentication added (JWT or API keys)
- [ ] Rate limiting enforced
- [ ] SSL/TLS certificates installed
- [ ] Database backups configured
- [ ] Worker health checks implemented
- [ ] Monitoring and alerting set up
- [ ] Log aggregation configured
- [ ] Load balancer configured (if multiple API instances)
- [ ] CI/CD pipeline set up

## Next Steps

1. **Immediate**: Deploy on host machine (Option A) for testing
2. **Short-term**: Fix Docker socket mounting (Option B) for containers
3. **Long-term**: Migrate to Kubernetes (Option C) for production scale

---

**Current Implementation**: Docker CLI-based execution ready
**Status**: Code execution framework in place, just needs deployment configuration
