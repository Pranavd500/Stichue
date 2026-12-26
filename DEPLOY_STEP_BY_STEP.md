# Deploy Stichue Online - Complete Step-by-Step Guide

This guide will walk you through deploying your complete Stichue project online using **Render.com** (completely free tier).

**Total time:** 30 minutes  
**Cost:** $0 (free tier)  
**Result:** Your app accessible at `https://stichue.onrender.com`

---

## What is Render.com?

Render.com is a cloud platform that:
- Runs your app (web server)
- Runs background jobs (workers)
- Hosts your database (PostgreSQL)
- Hosts your cache (Redis)
- Provides SSL/HTTPS automatically
- All for FREE on the free tier

---

## Step 1: Create GitHub Account (2 minutes)

If you already have a GitHub account, skip this.

1. Go to: https://github.com/signup
2. Enter username: `pranavd500` (or your choice)
3. Enter email: your email
4. Create password
5. Click "Create account"
6. Verify your email (check inbox)

---

## Step 2: Verify Your Code is on GitHub (1 minute)

Your code should already be pushed. Let's verify:

```bash
cd /Users/pranav/Documents/stichue
git log --oneline -1
```

You should see: `Add quick reference README`

Check on GitHub: https://github.com/Pranavd500/Stichue

If it shows your files, you're good! ✅

---

## Step 3: Create Render.com Account (3 minutes)

1. Go to: https://render.com
2. Click "Get Started" or "Sign Up"
3. Click "Sign up with GitHub"
4. Click "Authorize render"
5. Done! You're logged in.

---

## Step 4: Create Your Web Service (5 minutes)

This runs your FastAPI backend.

1. Go to: https://dashboard.render.com
2. Click "New +" button
3. Select "Web Service"
4. Choose your repository: `Stichue`
5. Set the following:

```
Name:                stichue-api
Environment:         Python 3
Region:              Oregon (or closest to you)
Branch:              main
Build Command:       pip install -r requirements.txt
Start Command:       uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

6. Scroll down
7. Click "Create Web Service"
8. Wait for deployment (shows building... then deploying...)

**This takes 2-3 minutes.** You should see: "Your service is live"

---

## Step 5: Create PostgreSQL Database (3 minutes)

This stores your problems and submissions.

1. Go back to: https://dashboard.render.com
2. Click "New +" button again
3. Select "PostgreSQL"
4. Set the following:

```
Name:                stichue-db
Database:            stichue
User:                stichue
Region:              Same as web service
Plan:                Free
```

5. Click "Create Database"
6. Wait for creation (shows provisioning...)

**This takes 1-2 minutes.** You should see: "Available"

---

## Step 6: Create Redis Cache (2 minutes)

This runs your job queue for code execution.

1. Go back to: https://dashboard.render.com
2. Click "New +" button again
3. Select "Redis"
4. Set the following:

```
Name:                stichue-redis
Region:              Same as web service
Plan:                Free
```

5. Click "Create Redis"
6. Wait for creation

**This takes 1-2 minutes.** You should see: "Available"

---

## Step 7: Connect Services (5 minutes)

Now we need to tell the web service where the database and Redis are.

### Get Database Connection String

1. Click on "stichue-db" (PostgreSQL)
2. Find: "External Database URL"
3. Copy the entire URL (looks like: `postgresql://user:pass@host:5432/stichue`)

### Get Redis Connection String

1. Click on "stichue-redis" (Redis)
2. Find: "Redis URL"
3. Copy the entire URL (looks like: `redis://user:pass@host:10234`)

### Add to Web Service

1. Click on "stichue-api" (web service)
2. Go to "Environment"
3. Click "Add Environment Variable"

Add these variables:

```
DATABASE_URL = [paste the PostgreSQL URL from step 1]
REDIS_URL = [paste the Redis URL from step 2]
```

4. Click "Save"

The web service will **automatically redeploy** with the new variables.

Wait 2-3 minutes for redeploy to complete.

---

## Step 8: Create Background Worker Service (3 minutes)

This runs the code execution jobs (Python, JavaScript, Java, C++, C).

1. Go back to: https://dashboard.render.com
2. Click "New +" button
3. Select "Background Worker"
4. Choose your repository: `Stichue`
5. Set the following:

```
Name:                stichue-worker
Environment:         Python 3
Region:              Same as web service
Branch:              main
Build Command:       pip install -r requirements.txt
Start Command:       python -m app.queue
```

6. Scroll down
7. Click "Create Background Worker"

---

## Step 9: Add Environment Variables to Worker (2 minutes)

The worker also needs database and Redis URLs.

1. Click on "stichue-worker"
2. Go to "Environment"
3. Click "Add Environment Variable"

Add the SAME variables:

```
DATABASE_URL = [same PostgreSQL URL]
REDIS_URL = [same Redis URL]
```

4. Click "Save"

Worker will start automatically.

---

## Step 10: Verify Everything is Running (5 minutes)

Go to: https://dashboard.render.com

You should see 4 services, all with green checkmarks:

```
✅ stichue-api      (Web - Green)
✅ stichue-db       (Database - Green)
✅ stichue-redis    (Cache - Green)
✅ stichue-worker   (Worker - Green)
```

If any are red or yellow, click on it and check the logs:
- Click service
- Scroll to "Logs"
- Look for error messages

---

## Step 11: Get Your Public URL (1 minute)

1. Click on "stichue-api" service
2. Find the URL at the top (looks like: `https://stichue-api-xxxx.onrender.com`)
3. Copy it

---

## Step 12: Test Your App (5 minutes)

### Test the API

Open in browser:
```
https://your-url.onrender.com/health
```

You should see:
```
{"status": "ok"}
```

### Test the Web UI

If you set up the web server endpoint, it should be accessible.

However, **you need to access the web UI directly.**

Go to: https://github.com/Pranavd500/Stichue/blob/main/index.html

You can:
- Download the HTML file and open in browser
- Or deploy it to a CDN
- Or serve it from the same API

**For now, let's test the API is working:**

```bash
# Test creating a problem
curl -X POST https://your-url.onrender.com/problems \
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

You should get a response with a problem_id.

---

## Step 13: Deploy Web UI (Optional but Recommended)

You have several options:

### Option A: Serve from Same API (Easiest)

The API can serve the HTML file. You need to:

1. Add a route in `app/main.py`:

```python
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory=".", html=True), name="static")
```

2. Push to GitHub:

```bash
git add app/main.py
git commit -m "Add static file serving"
git push
```

3. Render automatically redeploys!

Then access at: `https://your-url.onrender.com`

### Option B: Use Vercel (Free)

Vercel hosts static files for free.

1. Connect GitHub to Vercel
2. Upload `index.html`
3. Vercel gives you a URL
4. Update index.html to point API to Render URL

### Option C: Keep Locally

Access the web UI locally:
```bash
./start.sh
# Open http://localhost:5000
```

---

## Step 14: Test Code Submission

Once web UI is deployed:

1. Create a problem through API or UI
2. Submit code (Python, JavaScript, Java, C++, C)
3. Worker processes it
4. You get verdict (ACCEPTED, WRONG_ANSWER, etc.)

---

## Troubleshooting

### Services show Red or Yellow

Click the service → Click "Logs" → Look for error message

**Common issues:**

**"Connection refused"**
- Make sure database and redis URLs are set
- Check they're in the environment variables

**"ModuleNotFoundError"**
- requirements.txt is missing dependencies
- Check if python-multipart is in requirements.txt

**"Cannot connect to database"**
- Database URL is wrong
- Try again with correct URL from service details

### Worker keeps crashing

1. Click "stichue-worker"
2. Click "Logs"
3. Look for error
4. Fix in code
5. Push to GitHub
6. Render auto-redeploys

### Web service won't start

1. Click "stichue-api"
2. Click "Logs"
3. Look for error
4. Common: port not set, DATABASE_URL missing

---

## Success Checklist

- [ ] GitHub account created
- [ ] Code pushed to GitHub
- [ ] Render account created
- [ ] Web service created (stichue-api)
- [ ] PostgreSQL created (stichue-db)
- [ ] Redis created (stichue-redis)
- [ ] Environment variables added to web service
- [ ] Background worker created (stichue-worker)
- [ ] Environment variables added to worker
- [ ] All 4 services show green checkmarks
- [ ] API health check works (`/health`)
- [ ] Web UI deployed (optional)
- [ ] Can create problems via API
- [ ] Can submit code via API
- [ ] Worker processes submissions
- [ ] Get verdicts back

---

## Your App is Live! 🚀

Once everything is green:

1. **API URL:** `https://stichue-api-xxxx.onrender.com`
2. **Web UI:** `https://stichue-api-xxxx.onrender.com` (if deployed)
3. **Share with others:** Send them the URL!

---

## What Happens Next

### Auto-Updates

Every time you push to GitHub:
```bash
git add .
git commit -m "My changes"
git push
```

Render **automatically redeploys** your app in 2-3 minutes!

### Monitoring

Check your app anytime at: https://dashboard.render.com

See:
- Real-time logs
- CPU/Memory usage
- Uptime
- Recent deploys

### Scaling Up

If you outgrow free tier:
- Upgrade to paid plans
- Add more workers
- Increase database size
- No code changes needed!

---

## Still Need Help?

**Check logs:**
```
Click service → Click "Logs" → Read error message
```

**Common mistakes:**
1. Environment variables not set
2. Wrong database URL
3. Missing Procfile
4. requirements.txt missing dependencies

**All files are configured correctly - just follow the steps!**

---

## Next: Custom Domain (Optional)

Want `https://stichue.dev` instead of `https://stichue-api-xxxx.onrender.com`?

1. Buy domain: namecheap.com ($5-15/year)
2. In Render dashboard:
   - Click service
   - Click "Settings"
   - Add custom domain
   - Update DNS at registrar
   - Wait 24 hours

---

## Done! 🎉

Your Stichue online judge is now live on the internet!

Go to: https://dashboard.render.com

Enjoy!
