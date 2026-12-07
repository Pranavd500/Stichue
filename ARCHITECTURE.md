# Stichue Architecture - Phases 1 & 2

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│  Postman / cURL / Frontend (future) / CI/CD pipelines          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
            ┌─────────────────────────────────┐
            │      API SERVER (FastAPI)       │  Phase 3: To be implemented
            ├─────────────────────────────────┤
            │ POST /submissions                │
            │ GET /submissions/{id}            │
            │ POST /run                        │
            │ GET /problems                    │
            │ POST /problems                   │
            └────────┬────────────────────────┘
                     │ Enqueue     Poll
                     ▼ (Producer)  (Read)
            ┌─────────────────────┐
            │  REDIS QUEUE        │  ◄── Phase 2: Implemented
            │                     │
            │ pending_jobs (FIFO) │
            └────────┬────────────┘
                     │ BRPOP (blocking)
                     ▼
         ┌─────────────────────────┐
         │   WORKER POOL (N pods)  │  ◄── Phase 2: Implemented
         │                         │
         │ 1. Pop job from queue   │
         │ 2. Load submission      │
         │ 3. Execute test cases   │
         │ 4. Save results         │
         │ 5. Mark complete        │
         └────────┬────────────────┘
                  │ Runs containers
                  ▼ Read/write DB
         ┌─────────────────────────────────────┐
         │      DOCKER ENGINE                  │  ◄── Phase 2: Implemented
         │                                     │
         │ ┌─────────────────────────────────┐ │
         │ │ Container (Sandbox Environment) │ │
         │ │ - No network                    │ │
         │ │ - Read-only FS                  │ │
         │ │ - Memory limit                  │ │
         │ │ - Timeout enforcement           │ │
         │ │ - Non-root user                 │ │
         │ └─────────────────────────────────┘ │
         └──────────────────┬──────────────────┘
                            │ Persist results
                            ▼
      ┌────────────────────────────────────────┐
      │   DATABASE (PostgreSQL)                 │  ◄── Phase 1: Models Created
      │                                        │
      │ • submissions                          │
      │ • submission_results (per-test)        │
      │ • problems                             │
      │ • test_cases                           │
      │ • users (v2)                           │
      └────────────────────────────────────────┘
```

---

## Data Flow: Submission Execution

```
1. CLIENT SUBMITS
   ┌─────────────────────────┐
   │ POST /submissions       │
   │ {                       │
   │   "problem_id": 1,      │
   │   "language": "python", │
   │   "code": "..."         │
   │ }                       │
   └────────────┬────────────┘
                │
                ▼
   
2. API CREATES SUBMISSION
   ┌──────────────────────────────────┐
   │ SubmissionService.create()       │
   │ → INSERT INTO submissions        │
   │   status='QUEUED'                │
   │   created_at=NOW()               │
   │ ← Returns submission_id=42       │
   └────────────┬─────────────────────┘
                │
                ▼
   
3. API ENQUEUES JOB
   ┌──────────────────────────┐
   │ JobProducer.enqueue(42)  │
   │ → LPUSH pending_jobs 42  │
   │ ← Returns immediately    │
   └────────────┬─────────────┘
                │
                ▼
   
4. API RESPONDS
   ┌──────────────────────────┐
   │ HTTP 202 Accepted        │
   │ {                        │
   │   "id": 42,              │
   │   "status": "QUEUED",    │
   │   "created_at": "..."    │
   │ }                        │
   └──────────────────────────┘
   
   [Client polls /submissions/42]
   
   ║
   ║ Meanwhile in background:
   ║
   ▼

5. WORKER POPS JOB
   ┌──────────────────────────────────┐
   │ JobWorker._process_one_job()     │
   │ → BRPOP pending_jobs 5s          │
   │ ← Returns (key, submission_id)   │
   │ Submission 42 found!             │
   └────────────┬─────────────────────┘
                │
                ▼

6. WORKER MARKS RUNNING
   ┌────────────────────────────────────┐
   │ SubmissionService.mark_running()   │
   │ → UPDATE submissions               │
   │   status='RUNNING'                 │
   │   started_at=NOW()                 │
   │ ← Success                          │
   └────────────┬───────────────────────┘
                │
                ▼

