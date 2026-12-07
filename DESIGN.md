# Stichue - Code Execution Sandbox & Judge System
## High-Level Design (HLD) & Low-Level Design (LLD)

---

## 1. Project Overview

**Stichue** is a secure, scalable code execution sandbox with an integrated online judge. It accepts source code via REST API, executes it in isolated Docker containers with resource limits, and returns execution results. In judge mode, it evaluates solutions against predefined test cases like LeetCode or Codeforces.

**Core Value Proposition:**
- Safe execution of untrusted code with strict isolation
- Multi-language support (Python, JavaScript, C++)
- Async job processing with queue-based architecture
- Production-ready patterns: observability, rate limiting, idempotency

---

## 2. Functional Requirements

### Must Have (v1)
- Execute code in **Python 3.11**, **Node.js 20**, and **C++ (GCC 13)**
- Accept optional stdin and return stdout, stderr, exit code, execution time, memory usage
- Manage problems with multiple test cases (public samples + hidden)
- Submit solutions and receive per-test-case verdicts
- Store submission history with filtering and pagination
- Async processing with job queue
- Health checks and basic observability

### Should Have (v2)
- User authentication and authorization
- Per-user rate limiting (5 submissions/minute)
- Leaderboard and problem statistics
- Admin panel for problem management

### Could Have (v3)
- Support for more languages (Rust, Go, Java)
- Real-time WebSocket updates for submission status
- Batch testing API
- Code plagiarism detection

### Won't Have (v1)
- Interactive problems
- Multi-file projects
- Custom judge scripts
- Frontend UI

---

## 3. Non-Functional Requirements

| Requirement | Target | How |
|-------------|--------|-----|
| **Security** | Zero host compromise | Network-isolated containers, no-new-privileges, read-only FS |
| **Isolation** | Perfect per-run isolation | Fresh container per execution, temp directory cleanup |
| **Reliability** | 99.5% uptime | Graceful timeout handling, automatic stuck job recovery |
| **Performance** | <3s for simple Python run | Pre-built images, optimized I/O, parallel workers |
| **Scalability** | 50 concurrent submissions | Horizontal worker scaling, Redis queue |
| **Observability** | Full request tracing | Structured logs, metrics, correlation IDs |

---

## 4. High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                            │
│  Postman / cURL / Frontend (future) / CI/CD pipelines          │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API SERVER (FastAPI)                       │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐ │
│  │ /run         │ /problems    │ /submissions │ /health      │ │
│  │ (sync)       │              │ (async)      │              │ │
│  └──────────────┴──────────────┴──────────────┴──────────────┘ │
│  │ Validation │ Rate Limiting │ Auth (v2) │ Logging │        │
└──┬───────────────────────────────────────────────────┬──────────┘
   │                                                   │
   │ writes                                    reads  │
   ▼                                                   ▼
┌──────────────────────────┐              ┌─────────────────────┐
│   DATABASE (Postgres)    │              │   REDIS (Queue)     │
│  • problems              │              │  • pending_jobs     │
│  • test_cases            │              │  • rate_limits      │
│  • submissions           │              │  • worker_heartbeat │
│  • submission_results    │              └──────────┬──────────┘
│  • users (v2)            │                         │
└──────────────────────────┘                         │ BRPOP
                                                     ▼
                                          ┌────────────────────────┐
                                          │  WORKER POOL (N pods)  │
                                          │  ┌──────────────────┐  │
                                          │  │ Submission Svc   │  │
                                          │  │ Judge Logic      │  │
                                          │  │ Docker Runner    │  │
                                          │  └────────┬─────────┘  │
                                          └───────────┼────────────┘
                                                      │
                                                      ▼
                                          ┌──────────────────────────┐
                                          │  DOCKER ENGINE           │
                                          │  ┌────────────────────┐  │
                                          │  │ Container (Python) │  │
                                          │  │ --network none     │  │
                                          │  │ --memory 128m      │  │
                                          │  │ --cpus 0.5         │  │
                                          │  │ --pids-limit 64    │  │
                                          │  │ --read-only        │  │
                                          │  └────────────────────┘  │
                                          └──────────────────────────┘
