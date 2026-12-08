#!/bin/bash

echo "Stopping Stichue..."
echo ""

# Stop queue workers
echo "1/3: Stopping queue workers..."
pkill -f "app.queue"
sleep 1

# Stop API server
echo "2/3: Stopping API server..."
pkill -f "uvicorn app.main"
sleep 1

# Stop Docker containers
echo "3/3: Stopping Docker containers..."
cd /Users/pranav/Documents/stichue
docker-compose -f docker-compose.prod.yml down

echo ""
echo "========================================"
echo "✅ All services stopped!"
echo "========================================"
echo ""
echo "Verify with:"
echo "  ps aux | grep app.queue      (should be empty)"
echo "  ps aux | grep uvicorn        (should be empty)"
echo "  docker ps                    (should be empty)"
echo ""