7. WORKER EXECUTES TEST CASES
   ┌────────────────────────────────────────┐
   │ For each test_case:                    │
   │                                        │
   │ a) DockerRunner.execute()              │
   │    → Create container                  │
   │    → Write code file                   │
   │    → Compile if needed                 │
   │    → Run with limits                   │
   │    → Collect output                    │
   │    → Clean up                          │
   │    ← ExecutionResult                   │
   │                                        │
   │ b) JudgeService.evaluate()             │
   │    → Normalize outputs                 │
   │    → Compare with expected             │
   │    → Assign verdict                    │
   │    ← Verdict (ACCEPTED/WA/TLE/...)     │
   │                                        │
   │ c) SubmissionService.save_result()     │
   │    → INSERT INTO submission_results    │
   │    → store verdict, stdout, time       │
   │    ← SubmissionResult saved            │
   │                                        │
   │ d) If verdict != ACCEPTED: break       │
   │                                        │
   └────────────┬───────────────────────────┘
                │
                ▼

8. WORKER AGGREGATES VERDICTS
   ┌────────────────────────────────────┐
   │ JudgeService.aggregate_verdicts()  │
   │ verdicts = [ACCEPTED, ACCEPTED,    │
   │            WRONG_ANSWER]           │
   │ → Pick worst (priority order)      │
   │ ← final_verdict = WRONG_ANSWER     │
   └────────────┬───────────────────────┘
                │
                ▼

9. WORKER MARKS COMPLETED
   ┌────────────────────────────────────┐
   │ SubmissionService.mark_completed() │
   │ → UPDATE submissions               │
   │   status='COMPLETED'               │
   │   verdict='WRONG_ANSWER'           │
   │   total_time_ms=145                │
   │   max_memory_kb=8420               │
   │   finished_at=NOW()                │
   │ ← Success                          │
   └────────────┬───────────────────────┘
                │
                ▼

10. CLIENT POLLS RESULT
    ┌───────────────────────────────────┐
    │ GET /submissions/42               │
    │ → Fetch from DB                   │
    │ ← HTTP 200                        │
    │ {                                 │
    │   "id": 42,                       │
    │   "status": "COMPLETED",          │
    │   "verdict": "WRONG_ANSWER",      │
    │   "results": [                    │
    │     {                             │
    │       "test_case_id": 1,          │
    │       "verdict": "ACCEPTED",      │
    │       "time_ms": 45,              │
    │       "stdout": "8\n"             │
    │     },                            │
    │     {                             │
    │       "test_case_id": 2,          │
    │       "verdict": "WRONG_ANSWER",  │
    │       "time_ms": 100,             │
    │       "stdout": "9\n"             │
    │     }                             │
    │   ]                               │
    │ }                                 │
    └───────────────────────────────────┘
```

---

## State Diagram: Submission Lifecycle

```
              ┌─────────┐
              │ QUEUED  │  ◄─ Created by API
              │         │
              └────┬────┘
                   │ Worker pops from queue
                   │ Starts execution
                   ▼
              ┌─────────┐
              │ RUNNING │  ← All test cases being executed
              │         │
              └────┬────┘
                   │ All tests done
                   │
         ┌─────────┴──────────┐
         │                    │
         ▼                    ▼
    ┌─────────┐          ┌─────────┐
    │COMPLETED│          │ FAILED  │
    │verdict= │          │ error   │
    │ACCEPTED │          │ message │
    │WA, TLE, │          │         │
    │etc.     │          └─────────┘
    └─────────┘
         ▲
         │ Stuck job recovery
         │ (cron resets stale RUNNING)
         │
    └────────────────────────────┘
```

---

## Component Details

### Phase 1: Business Logic ✅
```
JudgeService
├─ normalize_output()       → Clean whitespace
├─ evaluate()              → Compare + verdict
└─ aggregate_verdicts()    → Worst verdict

ProblemService
├─ create_problem()        → DB insert
├─ get_problem()           → DB select
├─ list_problems()         → DB query + pagination
├─ update_problem()        → DB update
├─ delete_problem()        → DB delete (cascade)
├─ add_test_case()         → DB insert
└─ get_test_cases()        → DB query

SubmissionService
├─ create_submission()     → DB insert (QUEUED)
├─ get_submission()        → DB select
├─ list_submissions()      → DB query + pagination
├─ mark_running()          → DB update
├─ mark_completed()        → DB update
├─ mark_failed()           → DB update
├─ save_result()           → DB insert
└─ recover_stuck_jobs()    → DB update (recovery)
```

### Phase 2: Execution ✅
```
JobProducer
├─ enqueue()               → LPUSH to Redis
└─ get_queue_depth()       → LLEN

JobWorker
├─ start()                 → Main loop
├─ _process_one_job()      → BRPOP + execute
└─ _execute_submission()   → Run all tests