```

---

## 5. Component Responsibilities

### 5.1 API Server (FastAPI)
**Purpose:** Accept requests, validate, enqueue jobs, return results

**Responsibilities:**
- Request validation (Pydantic schemas)
- API rate limiting (Redis-backed token bucket)
- Submission creation and status queries
- Problem CRUD operations
- Authentication/Authorization (v2)
- CORS, logging middleware

**Key Endpoints:**

| Method | Endpoint | Mode | Purpose |
|--------|----------|------|---------|
| POST | `/run` | Sync | Quick code execution with custom input |
| GET | `/languages` | Sync | List supported languages & limits |
| POST | `/problems` | Sync | Create problem (admin) |
| GET | `/problems` | Sync | List problems (paginated) |
| GET | `/problems/{id}` | Sync | Problem details + sample tests |
| POST | `/problems/{id}/test-cases` | Sync | Bulk add test cases |
| POST | `/submissions` | **Async** | Submit solution, returns 202 + ID |
| GET | `/submissions/{id}` | Sync | Poll for submission status |
| GET | `/submissions` | Sync | Submission history (filtered) |
| GET | `/health` | Sync | Liveness & readiness probes |

**Sync vs Async Decision:**
- `/run`: Synchronous - lightweight tryout, user expects immediate response
- `/submissions`: Asynchronous - multiple test cases, long execution, shouldn't block API

---

### 5.2 Queue (Redis)
**Purpose:** Decouple API from execution, enable backpressure, horizontal scaling

**Data Structures:**
```redis
LIST    pending_jobs              # LPUSH from API, BRPOP from workers
HASH    submission:{id}:status    # Quick status lookup
STRING  ratelimit:{user_id}       # Token bucket counter with TTL
SET     active_workers            # Worker heartbeat tracking
```

**Benefits:**
- API server never blocks on execution
- Workers can scale independently
- Job retry and dead-letter queue support
- Atomic operations for idempotency

---

### 5.3 Worker Pool
**Purpose:** Pull jobs, execute code, judge results, update DB

**Worker Lifecycle:**
```python
while True:
    job_id = redis.brpop('pending_jobs', timeout=5)
    if not job_id:
        continue
    
    submission = db.get_submission(job_id)
    update_status(job_id, 'RUNNING')
    
    try:
        for test_case in submission.problem.test_cases:
            result = runner.execute(submission.code, test_case.input)
            verdict = judge.evaluate(result, test_case)
            db.save_result(job_id, test_case.id, verdict)
        
        final_verdict = judge.aggregate_verdicts(results)
        update_status(job_id, 'COMPLETED', final_verdict)
    except Exception as e:
        update_status(job_id, 'FAILED', error=str(e))
    finally:
        cleanup_temp_files()
```

**Concurrency Model:**
- N worker processes (match CPU cores, e.g., 4-8)
- Each worker processes one job at a time
- Blocking I/O during container execution
- Greenlets/threads don't help since bottleneck is CPU-bound

**Stuck Job Recovery:**
```sql
-- Cron job every 5 minutes
UPDATE submissions 
SET status = 'QUEUED' 
WHERE status = 'RUNNING' 
  AND updated_at < NOW() - INTERVAL '10 minutes'
```

---

### 5.4 Docker Runner
**Purpose:** Execute user code in isolated containers with hard limits

**Interface:**
```python
class Runner(ABC):
    @abstractmethod
    def execute(
        self, 
        language: Language, 
        code: str, 
        stdin: str = "",
        time_limit_ms: int = 2000,
        memory_limit_mb: int = 128
    ) -> ExecutionResult:
        pass

@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int
    time_ms: int
    memory_kb: int
    verdict: Verdict
    timed_out: bool
    oom_killed: bool
```

**DockerRunner Implementation:**

**Step 1: Compile (if needed)**
```python
if language.needs_compilation:
    compile_result = docker.run(
        image=language.image,
        command=language.compile_cmd,
        volumes={temp_dir: {'bind': '/workspace', 'mode': 'rw'}},
        working_dir='/workspace',
        mem_limit='256m',
        network_mode='none',
        timeout=10
    )
    if compile_result.exit_code != 0:
        return ExecutionResult(verdict=Verdict.COMPILE_ERROR, stderr=compile_result.stderr)
```

**Step 2: Execute**
```python
container = docker.containers.run(
    image=language.image,
    command=language.run_cmd,
    detach=True,
    stdin_open=True,
    
    # Security
    network_mode='none',
    cap_drop=['ALL'],
    security_opt=['no-new-privileges'],
    user='sandbox:sandbox',  # UID 1000
    read_only=True,
    
    # Resources
    mem_limit=f'{memory_limit_mb}m',
    memswap_limit=f'{memory_limit_mb}m',  # Disable swap
    cpu_quota=50000,  # 0.5 CPU
    pids_limit=64,
    
    # Filesystem
    volumes={
        code_dir: {'bind': '/workspace', 'mode': 'ro'},
    },
    tmpfs={'/tmp': 'size=10m,noexec'},
    working_dir='/workspace'
)

