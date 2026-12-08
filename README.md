# 🚀 Stichue - Online Judge System

An **end-to-end online judge and code execution sandbox** built with Python, FastAPI, React, PostgreSQL, and Redis.

## ✨ Features

- 🎯 **Create & Manage Problems** - Define coding challenges with test cases
- 💻 **Multi-Language Support** - Python, JavaScript, Java, C++, C
- ⚡ **Real-Time Execution** - Submit code and get instant feedback
- 📊 **Background Job Processing** - Scalable worker queue system
- 🗄️ **Persistent Storage** - PostgreSQL database for all data
- 🔄 **Queue Management** - Redis-backed job queue
- 🎨 **Beautiful Web UI** - Intuitive interface for solving problems
- 🏃 **Multiple Workers** - Process submissions in parallel

## 🚀 Quick Start

### 1. Open Web UI
```
http://localhost:3000
```

### 2. Load Problems
Click "Load Problems" to see available challenges

### 3. Solve & Submit
Write code, click "Submit Solution", see results instantly!

## 📋 System Status

| Component | Status | URL |
|-----------|--------|-----|
| Web UI | ✅ Running | http://localhost:3000 |
| API Server | ✅ Running | http://localhost:8000 |
| Database | ✅ Running | localhost:5432 |
| Cache/Queue | ✅ Running | localhost:6379 |
| Workers | ✅ Running | Background (2x) |

## 📚 Documentation

- **[START_HERE.md](START_HERE.md)** - Quick start guide
- **[SYSTEM_COMPLETE.md](SYSTEM_COMPLETE.md)** - System overview
- **[QUICK_START.md](QUICK_START.md)** - Command reference
- **[DONE.txt](DONE.txt)** - Completion summary

## 🏗️ Architecture

```
┌─────────────────────────────────┐
│      Web Browser (3000)         │
│  View problems, write code      │
└────────────┬────────────────────┘
             │
┌────────────▼────────────────────┐
│    FastAPI Server (8000)        │
│    - Problems                   │
│    - Submissions                │
│    - Execution                  │
└────────────┬────────────────────┘
             │
   ┌─────────┼─────────┐
   │         │         │
┌──▼──┐  ┌───▼─┐  ┌───▼────┐
│  DB │  │Redis│  │Workers │
│  🗂️  │  │ 📦  │  │ ⚙️⚙️  │
└─────┘  └─────┘  └────────┘
```

## 🛠️ API Endpoints

```bash
# Create Problem
POST /problems
{
  "slug": "hello-world",
  "title": "Hello World",
  "description": "Print Hello World",
  "difficulty": "easy"
}

# Add Test Cases
POST /problems/{id}/test-cases
[
  {"input": "5", "expected_output": "Hello", "is_sample": true}
]

# Submit Code
POST /submissions
{
  "problem_id": 1,
  "language": "python",
  "code": "print('Hello World')"
}

# Check Status
GET /submissions/{id}

# Health Check
GET /health
```

## 💻 Supported Languages

| Language | Version |
|----------|---------|
| Python 🐍 | 3.11 |
| JavaScript 📱 | Node.js |
| Java ☕ | 11+ |
| C++ 🚀 | GCC |
| C | GCC |

## ⚙️ Running Services

### Start Everything
```bash
# 1. Database & Cache
docker-compose -f docker-compose.prod.yml up -d

# 2. API Server
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &

# 3. Workers (2x)
nohup python3 -m app.queue > worker1.log 2>&1 &
nohup python3 -m app.queue > worker2.log 2>&1 &

# 4. Web Server
nohup python3 serve.py > web.log 2>&1 &
```

### View Logs
```bash
tail -f api.log         # API server
tail -f worker1.log     # Worker 1
tail -f worker2.log     # Worker 2
tail -f web.log         # Web server
```

### Stop Everything
```bash
pkill -f "uvicorn app.main"
pkill -f "python3 -m app.queue"
pkill -f "serve.py"
docker-compose -f docker-compose.prod.yml down
```

## 📁 Project Structure

