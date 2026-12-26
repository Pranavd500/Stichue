# Stichue - Online Judge Platform

A full-stack online judge system for submitting and executing code in multiple programming languages.

---

## Quick Start

### Local Development

**Start everything:**
```bash
./start.sh
```

Then open: http://localhost:5000

**Stop everything:**
```bash
./stop.sh
```

**Manual start (if you prefer):**
See `LOCAL_DEVELOPMENT.md`

---

## Deploy to Cloud (Free)

### Option 1: Render.com (Recommended - Easiest)

1. Sign up: https://render.com/register (use GitHub)
2. Connect repo → "Deploy from GitHub"
3. Add PostgreSQL service
4. Add Redis service
5. Done! Your app is live at `https://stichue.onrender.com`

**Takes:** 20 minutes  
**Cost:** Free tier

See `DEPLOY_FREE.md` for detailed steps.

### Option 2: Oracle Cloud (Always Free - More Power)

- 2 vCPU, 1GB RAM, 20GB storage (always free)
- Never expires, no costs
- Runs forever

**Takes:** 45 minutes (need Docker)

See `DEPLOY_FREE.md` for details.

---

## Project Structure

```
stichue/
├── app/
│   ├── main.py                 # FastAPI app
│   ├── services/
│   │   ├── judge_service.py    # Verdict evaluation
│   │   └── problem_service.py  # Problem management
│   ├── routes/
│   │   └── problems.py         # API endpoints
│   ├── runner/
│   │   └── subprocess_runner.py # Code execution
│   └── queue/
│       └── worker.py           # Background jobs
├── index.html                  # Web UI (dark theme)
├── serve.py                    # Web server
├── docker-compose.prod.yml     # Docker services
├── Procfile                    # Cloud deployment
├── requirements.txt            # Python dependencies
├── start.sh                    # Start all services
├── stop.sh                     # Stop all services
├── LOCAL_DEVELOPMENT.md        # Local setup guide
└── DEPLOY_FREE.md              # Cloud deployment guide
```

---

## Features

✅ **Code Execution** - Python, JavaScript, Java, C++, C  
✅ **Verdict System** - ACCEPTED, WRONG_ANSWER, RUNTIME_ERROR, TIME_LIMIT_EXCEEDED  
✅ **Output Comparison** - Exact match checking  
✅ **Web UI** - Dark theme (GitHub-style), LeetCode-like layout  
✅ **Background Workers** - Queue-based job processing  
✅ **PostgreSQL** - Persistent storage  
✅ **Redis** - Caching & task queue  
✅ **API** - RESTful endpoints  
✅ **Free Deployment** - Render.com or Oracle Cloud  

---

## Technology Stack

- **Backend:** FastAPI (Python)
- **Database:** PostgreSQL
- **Cache:** Redis
- **Execution:** Subprocess isolation
- **Frontend:** HTML/CSS/JavaScript
- **Deployment:** Docker, Render.com, Oracle Cloud

---

## API Endpoints

### Create Problem
```bash
POST /problems
{
  "title": "Add Numbers",
  "description": "Add two numbers",
  "input_format": "Two integers",
  "output_format": "One integer",
  "examples": [{"input": "2 3", "output": "5"}],
  "time_limit_ms": 2000,
  "memory_limit_mb": 128
}
```

### Submit Code
```bash
POST /submissions
{
  "problem_id": 1,
  "code": "print(sum(map(int, input().split())))",
  "language": "python"
}
```

### Get Submission Status
```bash
GET /submissions/{submission_id}
```

### Get All Problems
```bash
GET /problems
```

---

## Environment Variables

```bash
DATABASE_URL=postgresql://user:password@localhost/stichue
REDIS_URL=redis://localhost:6379
DEFAULT_TIME_LIMIT_MS=2000
DEFAULT_MEMORY_LIMIT_MB=128
```

---

## Development

### Add a New Problem
1. Use API endpoint or web UI
2. Provide title, description, examples
3. Test with submissions

### Add a New Language
1. Update `subprocess_runner.py` to support it
2. Add execution command
3. Test with submissions

### View Logs
```bash
# API
tail -f api.log

# Worker 1
tail -f worker1.log

# Worker 2
tail -f worker2.log

# Docker
docker-compose -f docker-compose.prod.yml logs postgres
```

---

## Documentation

| File | Purpose |
|------|---------|
| `LOCAL_DEVELOPMENT.md` | How to run locally |
| `DEPLOY_FREE.md` | How to deploy to cloud (free) |
| `ARCHITECTURE.md` | System design & components |
| `DESIGN.md` | Detailed architecture |

---

## Troubleshooting

### "Port already in use"
```bash
pkill -f "port 8000"
```

### "Cannot connect to PostgreSQL"
```bash
docker-compose -f docker-compose.prod.yml ps
```

### "Module not found"
```bash
pip install -r requirements.txt
```

### "Worker keeps crashing"
```bash
tail -f worker1.log
```

See `LOCAL_DEVELOPMENT.md` for more troubleshooting.

---

## Deployment

### Free (Recommended)
- Render.com: 20 minutes
- Oracle Cloud: 45 minutes

See `DEPLOY_FREE.md` for step-by-step guide.

---

## Status

✅ **Phase 1:** Business logic (100%)  
✅ **Phase 2:** Execution infrastructure (100%)  
✅ **Phase 3:** API endpoints (100%)  
✅ **UI:** Dark theme redesign (100%)  
✅ **Code execution:** Working for all languages (100%)  
✅ **Verdict system:** Fixed (100%)  
✅ **Local deployment:** Working (100%)  
✅ **Cloud deployment:** Guides ready (100%)  

---

## Next Steps

1. **Local testing:** `./start.sh` → http://localhost:5000
2. **Submit problems:** Test the UI
3. **Deploy to cloud:** Follow `DEPLOY_FREE.md`
4. **Share URL:** Your app is now public!

---

## License

MIT

---

## Support

Check the documentation:
- `LOCAL_DEVELOPMENT.md` - Setup & troubleshooting
- `DEPLOY_FREE.md` - Cloud deployment
- `ARCHITECTURE.md` - System design

---

**Ready to get started? Run `./start.sh`! 🚀**
