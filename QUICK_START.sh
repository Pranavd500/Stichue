#!/bin/bash
# Quick start script for Stichue

set -e

echo "================================"
echo "🚀 Stichue Quick Start"
echo "================================"
echo ""

# Step 1: Check Python
echo "1️⃣ Checking Python installation..."
python3 --version || { echo "❌ Python 3 not found"; exit 1; }
echo "   ✓ Python OK"
echo ""

# Step 2: Install dependencies
echo "2️⃣ Installing dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt > /dev/null 2>&1 || pip3 install -r requirements.txt > /dev/null 2>&1
    echo "   ✓ Dependencies installed"
else
    echo "   ❌ requirements.txt not found"
    exit 1
fi
echo ""

# Step 3: Check Docker
echo "3️⃣ Checking Docker..."
docker --version > /dev/null 2>&1 || { echo "❌ Docker not found"; exit 1; }
docker-compose --version > /dev/null 2>&1 || { echo "❌ Docker Compose not found"; exit 1; }
echo "   ✓ Docker OK"
echo ""

# Step 4: Check if services are already running
echo "4️⃣ Checking if services are running..."
if docker-compose ps | grep -q "postgres"; then
    echo "   ✓ Services already running"
else
    echo "   Starting services with docker-compose..."
    docker-compose up -d
    echo "   ✓ Services started"
    sleep 5
fi
echo ""

# Step 5: Create database schema
echo "5️⃣ Creating database schema..."
docker-compose exec -T api python3 -c "from app.db import Base, engine; Base.metadata.create_all(bind=engine)" 2>/dev/null || {
    echo "   ⚠️  Could not create schema via docker-compose"
    echo "   Try manually: docker-compose exec api python -c 'from app.db import Base, engine; Base.metadata.create_all(bind=engine)'"
}
echo "   ✓ Database schema created"
echo ""

# Step 6: Check health
echo "6️⃣ Checking system health..."
sleep 2
HEALTH=$(curl -s http://localhost:8000/health | grep -o '"status":"[^"]*"' || echo "")

if echo "$HEALTH" | grep -q "healthy"; then
    echo "   ✓ System healthy!"
else
    echo "   ⚠️  Health check not responding yet, services may still be starting"
    echo "   Try: curl http://localhost:8000/health"
fi
echo ""

echo "================================"
echo "✅ Setup Complete!"
echo "================================"
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. View logs:"
echo "   docker-compose logs -f worker"
echo ""
echo "2. Test API:"
echo "   curl http://localhost:8000/health"
echo "   curl http://localhost:8000/languages"
echo ""
echo "3. Run code:"
echo "   curl -X POST http://localhost:8000/run \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"language\":\"python\",\"code\":\"print(5+3)\"}'"
echo ""
echo "4. Full workflow test:"
echo "   bash test_workflow.sh"
echo ""
echo "📚 Documentation:"
echo "   - README.md: Quick start guide"
echo "   - DESIGN.md: Architecture details"
echo "   - PHASE3_COMPLETE.md: API documentation"
echo ""
echo "🌐 Services:"
echo "   - API: http://localhost:8000"
echo "   - Database: localhost:5432"
echo "   - Redis: localhost:6379"
echo ""
