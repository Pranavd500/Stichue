#!/bin/bash
# Cleanup dangling Docker containers and images

set -e

echo "Cleaning up Docker resources..."

# Remove stopped containers
docker container prune -f --filter "label=stichue=runner"

# Remove dangling images
docker image prune -f

echo "Cleanup complete!"
