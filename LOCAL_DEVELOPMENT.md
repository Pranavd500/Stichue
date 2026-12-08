# Local Development Guide

This guide explains how to start and stop Stichue on your local machine.

## Prerequisites

Make sure you have installed:
- Python 3.10+
- Docker & Docker Compose
- Git

Verify:
```bash
python3 --version
docker --version
docker-compose --version
```

---

## Starting the Project Locally

### Step 1: Navigate to Project Directory

```bash
cd /Users/pranav/Documents/stichue
```

### Step 2: Start Docker Containers (PostgreSQL + Redis)

```bash
docker-compose -f docker-compose.prod.yml up -d
```

This starts:
- PostgreSQL database on `localhost:5432`
- Redis cache on `localhost:6379`

**Wait for containers to be healthy** (10-15 seconds):
```bash
docker-compose -f docker-compose.prod.yml ps
```

Look for `Status: Up (healthy)` for both services.

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages like FastAPI, SQLAlchemy, Redis client, etc.

### Step 4: Start the API Server

Open a new terminal and run:

```bash
cd /Users/pranav/Documents/stichue
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

The API is now running at `http://localhost:8000`

### Step 5: Start Queue Workers (in a new terminal)

Open another new terminal and run:

```bash
cd /Users/pranav/Documents/stichue
python -m app.queue
```

You should see:
```
Starting queue worker...
Connected to Redis
Waiting for messages...
```

You can start multiple workers:
```bash
# Terminal 3
python -m app.queue

# Terminal 4
python -m app.queue
```

### Step 6: Start Web UI Server (in a new terminal)

Open another new terminal and run:

```bash
cd /Users/pranav/Documents/stichue
python serve.py
```

You should see:
```
Starting web server...
Server running at http://localhost:5000
```

### Step 7: Access the Application

Open your browser and go to:

**Web UI:** http://localhost:5000

You should see the Stichue online judge with:
- Problem list on the left
- Code editor on the right
- Submit button to run your code

---

## Quick Start (All at Once)

If you want to start everything in one go, use this script:

```bash
#!/bin/bash
cd /Users/pranav/Documents/stichue

# Start Docker
echo "Starting Docker containers..."
docker-compose -f docker-compose.prod.yml up -d

# Wait for health check
echo "Waiting for services to be healthy..."
sleep 5

# Start API in background
echo "Starting API server..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &

# Start workers in background
echo "Starting queue workers..."
nohup python -m app.queue > worker1.log 2>&1 &
nohup python -m app.queue > worker2.log 2>&1 &

# Start web server
echo "Starting web UI server..."
python serve.py
```

Save this as `start.sh`:
```bash
chmod +x start.sh
./start.sh
```

---

## Stopping the Project

### Stop Web UI Server

If running in terminal, press `Ctrl+C`

### Stop Queue Workers

```bash
pkill -f "app.queue"
```

Verify they're stopped:
```bash
ps aux | grep app.queue
```

Should show no results.

### Stop API Server

```bash
pkill -f "uvicorn app.main"
```

Verify:
```bash
ps aux | grep uvicorn
```

Should show no results.

### Stop Docker Containers

```bash
cd /Users/pranav/Documents/stichue
docker-compose -f docker-compose.prod.yml down
```

This stops and removes:
- PostgreSQL container
- Redis container
- Docker network

Verify:
```bash
docker ps
```

Should show no containers running.

---

## Complete Stop Script

Save this as `stop.sh`:

```bash
#!/bin/bash
echo "Stopping queue workers..."
pkill -f "app.queue"

echo "Stopping API server..."
pkill -f "uvicorn app.main"

echo "Stopping Docker containers..."
cd /Users/pranav/Documents/stichue
docker-compose -f docker-compose.prod.yml down

echo "Done! All services stopped."
```

Then run:
```bash
chmod +x stop.sh
./stop.sh
```

---

## Terminal Layout

Here's the recommended terminal setup:

```
Terminal 1: Docker + PostgreSQL + Redis
$ docker-compose -f docker-compose.prod.yml up -d

Terminal 2: API Server (Uvicorn)
$ uvicorn app.main:app --host 0.0.0.0 --port 8000

Terminal 3: Queue Worker 1
$ python -m app.queue

Terminal 4: Queue Worker 2
$ python -m app.queue

Terminal 5: Web UI Server
$ python serve.py
```

Then open: http://localhost:5000

---

## Check Service Status

### Check if Docker is running:
```bash
docker-compose -f docker-compose.prod.yml ps
```

### Check if API is running:
```bash
curl http://localhost:8000/health
```

### Check if Web UI is running:
```bash
curl http://localhost:5000
```

### Check if workers are running:
```bash
ps aux | grep app.queue
```

---

## View Logs

### Docker logs:
```bash
docker-compose -f docker-compose.prod.yml logs postgres
docker-compose -f docker-compose.prod.yml logs redis
```

### API logs:
```bash
tail -f api.log
```

### Worker logs:
```bash
tail -f worker1.log
tail -f worker2.log
```

### Web server logs:
Console output where you ran `python serve.py`

---

## Environment Variables

The app reads from `.env`:

```bash
DATABASE_URL=postgresql://stichue:dev_password@localhost:5432/stichue
REDIS_URL=redis://localhost:6379
```

This is already configured for local development.

---

## Troubleshooting

### "Port 8000 already in use"
Something else is using port 8000. Either:
- Kill the process: `pkill -f "port 8000"`
- Or use a different port: `uvicorn app.main:app --port 8001`

### "Cannot connect to PostgreSQL"
Make sure Docker is running:
```bash
docker-compose -f docker-compose.prod.yml ps
```

If not running, start it:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

### "Cannot connect to Redis"
Same as above - check Docker containers are running.

### "Module not found" error
Make sure you installed dependencies:
```bash
pip install -r requirements.txt
```

### Worker keeps crashing
Check the logs:
```bash
tail -f worker1.log
```

Look for the error message.

---

## Development Workflow

1. **Start services:**
   ```bash
   ./start.sh
   ```

2. **Open web UI:**
   - Browser: http://localhost:5000

3. **Make code changes**
   - Edit Python files
   - API auto-reloads (Uvicorn with --reload)

4. **Test your changes:**
   - Submit problems on web UI
   - Check worker logs for execution

5. **Stop services:**
   ```bash
   ./stop.sh
   ```

---

## Production vs Local

| Aspect | Local | Production |
|--------|-------|------------|
| **Host** | localhost | Render.com |
| **Database** | Local PostgreSQL | Render PostgreSQL |
| **Redis** | Local Redis | Render Redis |
| **UI** | http://localhost:5000 | https://stichue.onrender.com |
| **Cost** | Free | Free (Render free tier) |
| **Data** | Deleted when Docker stops | Persistent |

---

## Next Steps

1. Start the project locally: `./start.sh`
2. Test on http://localhost:5000
3. Submit some problems
4. Check worker logs
5. When ready to deploy: Push to GitHub → Deploy to Render
6. Stop local services: `./stop.sh`

Enjoy developing Stichue! 🚀
