# Phase 3: API Endpoints - Implementation Plan

## Overview

5 routers to implement (~200 total lines). These wire all the Phase 1 & 2 logic to HTTP endpoints.

---

## 1. Health Router (`api/health.py`)

**Purpose:** Diagnostic endpoint to check system health

**Endpoint:**
```
GET /health
```

**Response (200 OK):**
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

**Implementation:**
```python
# Check database
try:
    db.query(Problem).first()
    db_status = "ok"
except:
    db_status = "error"

# Check Redis
try:
    redis.ping()
    redis_status = "ok"
except:
    redis_status = "error"

# Check Docker
try:
    runner.health_check()
    docker_status = "ok"
except:
    docker_status = "error"
```

**Lines:** ~25

---

## 2. Languages Router (`api/languages.py`)

**Purpose:** List supported languages and templates

**Endpoint:**
```
GET /languages
```

**Response (200 OK):**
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
      "version": "13.2.0",
      "default_time_limit_ms": 1000,
      "default_memory_limit_mb": 256,
      "template": "#include <iostream>\nusing namespace std;\n\nint main() {\n  // Your code here\n  return 0;\n}\n"
    }
  ]
}
```

**Implementation:**
```python
# Already mostly done, just format response
return {
    "languages": [
        {
            "id": lang.id,
            "display_name": lang.display_name,
            "version": lang.version,
            "default_time_limit_ms": lang.default_time_limit_ms,
            "default_memory_limit_mb": lang.default_memory_limit_mb,
            "template": get_template(lang.id),
        }
        for lang in LANGUAGES.values()
    ]
}
```

**Lines:** ~20

---

## 3. Run Router (`api/run.py`)

**Purpose:** Synchronous code execution (no judging, just run)

**Endpoint:**
```
POST /run
Content-Type: application/json

{
  "language": "python",
  "code": "print('Hello')",
  "stdin": "",
  "time_limit_ms": 2000,
  "memory_limit_mb": 128
}
```

**Response (200 OK):**
```json
{
  "stdout": "Hello\n",
  "stderr": "",
  "exit_code": 0,
  "time_ms": 45,
  "memory_kb": 8420,
  "verdict": "ACCEPTED",
  "timed_out": false,
  "oom_killed": false
}
```

**Error Cases:**
- `400`: Invalid language, code too large
- `413`: Payload too large  
- `500`: Docker error

**Implementation:**
```python
# 1. Validate language
if request.language not in LANGUAGES:
    raise HTTPException(400, "Invalid language")

# 2. Validate code size
if len(request.code) > settings.max_code_size_bytes:
    raise HTTPException(413, "Code too large")

# 3. Run code
try:
    result = runner.execute(
        language=request.language,
        code=request.code,
        stdin=request.stdin or "",
        time_limit_ms=request.time_limit_ms or settings.default_time_limit_ms,
        memory_limit_mb=request.memory_limit_mb or settings.default_memory_limit_mb,
    )
    return result
except DockerError:
    raise HTTPException(500, "Execution failed")
```

**Lines:** ~30

---

## 4. Problems Router (`api/problems.py`)

**Purpose:** Problem management endpoints

**Endpoints:**

### Create Problem
```
POST /problems
Content-Type: application/json

