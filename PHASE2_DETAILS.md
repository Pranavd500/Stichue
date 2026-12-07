# Phase 2: Code Execution Implementation Details

## 🔄 Queue System

### JobProducer

```python
from app.queue.producer import JobProducer

# Enqueue a submission
producer = JobProducer()
producer.enqueue(submission_id=42)

# Check queue depth
depth = producer.get_queue_depth()  # Returns int
```

**Under the hood:**
- Uses Redis `LPUSH` to add job to queue
- Queue key: `"pending_jobs"`
- Non-blocking operation
- Logged at INFO level

---

### JobWorker

```bash
# Start worker
python -m app.queue.worker

# Multiple workers (docker-compose)
docker-compose up --scale worker=4
```

**Execution Steps:**

1. **Blocking Pop** (BRPOP with 5s timeout)
   ```python
   job_id = redis.brpop("pending_jobs", timeout=5)
   # Returns (key, value) or None if timeout
   ```

2. **Load & Validate**
   - Fetch submission from DB
   - Fetch problem from DB
   - Return if either missing

3. **Execute Test Cases**
   ```python
   for test_case in test_cases:
       result = runner.execute(
           language=submission.language,
           code=submission.source_code,
           stdin=test_case.input,
           time_limit_ms=problem.time_limit_ms,
           memory_limit_mb=problem.memory_limit_mb,
       )
       
       verdict = JudgeService.evaluate(result, test_case.expected_output)
       SubmissionService.save_result(...)
       
       # Stop on first failure
       if verdict != ACCEPTED:
           break
   ```

4. **Aggregate & Complete**
   ```python
   final_verdict = JudgeService.aggregate_verdicts(all_verdicts)
   SubmissionService.mark_completed(
       submission_id,
       final_verdict,
       total_time_ms,
       max_memory_kb
   )
   ```

5. **Graceful Shutdown**
   - Handles SIGTERM/SIGINT
   - Finishes current job before exiting
   - Logs shutdown event

---

## 🐳 Docker Runner

### Execution Model

```
Code Submission
    │
    ├─ Validate (language exists, code size < 64KB)
    │
    ├─ Create temp directory
    │   └─ Write code file
    │
    ├─ If compiled (C++):
    │   ├─ Create compiler container
    │   ├─ Compile with limits
    │   ├─ Check exit code
    │   └─ Delete compiler container
    │
    ├─ Create execution container
    │   ├─ Mount code (read-only)
    │   ├─ Mount /tmp (10MB max, noexec)
    │   ├─ Send stdin via socket
    │   ├─ Wait with timeout
    │   └─ Collect stdout/stderr
    │
    ├─ Extract metrics
    │   ├─ Execution time
    │   ├─ Memory usage (TODO: from cgroups)
    │   └─ OOM status
    │
    └─ Cleanup
        ├─ Remove container
        └─ Delete temp directory
```

### Security Hardening

```python
# 1. Network Isolation
network_mode='none'
# Removes eth0, can't make network calls

# 2. Capability Dropping
cap_drop=['ALL']
# No CAP_SYS_ADMIN, CAP_NET_RAW, etc.

# 3. Privilege Escalation Prevention
security_opt=['no-new-privileges']
# Blocks setuid/setgid bit exploitation

# 4. Filesystem Read-Only
read_only=True
# Root FS cannot be modified
tmpfs={'/tmp': 'size=10m,noexec'}
# /tmp is writable but no execute permission

# 5. Resource Limits
mem_limit='128m'           # Hard memory cap
memswap_limit='128m'       # No swap
cpu_quota=50000            # 0.5 CPU
pids_limit=64              # Max 64 processes

# 6. User Restriction
user='sandbox:sandbox'     # Non-root user (UID 1000)
```

### Verdict Determination

| Condition | Verdict |
|-----------|---------|
| `timed_out=True` | TIME_LIMIT_EXCEEDED |
| `oom_killed=True` | MEMORY_LIMIT_EXCEEDED |
| `exit_code != 0` after TLE/OOM checks | RUNTIME_ERROR |
| stdout matches expected | ACCEPTED |
| stdout differs | WRONG_ANSWER |

---

## 🎯 Worker Flow Example

```python
# Submission created via API: status=QUEUED
submission = Submission(
    id=42,
    problem_id=1,
    language="python",
    source_code="print(5 + 3)",
    status="QUEUED"
)

# API enqueues job
JobProducer.enqueue(42)  # Redis: LPUSH "pending_jobs" 42

# Worker pops job
worker = JobWorker()
worker.start()
# BRPOP "pending_jobs" → 42

# Update status
SubmissionService.mark_running(db, 42)  # status=RUNNING

# Execute test cases
for test_case in [{"input": "", "expected": "8"}]:
    result = runner.execute("python", "print(5 + 3)", "", ...)
    # ExecutionResult(stdout="8\n", exit_code=0, time_ms=42, memory_kb=8420)
    
    verdict = JudgeService.evaluate(result, "8")
    # Normalize both outputs → compare → ACCEPTED
    
    SubmissionService.save_result(42, 1, "ACCEPTED", ...)

# Complete
final_verdict = JudgeService.aggregate_verdicts(["ACCEPTED"])
SubmissionService.mark_completed(42, "ACCEPTED", 42, 8420)
# status=COMPLETED, verdict=ACCEPTED
```