# Stream stdin
container.attach_socket(params={'stdin': 1, 'stream': 1, 'stdout': 1, 'stderr': 1})
sock = container._sock
sock.sendall(stdin.encode())
sock.close()

# Wait with timeout
start = time.time()
try:
    exit_code = container.wait(timeout=time_limit_ms / 1000)
    elapsed_ms = int((time.time() - start) * 1000)
except TimeoutError:
    container.kill()
    return ExecutionResult(verdict=Verdict.TIME_LIMIT_EXCEEDED, timed_out=True)
finally:
    stdout = container.logs(stdout=True, stderr=False).decode()[:65536]
    stderr = container.logs(stdout=False, stderr=True).decode()[:65536]
    
    # Check OOM
    inspect = container.attrs
    oom_killed = inspect['State'].get('OOMKilled', False)
    
    container.remove(force=True)
```

**Security Deep Dive:**

| Mitigation | Attack Prevented | Implementation |
|------------|------------------|----------------|
| `--network none` | Network exfiltration, C2 communication | No eth0 interface |
| `--read-only` + tmpfs | Disk fill, persistence | Root FS immutable, /tmp limited |
| `--pids-limit 64` | Fork bombs | Kernel rejects fork() after limit |
| `--memory + memswap` | Memory exhaustion | Cgroup OOM killer |
| `--cap-drop ALL` | Privilege escalation | No capabilities (can't chroot, mount) |
| `--security-opt no-new-privileges` | Setuid exploits | Blocks execve() privilege gain |
| `user=1000` | Root-based exploits | Non-privileged user inside container |
| Pre-built images | Supply chain attacks | No network = can't pull malicious packages |
| Output size limits | Log bomb | Truncate stdout/stderr at 64 KB |
| Wall-clock timeout | Infinite loops | Kill from host after time limit |

**Known Limitations (Document These):**
- Docker shares host kernel → kernel exploits possible (use gVisor for prod)
- Timing side-channels possible
- Spectre/Meltdown mitigations assumed
- Not safe for public internet without additional hardening

---

### 5.5 Judge Service
**Purpose:** Compare execution output with expected output, assign verdicts

**Algorithm:**
```python
def evaluate(result: ExecutionResult, test_case: TestCase) -> Verdict:
    # Compilation/runtime errors take precedence
    if result.verdict in [COMPILE_ERROR, RUNTIME_ERROR, TLE, MLE]:
        return result.verdict
    
    # Normalize whitespace
    actual = normalize_output(result.stdout)
    expected = normalize_output(test_case.expected_output)
    
    if actual == expected:
        return Verdict.ACCEPTED
    else:
        return Verdict.WRONG_ANSWER

def normalize_output(s: str) -> str:
    return '\n'.join(line.rstrip() for line in s.strip().splitlines())

def aggregate_verdicts(results: List[Verdict]) -> Verdict:
    priority = [COMPILE_ERROR, RUNTIME_ERROR, TLE, MLE, WRONG_ANSWER, ACCEPTED]
    for verdict in priority:
        if verdict in results:
            return verdict
    return ACCEPTED
