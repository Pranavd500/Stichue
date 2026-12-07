# Stichue - Code Execution Sandbox & Judge System

A secure, scalable code execution sandbox with an integrated online judge. Execute untrusted code in isolated Docker containers and evaluate solutions against test cases.

## Features

- 🚀 **Multi-language support**: Python 3.11, Node.js 20, C++ (GCC 13)
- 🔒 **Secure isolation**: Network-isolated containers with strict resource limits
- ⚡ **Async processing**: Queue-based architecture for scalability
- 📊 **Judge system**: Evaluate solutions against test cases (public + hidden)
- 📈 **Observability**: Structured logging, metrics, and health checks

## Architecture

```
API Server (FastAPI)
    ├── Sync execution (/run)
    ├── Problem management (/problems)
    └── Async submissions (/submissions)
        ↓
    Redis Queue
        ↓
    Worker Pool
        ↓
    Docker Runner
        ↓
    PostgreSQL Database
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+

### Setup

```bash
# Clone repository
git clone <repo>
cd stichue

# Copy environment
cp .env.example .env

# Start services
docker-compose up

# In another terminal, create database tables
docker-compose exec api python -c "from app.db import Base, engine; Base.metadata.create_all(bind=engine)"

# Seed sample problems (optional)
docker-compose exec api python scripts/seed_problems.py
```

### Test

```bash
# Run tests
docker-compose exec api pytest

# Test /run endpoint
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "language": "python",
    "code": "print(\"Hello, Stichue!\")",
    "stdin": ""
  }'

# Check health
curl http://localhost:8000/health

# List languages
curl http://localhost:8000/languages
```

## API Endpoints

### Execution
- `POST /run` - Synchronous code execution
- `GET /languages` - List supported languages
- `GET /health` - Health check

### Problems
- `POST /problems` - Create problem (admin)
- `GET /problems` - List problems
- `GET /problems/{id}` - Get problem details
- `POST /problems/{id}/test-cases` - Add test cases

### Submissions
- `POST /submissions` - Submit solution (async, 202)
- `GET /submissions/{id}` - Get submission status
- `GET /submissions` - List submissions

## Project Structure

```
stichue/
├── app/
│   ├── api/              # FastAPI endpoints
│   ├── core/             # Configuration, logging, exceptions
│   ├── db/               # Database session, base
│   ├── models/           # SQLAlchemy ORM models
│   ├── queue/            # Redis queue, producer, worker
│   ├── runner/           # Code execution runners
│   ├── schemas/          # Pydantic request/response schemas
│   ├── services/         # Business logic
│   └── main.py           # FastAPI app factory
├── runner_images/        # Docker images for each language
├── tests/                # Test suite
├── scripts/              # Utility scripts
├── docker-compose.yml    # Local development
├── Dockerfile            # API server image
├── Dockerfile.worker     # Worker image
├── requirements.txt      # Python dependencies
└── DESIGN.md            # Detailed architecture (HLD/LLD)
```

## Security Considerations

⚠️ **Important**: This implementation uses Docker for isolation, which shares the host kernel. This is NOT suitable for running untrusted code from the public internet without additional hardening.

For production:
- Use gVisor or Firecracker for VM-level isolation
- Implement authentication and rate limiting
- Run API and workers in separate network zones
- Use TLS for all external traffic
- Configure seccomp profiles and AppArmor/SELinux

See [DESIGN.md](DESIGN.md) for detailed security hardening checklist.

## Configuration

Environment variables (see `.env.example`):

```bash
DEBUG=False
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
DEFAULT_TIME_LIMIT_MS=2000
DEFAULT_MEMORY_LIMIT_MB=128
MAX_CODE_SIZE_BYTES=65536
RATE_LIMIT_REQUESTS_PER_MINUTE=5
```

## Development

### Add a dependency
```bash
pip install <package>
pip freeze > requirements.txt
```

### Run migrations
```bash
# TODO: Set up Alembic for database migrations
```

### Worker logs
```bash
docker-compose logs -f worker
```

## Deployment

Kubernetes-ready. See [DESIGN.md](DESIGN.md) for production architecture.

## License

MIT