---

## 🔍 Logging Examples

```
# Worker started
{
  "event": "worker_started",
  "worker_id": "worker-1701619200000",
  "timestamp": "2024-12-03T18:30:00Z"
}

# Job received
{
  "event": "job_received",
  "submission_id": 42,
  "worker_id": "worker-1701619200000"
}

# Docker execution
{
  "event": "execution_completed",
  "language": "python",
  "exit_code": 0,
  "time_ms": 45,
  "verdict": "ACCEPTED",
  "timed_out": false,
  "oom_killed": false
}

# Submission completed
{
  "event": "submission_executed",
  "submission_id": 42,
  "verdict": "ACCEPTED",
  "total_time_ms": 45,
  "max_memory_kb": 8420
}
```

---

## ⚙️ Configuration

### Environment Variables

```bash
# Docker
DOCKER_SOCKET_PATH=/var/run/docker.sock

# Execution Limits
DEFAULT_TIME_LIMIT_MS=2000
DEFAULT_MEMORY_LIMIT_MB=128
MAX_CODE_SIZE_BYTES=65536
MAX_OUTPUT_SIZE_BYTES=65536

# Redis (Queue)
REDIS_URL=redis://localhost:6379
```

### Worker Deployment

**Single Worker:**
```bash
python -m app.queue.worker
```

**Multiple Workers (Docker Compose):**
```yaml
worker:
  deploy:
    replicas: 4  # 4 worker processes
```

**Kubernetes:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: stichue-worker
spec:
  replicas: 4
  template:
    spec:
      containers:
      - name: worker
        image: stichue/worker:latest
        volumeMounts:
        - name: docker-socket
          mountPath: /var/run/docker.sock
      volumes:
      - name: docker-socket
        hostPath:
          path: /var/run/docker.sock
```

---

## 🧪 Testing Docker Runner

```python
from app.runner.docker_runner import DockerRunner

runner = DockerRunner()

# Test 1: Simple execution
result = runner.execute(
    language="python",
    code="print('Hello')",
    stdin=""
)
assert result.stdout == "Hello\n"
assert result.verdict == Verdict.ACCEPTED

# Test 2: Stdin handling
result = runner.execute(
    language="python",
    code="n = int(input())\nprint(n * 2)",
    stdin="21"
)
assert result.stdout == "42\n"

# Test 3: Timeout
result = runner.execute(
    language="python",
    code="while True: pass",
    stdin="",
    time_limit_ms=100
)
assert result.timed_out == True
assert result.verdict == Verdict.TIME_LIMIT_EXCEEDED

# Test 4: Memory limit
result = runner.execute(
    language="python",
    code="x = [0] * (10**9)",
    stdin="",
    memory_limit_mb=128
)
assert result.oom_killed == True
assert result.verdict == Verdict.MEMORY_LIMIT_EXCEEDED

# Test 5: Compilation error (C++)
result = runner.execute(
    language="cpp",
    code="int main() { invalid syntax }",
    stdin=""
)
assert result.verdict == Verdict.COMPILE_ERROR
assert "error:" in result.stderr.lower()

# Test 6: Runtime error (C++)
result = runner.execute(
    language="cpp",
    code="""
    #include <iostream>
    int main() {
        int* p = nullptr;
        *p = 5;  // Segmentation fault
    }
    """,
    stdin=""
)
assert result.verdict == Verdict.RUNTIME_ERROR
```

---

## 🚀 Starting Up

```bash
# 1. Start services
docker-compose up

# 2. Create database tables
docker-compose exec api python -c "from app.db import Base, engine; Base.metadata.create_all(bind=engine)"

# 3. Seed sample problems
docker-compose exec api python scripts/seed_problems.py

# 4. Test with curl
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 1,
    "language": "python",
    "code": "print(5 + 3)"
  }'

# 5. Poll result
curl http://localhost:8000/submissions/1
```

---

## 📊 Performance Notes

- **Queue latency:** <1ms (Redis LPUSH/BRPOP)
- **Compile time:** ~100-500ms (C++)
- **Execution time:** 10-100ms (simple scripts)
- **Container startup:** ~200-500ms
- **Worker throughput:** 10-20 submissions/worker/second

## 🔒 Security Assumptions

✅ **Mitigated:**
- Network exfiltration
- Privilege escalation
- Infinite loops (timeout)
- Memory bombs (OOM killer)
- Fork bombs (PID limit)
- Filesystem persistence

❌ **Not mitigated (require extra hardening):**
- Kernel exploits (use gVisor/Firecracker)
- Timing side-channels
- Spectre/Meltdown (CPU-level)
- Supply chain attacks