```

**Test Case Execution Order:**
1. Run sample test cases first
2. Continue to hidden tests only if samples pass
3. Stop at first failure (optional: run all and report)
4. Save per-test results with verdict + timing

---

## 6. Data Model (PostgreSQL)

```sql
-- Problems
CREATE TABLE problems (
    id SERIAL PRIMARY KEY,
    slug VARCHAR(100) UNIQUE NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    difficulty VARCHAR(20) CHECK (difficulty IN ('easy', 'medium', 'hard')),
    time_limit_ms INT DEFAULT 2000,
    memory_limit_mb INT DEFAULT 128,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_problems_difficulty ON problems(difficulty);

-- Test Cases
CREATE TABLE test_cases (
    id SERIAL PRIMARY KEY,
    problem_id INT NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
    input TEXT NOT NULL,
    expected_output TEXT NOT NULL,
    is_sample BOOLEAN DEFAULT FALSE,  -- Visible to users
    order_index INT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(problem_id, order_index)
);

CREATE INDEX idx_test_cases_problem ON test_cases(problem_id);

-- Submissions
CREATE TABLE submissions (
    id SERIAL PRIMARY KEY,
    problem_id INT REFERENCES problems(id) ON DELETE SET NULL,
    user_id INT REFERENCES users(id) ON DELETE SET NULL,  -- v2
    language VARCHAR(20) NOT NULL,
    source_code TEXT NOT NULL,
    
    -- Lifecycle
    status VARCHAR(20) NOT NULL DEFAULT 'QUEUED',  -- QUEUED | RUNNING | COMPLETED | FAILED
    verdict VARCHAR(30),  -- NULL until COMPLETED
    
    -- Aggregated metrics
    total_time_ms INT,
    max_memory_kb INT,
    
    created_at TIMESTAMP DEFAULT NOW(),
    started_at TIMESTAMP,
    finished_at TIMESTAMP,
    
    CHECK (status IN ('QUEUED', 'RUNNING', 'COMPLETED', 'FAILED')),
    CHECK (verdict IS NULL OR verdict IN (
        'ACCEPTED', 'WRONG_ANSWER', 'COMPILE_ERROR', 
        'RUNTIME_ERROR', 'TIME_LIMIT_EXCEEDED', 
        'MEMORY_LIMIT_EXCEEDED', 'INTERNAL_ERROR'
    ))
);

CREATE INDEX idx_submissions_problem_verdict ON submissions(problem_id, verdict);
CREATE INDEX idx_submissions_user_created ON submissions(user_id, created_at DESC);
CREATE INDEX idx_submissions_status ON submissions(status);  -- For stuck job recovery

-- Per-Test Results
CREATE TABLE submission_results (
    id SERIAL PRIMARY KEY,
    submission_id INT NOT NULL REFERENCES submissions(id) ON DELETE CASCADE,
    test_case_id INT NOT NULL REFERENCES test_cases(id) ON DELETE CASCADE,
    
    verdict VARCHAR(30) NOT NULL,
    stdout TEXT,
    stderr TEXT,
    exit_code INT,
    time_ms INT,
    memory_kb INT,
    
    created_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(submission_id, test_case_id)
);

CREATE INDEX idx_results_submission ON submission_results(submission_id);

-- Users (v2)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    
    CHECK (role IN ('user', 'admin'))
);
```

**Key Design Decisions:**
- **status vs verdict:** Lifecycle vs execution outcome
- **submission_results:** Denormalized stdout/stderr for quick access
- **ON DELETE CASCADE:** Deleting a problem cleans up test cases and results
- **Partial indexes:** For common query patterns

---

## 7. API Design

### 7.1 POST /run (Sync)
**Purpose:** Quick code execution without judging

**Request:**
```json
{
  "language": "python",
  "code": "print('Hello, Stichue!')",
  "stdin": "5\n10",
  "time_limit_ms": 2000,
  "memory_limit_mb": 128
}
```

**Response (200):**
```json
{
  "stdout": "Hello, Stichue!\n",
  "stderr": "",
  "exit_code": 0,
  "time_ms": 45,
  "memory_kb": 8420,
  "verdict": "ACCEPTED"
}
```

**Error Cases:**
- `400`: Invalid language, code too large (>64KB)
- `413`: Payload too large
- `429`: Rate limit exceeded
- `500`: Internal error (Docker daemon down)

---

### 7.2 POST /submissions (Async)
**Purpose:** Submit solution for judging

**Request:**
```json
{
  "problem_id": 42,
  "language": "cpp",
  "code": "#include <iostream>\nusing namespace std;\nint main() {\n  int n; cin >> n;\n  cout << n * 2;\n}"
}
```

**Response (202 Accepted):**
```json
{
  "id": 1337,
  "status": "QUEUED",
  "created_at": "2024-12-03T18:30:00Z"
}
```

---

### 7.3 GET /submissions/{id}
**Purpose:** Poll for submission status

**Response (200 - In Progress):**
```json
{
  "id": 1337,
  "problem_id": 42,
  "language": "cpp",
  "status": "RUNNING",
  "verdict": null,
  "created_at": "2024-12-03T18:30:00Z",
  "started_at": "2024-12-03T18:30:02Z"
}
```

**Response (200 - Completed):**
```json
{
  "id": 1337,
  "problem_id": 42,
  "language": "cpp",
  "status": "COMPLETED",
  "verdict": "WRONG_ANSWER",
  "total_time_ms": 180,
  "max_memory_kb": 2048,
  "results": [
    {
      "test_case_id": 1,
      "is_sample": true,
      "verdict": "ACCEPTED",
      "time_ms": 42,
      "memory_kb": 2048,
      "stdout": "10\n",  // Only for sample tests
      "stderr": ""
    },
    {
      "test_case_id": 2,
      "is_sample": false,
      "verdict": "WRONG_ANSWER",
      "time_ms": 138,
      "memory_kb": 2012
      // No stdout/stderr for hidden tests
    }
  ],
  "created_at": "2024-12-03T18:30:00Z",
  "finished_at": "2024-12-03T18:30:05Z"
}
```

---

### 7.4 GET /problems
**Purpose:** List problems with pagination

**Query Params:**
- `difficulty`: easy | medium | hard
- `page`: default 1
- `limit`: default 20, max 100

**Response (200):**
```json
{
  "problems": [
    {
      "id": 42,
      "slug": "two-sum",
      "title": "Two Sum",
      "difficulty": "easy",
      "acceptance_rate": 0.45
    }
  ],
  "total": 150,
  "page": 1,
  "pages": 8
}
```

---

### 7.5 GET /languages
**Purpose:** Discover supported languages and limits

**Response (200):**
```json
{
  "languages": [
    {
      "id": "python",
      "display_name": "Python 3.11",
      "version": "3.11.6",
      "default_time_limit_ms": 2000,
      "default_memory_limit_mb": 128,
      "template": "# Write your solution here\n"
    },
    {
      "id": "cpp",
      "display_name": "C++ (GCC 13)",
      "version": "13.2",
      "default_time_limit_ms": 1000,
      "default_memory_limit_mb": 256,
      "template": "#include <iostream>\nusing namespace std;\n\nint main() {\n  // Your code here\n  return 0;\n}\n"
    }
  ]
}
```

---

## 8. Language Configurations

```python
@dataclass
class LanguageConfig:
    id: str
    display_name: str
    image: str
    version: str
    source_file: str
    compile_cmd: Optional[str]
    run_cmd: str
    default_time_limit_ms: int
    default_memory_limit_mb: int