DockerRunner
├─ execute()               → Orchestrate
├─ health_check()          → Ping Docker
├─ _compile()              → If needed
├─ _run_container()        → Execute with limits
└─ _determine_verdict()    → Based on metrics

RunnerUtils
├─ create_temp_directory() → mkdtemp
├─ cleanup_temp_directory()→ rmtree
├─ write_code_file()       → File write
└─ read_file_safe()        → File read (bounded)
```

### Phase 3: API Endpoints ⏳ (To be implemented)
```
HealthRouter
├─ GET /health             → Check dependencies

LanguagesRouter
├─ GET /languages          → List supported

RunRouter
├─ POST /run               → Sync execution

ProblemsRouter
├─ POST /problems          → Create
├─ GET /problems           → List
├─ GET /problems/{id}      → Get detail
└─ POST /problems/{id}/tc  → Add test cases

SubmissionsRouter
├─ POST /submissions       → Create (202)
├─ GET /submissions/{id}   → Poll status
└─ GET /submissions        → List history
```

---

## Performance Characteristics

| Operation | Time | Bottleneck |
|-----------|------|-----------|
| Create submission | 10ms | DB insert |
| Enqueue job | 1ms | Redis LPUSH |
| Dequeue job | 1ms | Redis BRPOP |
| Python execution | 50-100ms | Container startup |
| C++ compilation | 100-500ms | GCC |
| Verdict evaluation | 1-5ms | String compare |
| Total job latency | 200-700ms | Container creation |

---

## Scaling Considerations

```
Horizontal Scaling (Workers)
├─ Add more worker pods
├─ Each handles 1 job at a time
├─ Queue distributes FIFO
└─ No coordination needed

Database Scaling
├─ Read replicas for queries
├─ Single writer (submissions table)
├─ Index on problem_id, status, created_at
└─ Partition on created_at (annual)

Redis Scaling
├─ Single primary (queue bottleneck: none)
├─ Replication for HA
├─ No partitioning needed (small keys)
└─ Throughput: 10k+ ops/sec

Resource Usage (per worker)
├─ CPU: 0.5 core during execution
├─ Memory: 100MB base + 128MB per container
├─ Disk: Temp files only (cleaned up)
└─ Network: Minimal (no external calls)
```

---

## Deployment Topology

### Local Development
```
docker-compose
├─ postgres:16
├─ redis:7
├─ api:1
└─ worker:2
```

### Production (Kubernetes)
```
Namespace: stichue
├─ Deployment: api (3 pods)
│  ├─ Port: 8000
│  ├─ CPU: 500m
│  └─ Memory: 512Mi
│
├─ Deployment: worker (8 pods)
│  ├─ Requests: 500m CPU, 256Mi Memory
│  ├─ Limits: 1000m CPU, 512Mi Memory
│  └─ Volume: docker.sock (privileged)
│
├─ StatefulSet: postgres (1 pod)
│  ├─ Port: 5432
│  ├─ Volume: 50Gi (persistent)
│  └─ Replicas: (optional read replicas)
│
└─ Deployment: redis (1 pod)
   ├─ Port: 6379
   ├─ Memory: 2Gi
   └─ Persistence: RDB + AOF
```

---

## Security Layers

```
Layer 1: Network
└─ Container has no eth0 (--network none)

Layer 2: Capabilities
└─ No CAP_SYS_ADMIN, CAP_NET_RAW, etc.

Layer 3: Privilege
└─ No setuid/setgid bit (--security-opt no-new-privileges)

Layer 4: Filesystem
├─ Root FS read-only
└─ /tmp is 10MB with noexec

Layer 5: Resources
├─ Memory: 128M hard cap
├─ CPU: 0.5 core
└─ PIDs: Max 64

Layer 6: User
└─ Non-root user (UID 1000)

Layer 7: Timeout
└─ Kill after time_limit_ms
```

## Monitoring & Observability

```
Logs (Structlog JSON)
├─ Every submission event
├─ Every container execution
├─ Every database operation
└─ Searchable: submission_id, language, verdict

Metrics (Prometheus)
├─ submissions_total (counter)
├─ execution_duration_seconds (histogram)
├─ queue_depth (gauge)
└─ active_workers (gauge)

Health Checks
├─ /health endpoint
├─ Database connectivity
├─ Redis connectivity
└─ Docker daemon status

Alerts (suggested)
├─ Queue depth > 100
├─ Worker failure rate > 5%
├─ Submission timeout
└─ Database connection pool exhausted
```