```
stichue/
├── app/
│   ├── api/              # REST endpoints
│   │   ├── health.py
│   │   ├── problems.py
│   │   ├── submissions.py
│   │   ├── languages.py
│   │   └── run.py
│   ├── models/           # Database models
│   │   ├── problem.py
│   │   └── submission.py
│   ├── services/         # Business logic
│   │   ├── problem_service.py
│   │   ├── submission_service.py
│   │   └── judge_service.py
│   ├── queue/            # Job queue
│   │   ├── worker.py
│   │   └── producer.py
│   ├── runner/           # Code execution
│   │   └── docker_runner.py
│   ├── db/               # Database
│   │   ├── base.py
│   │   └── session.py
│   ├── core/             # Configuration
│   │   ├── config.py
│   │   └── logging.py
│   └── main.py           # FastAPI app
├── index.html            # Web UI
├── serve.py              # Web server
├── docker-compose.prod.yml
├── requirements.txt
└── README.md
```

## 🎯 Workflow

1. **Create Problem**
   - Admin creates problem via API
   - Adds test cases (sample + hidden)

2. **User Submits Code**
   - User writes solution
   - Submits via web UI
   - API creates Submission record
   - Job pushed to Redis queue

3. **Worker Processes**
   - Worker pops job from queue
   - Executes code against test cases
   - Saves results to database

4. **User Gets Feedback**
   - Polls /submissions/{id}
   - Sees verdict (ACCEPTED/WRONG_ANSWER/etc)
   - Views sample test results

## 📊 Database Schema

```sql
-- Problems
problems (id, slug, title, description, difficulty, ...)

-- Test Cases
test_cases (id, problem_id, input, expected_output, is_sample, ...)

-- Submissions
submissions (id, problem_id, language, source_code, status, verdict, ...)

-- Results
submission_results (id, submission_id, test_case_id, verdict, stdout, ...)
```

## 🧪 Example

### Create Problem
```bash
curl -X POST http://localhost:8000/problems \
  -H "Content-Type: application/json" \
  -d '{
    "slug": "add",
    "title": "Add Two Numbers",
    "description": "Add two integers",
    "difficulty": "easy"
  }'
# Returns: {"id": 1, ...}
```

### Add Test Cases
```bash
curl -X POST http://localhost:8000/problems/1/test-cases \
  -H "Content-Type: application/json" \
  -d '[
    {"input": "2 3", "expected_output": "5", "is_sample": true}
  ]'
```

### Submit Code
```bash
curl -X POST http://localhost:8000/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 1,
    "language": "python",
    "code": "a, b = map(int, input().split())\nprint(a + b)"
  }'
# Returns: {"id": 1, "status": "QUEUED", ...}
```

### Check Result
```bash
curl http://localhost:8000/submissions/1
# Returns: {"id": 1, "status": "COMPLETED", "verdict": "ACCEPTED", ...}
```

## 🔧 Configuration

Edit `.env` for database and Redis URLs:
```bash
DATABASE_URL=postgresql://stichue:dev_password@localhost:5432/stichue
REDIS_URL=redis://localhost:6379
```

Edit `app/core/config.py` for execution limits:
```python
default_time_limit_ms = 2000      # 2 seconds
default_memory_limit_mb = 128     # 128 MB
max_code_size_bytes = 65536       # 64 KB
```

## 📈 Next Steps

- [ ] Add authentication (JWT tokens)
- [ ] Add leaderboards
- [ ] Add problem categories
- [ ] Add discussion forums
- [ ] Deploy to production
- [ ] Add monitoring
- [ ] Add analytics

## 🐛 Troubleshooting

**Q: Can't access http://localhost:3000**
```bash
ps aux | grep serve.py
# If not running:
nohup python3 serve.py > web.log 2>&1 &
```

**Q: API not responding**
```bash
curl http://localhost:8000/health
# If error, restart:
pkill -f "uvicorn app.main"
sleep 2
nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &
```

**Q: Database connection error**
```bash
docker-compose -f docker-compose.prod.yml ps
# If not running:
docker-compose -f docker-compose.prod.yml up -d
```

## 📝 License

Stichue - Online Judge System
Created: December 2024

## 🙏 Thank You

Your online judge is complete and ready to use!

**URLs:**
- Web UI: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

**Start here:** Read [START_HERE.md](START_HERE.md)

Happy coding! 🚀
