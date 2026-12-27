# Manual Deployment - Skip Railway AI

Railway AI is taking too long. Let's deploy manually in 10 minutes!

---

## Current Status

✅ API running on Render: https://stichue-1.onrender.com
✅ PostgreSQL on Render
✅ Redis on UpStash
⏳ Worker: NOT deployed yet

---

## Option 1: Run Worker Locally (Fastest - 2 minutes)

Your local laptop runs the worker while API runs on cloud.

### Step 1: Make Sure UpStash Redis URL is Set

Check you added REDIS_URL to Render environment:

1. Go to: https://dashboard.render.com
2. Click "stichue-api"
3. Click "Environment"
4. Verify you see: `REDIS_URL = redis://default:...@...`

If NOT set, add it now!

### Step 2: Get Your Database URL from Render

1. Go to: https://dashboard.render.com
2. Click "stichue-api"
3. Click "Environment"
4. Copy: `DATABASE_URL` (looks like `postgresql://...`)

### Step 3: Create .env File Locally

```bash
cd /Users/pranav/Documents/stichue
cat > .env << 'EOF'
DATABASE_URL=postgresql://stichue:xxxx@hostname:5432/stichue
REDIS_URL=redis://default:xxxx@hostname:6379
EOF
```

Replace xxxx with actual values from Render/UpStash!

### Step 4: Run Worker Locally

```bash
cd /Users/pranav/Documents/stichue
./start.sh
```

This runs:
- API locally (port 8000)
- 2 workers (process submissions)
- Web UI (port 5000)

✅ **Done!** Workers are running!

---

## Option 2: Deploy Worker to Railway Manually (10 minutes)

If you want worker in cloud:

### Step 1: Create Railway Account

Go to: https://railway.app
Sign up with GitHub

### Step 2: Create New Project

1. Click "New Project"
2. Click "Deploy from GitHub repo"
3. Select: "Pranavd500/Stichue"
4. Click "Deploy"

### Step 3: Add Environment Variables

1. Click your project
2. Click "Variables"
3. Add:
   - `DATABASE_URL` = [from Render]
   - `REDIS_URL` = [from UpStash]
4. Save

### Step 4: Deploy Worker Service

1. Click "New" → "Background Worker"
2. Fill in:
   ```
   Name: stichue-worker
   Start Command: python -m app.queue
   ```
3. Click "Deploy"

✅ **Done!** Worker is in cloud!

### Step 5: Check Logs

1. Click "stichue-worker"
2. Click "Logs"
3. Should see: "Worker started" or similar

---

## Which Option to Choose?

### Option A: Local Worker (Fastest)
- ✅ Works immediately (2 minutes)
- ✅ Free (runs on your laptop)
- ✅ Perfect for testing
- ❌ Only works while your laptop is on
- ❌ Not 24/7

**Best for: Testing and learning**

### Option B: Railway Worker (Cloud)
- ✅ Runs 24/7
- ✅ Professional setup
- ✅ No laptop needed
- ❌ Costs $5-10/month
- ❌ Takes longer setup

**Best for: Production**

---

## My Recommendation

**Start with Option A (Local):**

1. Run `./start.sh` on your laptop
2. Test that submissions work
3. See if everything functions
4. Then decide if you want cloud worker (Option B)

---

## Testing the Worker

After deploying (either option):

### Test 1: Create a Problem

```bash
curl -X POST https://stichue-1.onrender.com/problems \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Add Numbers",
    "description": "Add two numbers",
    "input_format": "Two integers",
    "output_format": "One integer",
    "examples": [{"input": "2 3", "output": "5"}],
    "time_limit_ms": 2000,
    "memory_limit_mb": 128
  }'
```

### Test 2: Submit Code

```bash
curl -X POST https://stichue-1.onrender.com/submissions \
  -H "Content-Type: application/json" \
  -d '{
    "problem_id": 1,
    "code": "print(sum(map(int, input().split())))",
    "language": "python"
  }'
```

### Test 3: Check Status

```bash
curl https://stichue-1.onrender.com/submissions/1
```

You should see: `"verdict": "ACCEPTED"` ✅

---

## Troubleshooting

### "Worker won't start"

Check logs:
1. If local: Look at terminal output
2. If Railway: Click "Logs" tab

Look for error message.

### "Jobs not processing"

Make sure:
- ✅ REDIS_URL is set in Render
- ✅ DATABASE_URL is set
- ✅ Worker can connect to Redis
- ✅ Worker can connect to database

### "Still not working"

Tell me:
1. Which option you chose (local or Railway)
2. What error you see
3. I'll help!

---

## Cancel Railway AI

Since Railway AI is slow:

1. Go back to Railway AI chat
2. Click "Cancel" or close the chat
3. Use manual deployment above instead

Much faster! 🚀

---

## Summary

| Option | Time | Cost | Setup |
|--------|------|------|-------|
| **Local Worker** | 2 min | $0 | Easy |
| **Railway Worker** | 10 min | $5-10/mo | Medium |

**Recommended:** Start with local! 👇

---

## Action: Do This Now

```bash
cd /Users/pranav/Documents/stichue

# Create .env with your URLs
cat > .env << 'EOF'
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
EOF

# Run the app
./start.sh
```

Done! Workers running! 🎉

---

## What Happens

```
Terminal output:
  Starting web server on port 5000
  Starting API on port 8000
  Starting worker 1
  Starting worker 2
  Ready to process submissions!
```

---

## Then Test

1. Open: http://localhost:5000 (web UI)
2. Create a problem
3. Submit code
4. Watch worker process it
5. Get verdict!

✅ Full end-to-end working!

---

**Stop waiting for Railway AI. Deploy now!** 🚀