{
  "slug": "two-sum",
  "title": "Two Sum",
  "description": "Find two numbers that add up to target",
  "difficulty": "easy",
  "time_limit_ms": 2000,
  "memory_limit_mb": 128
}
```

Response (201 Created): Full problem object

### List Problems
```
GET /problems?difficulty=easy&page=1&limit=20
```

Response (200 OK):
```json
{
  "problems": [...],
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

### Get Problem
```
GET /problems/{id}
```

Response (200 OK): Full problem + sample test cases

### Add Test Cases
```
POST /problems/{id}/test-cases
Content-Type: application/json

[
  {
    "input": "2 7 11\n9",
    "expected_output": "0 1",
    "is_sample": true
  },
  {
    "input": "3 3\n6",
    "expected_output": "0 1",
    "is_sample": false
  }
]
```

Response (201 Created): Array of created test cases

**Implementation:** ~50 lines
- Use ProblemService for all operations
- Handle pagination
- Filter test cases (sample only for GET)
- Return proper HTTP status codes

---

## 5. Submissions Router (`api/submissions.py`)

**Purpose:** Async submission handling

**Endpoints:**

### Create Submission
```
POST /submissions
Content-Type: application/json

{
  "problem_id": 42,
  "language": "python",
  "code": "..."
}
```

Response (202 Accepted):
```json
{
  "id": 1337,
  "status": "QUEUED",
  "created_at": "2024-12-03T18:30:00Z"
}
```

**Implementation:**
```python
# 1. Validate problem exists
problem = ProblemService.get_problem(db, request.problem_id)
if not problem:
    raise HTTPException(404, "Problem not found")

# 2. Validate language
if request.language not in LANGUAGES:
    raise HTTPException(400, "Invalid language")

# 3. Validate code size
if len(request.code) > settings.max_code_size_bytes:
    raise HTTPException(413, "Code too large")

# 4. Create submission
submission = SubmissionService.create_submission(db, request)

# 5. Enqueue job
JobProducer.enqueue(submission.id)

# 6. Return 202
return SubmissionResponse(
    id=submission.id,
    status=submission.status,
    created_at=submission.created_at.isoformat()
)
```

### Get Submission
```
GET /submissions/{id}
```

Response (200 OK):
```json
{
  "id": 1337,
  "problem_id": 42,
  "language": "python",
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
      "stdout": "10\n",
      "stderr": ""
    },
    {
      "test_case_id": 2,
      "is_sample": false,
      "verdict": "WRONG_ANSWER",
      "time_ms": 138,
      "memory_kb": 2012
    }
  ],
  "created_at": "2024-12-03T18:30:00Z",
  "finished_at": "2024-12-03T18:30:05Z"
}
```

**Implementation:**
```python
# 1. Load submission
submission = SubmissionService.get_submission(db, submission_id)
if not submission:
    raise HTTPException(404, "Submission not found")

# 2. Build response
response = SubmissionDetail(
    id=submission.id,
    problem_id=submission.problem_id,
    language=submission.language,
    status=submission.status,
    verdict=submission.verdict,
    total_time_ms=submission.total_time_ms,
    max_memory_kb=submission.max_memory_kb,
    created_at=submission.created_at.isoformat(),
    started_at=submission.started_at.isoformat() if submission.started_at else None,
    finished_at=submission.finished_at.isoformat() if submission.finished_at else None,
)

# 3. Add results if completed
if submission.status == "COMPLETED":
    response.results = [
        TestResultDetail(
            test_case_id=result.test_case_id,
            is_sample=result.test_case.is_sample,
            verdict=result.verdict,
            time_ms=result.time_ms,
            memory_kb=result.memory_kb,
            stdout=result.stdout if result.test_case.is_sample else None,
            stderr=result.stderr if result.test_case.is_sample else None,
        )
        for result in submission.results
    ]

return response
```

### List Submissions
```
GET /submissions?problem_id=42&status=COMPLETED&page=1&limit=20
```

Response (200 OK):
```json
{
  "submissions": [...],
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "pages": 8
  }
}
```

**Implementation:** ~60 lines
- Use SubmissionService for all operations
- Filter by problem_id and status (optional)
- Handle pagination
- Hide detailed results in list view

---

## Implementation Checklist

### Pre-Implementation
- [ ] Review all Phase 1 & 2 implementations
- [ ] Understand Pydantic schema validation
- [ ] Know FastAPI request/response patterns

### Health Router
- [ ] Database connectivity check
- [ ] Redis connectivity check
- [ ] Docker daemon check
- [ ] Return proper status

### Languages Router
- [ ] Format LANGUAGES dict
- [ ] Add code templates (or empty string)
- [ ] Return JSON response

### Run Router
- [ ] Input validation (language, code size)
- [ ] Call DockerRunner.execute()
- [ ] Handle exceptions
- [ ] Return ExecutionResult as JSON

### Problems Router
- [ ] POST create_problem + db.commit()
- [ ] GET list_problems with pagination
- [ ] GET get_problem by ID
- [ ] POST add_test_cases bulk
- [ ] Handle 404 errors
- [ ] Only show samples in GET detail

### Submissions Router
- [ ] POST create + enqueue
- [ ] GET fetch with results (if complete)
- [ ] GET list with filters + pagination
- [ ] Return 202 for POST
- [ ] Only show sample test outputs
- [ ] Handle 404 errors

---

## Testing After Implementation

```bash
# Health
curl http://localhost:8000/health

# Languages
curl http://localhost:8000/languages

# Run (sync)
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"language":"python","code":"print(5+3)"}'

# Problems
curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug":"add-two",
    "title":"Add Two Numbers",
    "description":"...",
    "difficulty":"easy"
  }'

curl http://localhost:8000/problems?difficulty=easy

# Submissions
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id":1,
    "language":"python",
    "code":"print(5+3)"
  }'

curl http://localhost:8000/submissions/1
```

---

## Code Statistics

| Router | Endpoints | Lines | Complexity |
|--------|-----------|-------|-----------|
| Health | 1 | 25 | Low |
| Languages | 1 | 20 | Low |
| Run | 1 | 30 | Low |
| Problems | 4 | 70 | Medium |
| Submissions | 3 | 90 | Medium |
| **Total** | **10** | **235** | - |

---

## Common Errors & Fixes

### Error: `LanguageNotFound`
**Fix:** Check LANGUAGES dict keys

### Error: `SubmissionNotFound` on poll
**Fix:** Submission may not exist yet, retry

### Error: `ProblemNotFound`
**Fix:** Validate problem_id before creating submission

### Error: 202 not returned
**Fix:** Use `status_code=202` in `@app.post()`

### Error: Results showing hidden test outputs
**Fix:** Check `is_sample` before including stdout

---

## Production Notes

- Add authentication before deploying (JWT, API key)
- Add rate limiting (5 submissions/minute per user)
- Add request size limits (don't allow 100MB code)
- Log all submissions for audit trail
- Monitor queue depth
- Alert on worker failures
- Cache language list (rarely changes)