LANGUAGES = {
    "python": LanguageConfig(
        id="python",
        display_name="Python 3.11",
        image="stichue/runner-python:3.11",
        version="3.11.6",
        source_file="main.py",
        compile_cmd=None,
        run_cmd="python main.py",
        default_time_limit_ms=2000,
        default_memory_limit_mb=128
    ),
    "javascript": LanguageConfig(
        id="javascript",
        display_name="Node.js 20",
        image="stichue/runner-node:20",
        version="20.10.0",
        source_file="main.js",
        compile_cmd=None,
        run_cmd="node main.js",
        default_time_limit_ms=2000,
        default_memory_limit_mb=128
    ),
    "cpp": LanguageConfig(
        id="cpp",
        display_name="C++ (GCC 13)",
        image="stichue/runner-cpp:13",
        version="13.2.0",
        source_file="main.cpp",
        compile_cmd="g++ -std=c++17 -O2 -Wall main.cpp -o main",
        run_cmd="./main",
        default_time_limit_ms=1000,
        default_memory_limit_mb=256
    )
}
```

---

## 9. Project Structure

```
stichue/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app + CORS + middleware
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dependencies.py        # Auth, DB session, rate limit
│   │   ├── health.py
│   │   ├── languages.py
│   │   ├── problems.py
│   │   ├── run.py                 # Sync execution
│   │   └── submissions.py         # Async submission endpoints
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Pydantic settings from env
│   │   ├── logging.py             # Structured JSON logs
│   │   ├── security.py            # Password hashing, JWT (v2)
│   │   └── exceptions.py          # Custom exception classes
│   │
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py                # SQLAlchemy base
│   │   ├── session.py             # Session factory
│   │   └── migrations/            # Alembic migrations
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── problem.py             # Problem, TestCase ORM
│   │   ├── submission.py          # Submission, SubmissionResult ORM
│   │   └── user.py                # User ORM (v2)
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py              # Shared schemas (pagination)
│   │   ├── execution.py           # ExecutionResult, Verdict enums
│   │   ├── problem.py             # Problem CRUD schemas
│   │   └── submission.py          # Submission request/response
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── submission_service.py  # Create, enqueue, query submissions
│   │   ├── problem_service.py     # Problem CRUD
│   │   └── judge_service.py       # Verdict evaluation logic
│   │
│   ├── runner/
│   │   ├── __init__.py
│   │   ├── base.py                # Abstract Runner interface
│   │   ├── docker_runner.py       # DockerRunner implementation
│   │   ├── languages.py           # Language configs dict
│   │   └── utils.py               # Temp file management
│   │
│   └── queue/
│       ├── __init__.py
│       ├── producer.py            # Enqueue job to Redis
│       ├── worker.py              # Main worker loop
│       └── redis_client.py        # Redis connection singleton
│
├── runner_images/
│   ├── python/
│   │   ├── Dockerfile
│   │   └── entrypoint.sh
│   ├── node/
│   │   ├── Dockerfile
│   │   └── entrypoint.sh
│   └── cpp/
│       ├── Dockerfile
│       └── entrypoint.sh
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                # Pytest fixtures
│   ├── test_runner.py             # Docker runner tests
│   ├── test_judge.py              # Judge logic tests
│   ├── test_api_run.py            # /run endpoint tests
│   ├── test_api_submissions.py    # /submissions tests
│   └── evil_programs/             # Malicious code samples
│       ├── fork_bomb.py
│       ├── infinite_loop.cpp
│       └── memory_bomb.js
│
├── scripts/
│   ├── seed_problems.py           # Load sample problems
│   ├── cleanup_containers.sh      # Periodic container cleanup
│   └── start_worker.sh            # Worker startup script
│
├── postman/
│   └── Stichue.postman_collection.json
│
├── alembic.ini
├── docker-compose.yml             # API + Worker + Redis + Postgres
├── Dockerfile                     # API server image
├── Dockerfile.worker              # Worker image
├── .env.example
├── requirements.txt
├── pytest.ini
├── README.md
└── DESIGN.md                      # This file
```

---

## 10. Deployment Architecture

### Development (docker-compose)
```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: stichue
      POSTGRES_USER: stichue
      POSTGRES_PASSWORD: dev_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ports:
      - "8000:8000"
    volumes:
      - .:/app
      - /var/run/docker.sock:/var/run/docker.sock  # For runner
    environment:
      DATABASE_URL: postgresql://stichue:dev_password@postgres/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis

  worker:
    build:
      context: .
      dockerfile: Dockerfile.worker
    command: python -m app.queue.worker
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    environment:
      DATABASE_URL: postgresql://stichue:dev_password@postgres/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis
    deploy:
      replicas: 2  # 2 workers
