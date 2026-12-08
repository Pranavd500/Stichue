#!/bin/bash

echo "Starting Stichue..."
cd /Users/pranav/Documents/stichue

# Start Docker
echo "1/4: Starting Docker containers (PostgreSQL + Redis)..."
docker-compose -f docker-compose.prod.yml up -d

# Wait for health check
echo "2/4: Waiting for services to be healthy..."
sleep 5

# Start API in background
echo "3/4: Starting API server on port 8000..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > api.log 2>&1 &
API_PID=$!
echo "API started with PID: $API_PID"

# Start workers in background
echo "4/4: Starting queue workers..."
nohup python -m app.queue > worker1.log 2>&1 &
WORKER1_PID=$!
echo "Worker 1 started with PID: $WORKER1_PID"

nohup python -m app.queue > worker2.log 2>&1 &
WORKER2_PID=$!
echo "Worker 2 started with PID: $WORKER2_PID"

# Give services time to start
sleep 2

# Start web server
echo ""
echo "========================================"
echo "✅ All services started!"
echo "========================================"
echo ""
echo "Web UI:  http://localhost:5000"
echo "API:     http://localhost:8000"
echo "Database: localhost:5432"
echo "Redis:    localhost:6379"
echo ""
echo "Starting web server on port 5000..."
echo ""
python serve.py
