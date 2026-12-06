#!/bin/bash
# Start worker process

set -e

# Load environment
export $(cat .env | xargs)

# Start worker
python -m app.queue.worker