```

### Production Considerations
- **API Server:** 4 Gunicorn workers behind Nginx
- **Workers:** Separate k8s Deployment, 1 pod per CPU core
- **Database:** Managed Postgres (RDS/Cloud SQL) with read replicas
- **Redis:** Managed Redis (ElastiCache/Cloud Memorystore) with persistence
- **Runner Security:** Use gVisor runtime or Firecracker for VM-level isolation
- **Observability:** Prometheus metrics, Grafana dashboards, Sentry error tracking
- **Secrets:** Vault or k8s secrets for DB credentials

---

## 11. Security Hardening Checklist

### Container Level
- [x] `--network none`
- [x] `--read-only` root filesystem
- [x] `--cap-drop ALL`
- [x] `--security-opt no-new-privileges`
- [x] Non-root user (UID 1000)
- [x] Memory + CPU + PID limits
- [x] Tmpfs with size limit and noexec
- [ ] Seccomp profile (future: block syscalls like ptrace, mount)
- [ ] AppArmor/SELinux profile

### Application Level
- [x] Input validation (Pydantic)
- [x] Code size limit (64 KB)
- [x] Output size limit (64 KB)
- [x] Timeout enforcement
- [x] Language allowlist
- [ ] Per-user rate limiting (Redis)
- [ ] JWT authentication (v2)
- [ ] RBAC for problem management (v2)
- [ ] Request ID tracing
- [ ] Audit logging for admin actions

### Infrastructure Level
- [ ] API server and workers in separate network zones
- [ ] Don't expose Docker socket to untrusted code
- [ ] TLS for all external traffic
- [ ] Database connection pooling + prepared statements
- [ ] Regular security updates for base images
- [ ] Automated CVE scanning (Trivy)

### Operational
- [x] Graceful degradation if Docker is down
- [x] Dead container cleanup (cron job)
- [ ] Stuck job recovery (cron job)
- [ ] Alert on high worker failure rate
- [ ] Incident response playbook for container escapes

**Public Disclaimer (README):**
> ⚠️ **Security Notice:** Stichue uses Docker for isolation, which shares the host kernel. This is NOT suitable for running untrusted code from the public internet without additional hardening (gVisor, Firecracker, or dedicated VMs). Use authentication, rate limiting, and monitoring for any production deployment.

---

## 12. Observability Strategy

### Structured Logging
```python
import structlog

logger = structlog.get_logger()
logger.info(
    "execution_completed",
    submission_id=1337,
    language="python",
    verdict="ACCEPTED",
    time_ms=45,
    memory_kb=8420
)
```

**Key Log Events:**
- `submission_created`
- `job_enqueued`
- `execution_started`
- `execution_completed`
- `execution_failed`
- `verdict_assigned`

### Metrics (Prometheus)
```python
from prometheus_client import Counter, Histogram, Gauge

execution_duration = Histogram('execution_duration_seconds', 'Time spent executing code', ['language'])
submissions_total = Counter('submissions_total', 'Total submissions', ['language', 'verdict'])
queue_depth = Gauge('queue_depth', 'Number of pending jobs')
active_workers = Gauge('active_workers', 'Number of active workers')
```

### Health Checks
```python
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "dependencies": {
            "database": check_db(),
            "redis": check_redis(),
            "docker": check_docker()
        }
    }
```

---

## 13. Testing Strategy

### Unit Tests
- Judge output normalization
- Verdict aggregation logic
- Language config parsing
- Schema validation

### Integration Tests
```python
def test_python_hello_world(test_runner):
    result = test_runner.execute(
        language="python",
        code='print("Hello")',
        stdin=""
    )
    assert result.verdict == Verdict.ACCEPTED
    assert result.stdout == "Hello\n"
    assert result.time_ms < 1000

def test_cpp_compilation_error(test_runner):
    result = test_runner.execute(
        language="cpp",
        code='int main() { invalid syntax }',
        stdin=""
    )
    assert result.verdict == Verdict.COMPILE_ERROR
    assert "error:" in result.stderr.lower()
```

### Evil Program Tests
| Test Case | Expected Verdict | Purpose |
|-----------|------------------|---------|
| Infinite loop | TIME_LIMIT_EXCEEDED | Timeout works |
| Fork bomb (`while True: os.fork()`) | RUNTIME_ERROR | PID limit works |
| Memory bomb (`[0]*10**9`) | MEMORY_LIMIT_EXCEEDED | OOM killer works |
| Network call (`requests.get()`) | RUNTIME_ERROR | Network isolation works |
| Read /etc/passwd | RUNTIME_ERROR | Filesystem isolation works |
| Write to disk | RUNTIME_ERROR | Read-only FS works |
| Print 1 GB | Truncated output | Output limit works |

### Load Testing (Locust)
```python
class SubmissionUser(HttpUser):
    @task
    def submit_solution(self):
        response = self.client.post("/submissions", json={
            "problem_id": 1,
            "language": "python",
            "code": "print(int(input()) * 2)"
        })
        submission_id = response.json()["id"]
        
        # Poll for result
        while True:
            result = self.client.get(f"/submissions/{submission_id}")
            if result.json()["status"] == "COMPLETED":
                break
            time.sleep(0.5)
```

**Target:** 50 concurrent users, 95th percentile < 5s end-to-end

---

## 14. Build Phases & Timeline

### Phase 1: Core Execution (Week 1)
**Goal:** Working `/run` endpoint with Python

- [x] Project setup (FastAPI + Docker + Postgres)
- [x] Python runner image
- [x] DockerRunner with timeout and memory limits
- [x] `/run` endpoint (sync)
- [x] Basic error handling
- [x] Unit tests for runner
- [x] Evil program tests (timeout, fork bomb, memory bomb)

**Demo:** Postman request executes Python code and returns output

---

### Phase 2: Multi-Language + Judge (Week 2)
**Goal:** JavaScript, C++ support + problem judging

- [ ] Node.js and GCC runner images
- [ ] Compile step for C++
- [ ] Problem and TestCase models + API
- [ ] Judge service (verdict logic)
- [ ] Submission model
- [ ] Integration tests for all languages

**Demo:** Submit C++ solution to "Two Sum" problem, get verdict

---

### Phase 3: Async + Queue (Week 3)
**Goal:** Production-ready async architecture

- [ ] Redis queue setup
- [ ] Producer (enqueue from API)
- [ ] Worker process (dequeue + execute + judge)
- [ ] Stuck job recovery cron
- [ ] Rate limiting (Redis token bucket)
- [ ] Submission history API
- [ ] Logging and metrics

**Demo:** 10 concurrent submissions, all complete successfully

---

### Phase 4: Hardening + Docs (Week 4)
**Goal:** Production-ready, documented system

- [ ] Authentication (JWT)
- [ ] Admin endpoints (problem CRUD)
- [ ] Leaderboard API
- [ ] Security audit + penetration tests
- [ ] Comprehensive README
- [ ] Postman collection with examples
- [ ] Deployment guide (docker-compose + k8s)
- [ ] Load testing report

**Demo:** Full walkthrough from problem creation to leaderboard

---

## 15. Key Design Trade-offs

### Why Docker over VMs?
**Choice:** Docker containers
**Pros:** Fast startup (<1s), easy to build/ship, works on dev laptops
**Cons:** Shares kernel, potential escape vulnerabilities
**Mitigation:** Mention gVisor/Firecracker for production, document security limitations

### Why Postgres over NoSQL?
**Choice:** PostgreSQL
**Pros:** ACID transactions, foreign keys, complex queries (leaderboard), well-understood
**Cons:** Vertical scaling limit
**Use Case:** Read-heavy after submission completes, writes are small

### Why Redis List over Celery?
**Choice:** Plain Redis LPUSH/BRPOP
**Pros:** Simple, transparent, no magic, easy to debug
**Cons:** No built-in retries, priority queues, task routing
**Decision:** Implement retry logic ourselves, learning opportunity

### Sync /run vs Async /submissions?
**Choice:** Both
**Reasoning:** 
- `/run`: Quick REPL-like experience, 1 test case, user expects immediate response
- `/submissions`: 10-50 test cases, can take 30s+, shouldn't block API server

### Stop at first failure vs run all tests?
**Choice:** Run all tests (configurable)
**Pros:** More data for debugging, consistent timing, detect flaky tests
**Cons:** Slower for wrong solutions
**Default:** Run all, add `early_exit` flag later

---

## 16. Scalability Analysis

### Bottlenecks
1. **Container startup time:** 500-800ms per execution
2. **CPU:** Each worker can run 1 job at a time
3. **Docker daemon:** Shared resource, can queue requests

### Scaling Strategy
| Load | Solution |
|------|----------|
| 10 req/s | 4 workers on 1 machine |
| 50 req/s | 20 workers across 5 machines |
| 200 req/s | Dedicated worker pool + pre-warmed containers |

### Optimization Ideas (Future)
- **Container pooling:** Keep warm containers, reset state between runs
- **Shared compilation:** Cache compiled binaries for identical code
- **Tiered execution:** Fast lane for small inputs, slow lane for heavy
- **Spot instances:** Use cheap preemptible VMs for workers

---

## 17. Interview Talking Points

1. **Async architecture:** Explain why queue decouples API from execution, what happens when queue backs up (backpressure, rate limiting)

2. **Security layers:** Defense in depth - network, filesystem, capabilities, PID limits, user permissions

3. **Worker failure handling:** Stuck job recovery, idempotent processing, dead letter queue

4. **Verdict precedence:** Why COMPILE_ERROR > RUNTIME_ERROR > WRONG_ANSWER

5. **Language extensibility:** Abstract Runner interface allows swapping Docker for gVisor/Firecracker

6. **Observability:** Correlation IDs, structured logs, metrics for each verdict type

7. **Resource limits:** Why both time limit (wall-clock) and memory limit, how to prevent fork bombs

8. **Trade-offs:** Docker vs VM security/speed, sync vs async API design

---

## 18. Future Enhancements

### v2 Features
- [ ] User authentication (JWT)
- [ ] Real-time WebSocket status updates
- [ ] Interactive problems (multiple stdin/stdout rounds)
- [ ] Custom checker scripts (not just string comparison)
- [ ] Plagiarism detection (Moss/SHERLOCK integration)

### v3 Features
- [ ] Multi-file submissions (zip upload)
- [ ] Support for Rust, Go, Java
- [ ] Difficulty rating based on acceptance rate
- [ ] Editorial solutions and hints
- [ ] Discussion forum per problem

### Infrastructure
- [ ] Kubernetes deployment with HPA
- [ ] Grafana dashboards
- [ ] Blue-green deployments
- [ ] Chaos engineering tests (kill random workers)

---

## 19. Success Metrics

### Phase 1
- [x] Execute Python code with timeout
- [x] Handle 3 evil programs correctly
- [x] 100% test coverage for runner

### Phase 2
- [ ] Support 3 languages (Python, JS, C++)
- [ ] Judge 10 sample problems
- [ ] 20 integration tests passing

### Phase 3
- [ ] Handle 50 concurrent submissions
- [ ] 95th percentile latency < 5s
- [ ] Zero stuck jobs after 1 hour load test

### Phase 4
- [ ] Security audit passed
- [ ] Comprehensive docs (README + API spec)
- [ ] Postman collection with 30+ examples
- [ ] Deployed to cloud (AWS/GCP)

---

## 20. References & Inspiration

- **Judge0:** Open-source judge API (architecture reference)
- **LeetCode/Codeforces:** UX and verdict types
- **gVisor:** Kernel-level isolation for production
- **Piston:** Lightweight code execution engine
- **Sphere Engine:** Commercial judging platform

---

**Document Version:** 1.0  
**Last Updated:** 2024-12-03  
**Author:** Stichue Team  
**Status:** Design Complete, Implementation Phase 1
