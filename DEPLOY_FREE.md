# Deploy Stichue for FREE

## Free Deployment Options Comparison

| Platform | Cost | Time | Difficulty | Limits |
|----------|------|------|------------|--------|
| **Render.com** | Free tier | 15 min | Very Easy | 1 free web, database restarts daily |
| **Railway.app** | Free trial | 10 min | Very Easy | $5 free credits (expires in 30 days) |
| **Oracle Cloud** | Always Free | 20 min | Medium | 2 vCPU, 1GB RAM, 20GB storage (always free) |
| **Fly.io** | Free tier | 20 min | Easy | 3 shared CPU VMs, limited bandwidth |
| **Heroku** | Stopped | Was free | N/A | No longer free |

---

## BEST FOR YOU: Render.com (Easiest Free)

Render.com has the simplest free tier. Perfect for Stichue.

### Limitations:
- PostgreSQL restarts every 24 hours (data saved, service stops)
- Free web service spins down after 15 minutes of inactivity
- Rebuilds when you push to GitHub

Perfect for a demo/learning project!

### Steps:

#### 1. Push to GitHub (1 minute)

```bash
cd /Users/pranav/Documents/stichue
git add .
git commit -m "Ready for Render deployment"
git push origin main
```

#### 2. Create Render Account (2 minutes)

Go to: https://render.com/register

Sign up with GitHub (easiest)

#### 3. Create Web Service (5 minutes)

1. Go to Dashboard
2. Click "New +" → "Web Service"
3. Select your "stichue" GitHub repo
4. Set environment:
   - **Name:** stichue
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

5. Click "Create Web Service"
6. Wait for deployment (2-5 minutes)

#### 4. Add PostgreSQL (3 minutes)

1. Go to Dashboard
2. Click "New +" → "PostgreSQL"
3. Set:
   - **Name:** stichue-db
   - **Database:** stichue
   - **User:** stichue
   - **Region:** Choose closest to you
   - **Plan:** Free

4. Click "Create Database"

#### 5. Add Redis (3 minutes)

1. Go to Dashboard
2. Click "New +" → "Redis"
3. Set:
   - **Name:** stichue-redis
   - **Region:** Same as PostgreSQL
   - **Plan:** Free

4. Click "Create Redis"

#### 6. Connect Services (3 minutes)

1. Go to your **web service**
2. Click "Environment"
3. Add environment variables:
   - `DATABASE_URL`: Copy from PostgreSQL service details
   - `REDIS_URL`: Copy from Redis service details

4. Click "Save"
5. Service redeploys automatically

#### 7. Add Background Worker (2 minutes)

1. Go to Dashboard
2. Click "New +" → "Background Worker"
3. Connect your GitHub repo
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python -m app.queue`

5. Click "Create Background Worker"
6. Add same environment variables as web service

#### 8. Done! 

Your app is live at: `https://stichue.onrender.com` (or similar)

---

## Alternative: Oracle Cloud (Always Free - More Power)

Oracle Cloud has a generous **always-free tier** that never expires.

**Includes:**
- 2 vCPU, 1GB RAM
- 20GB storage
- PostgreSQL database
- Runs forever (no costs ever!)

**But:** More complex setup (need to use Docker)

### Quick Steps:

1. Sign up: https://www.oracle.com/cloud/free/
2. Create VM instance
3. Install Docker
4. Push Docker image
5. Set up Nginx reverse proxy
6. Configure domain

Takes ~45 minutes but totally free forever.

**See:** Oracle Cloud documentation for details

---

## Alternative: Fly.io (Free Tier)

Fly.io gives you:
- 3 shared CPU VMs (free)
- PostgreSQL support
- Global edge network

### Quick Steps:

1. Sign up: https://fly.io
2. Install `flyctl` CLI
3. Run: `fly launch` (auto-detects Python)
4. Add database: `fly postgres create`
5. Deploy: `fly deploy`

Faster than Oracle, but VM specs are shared CPU.

---

## Comparison: Which to Choose?

### Choose **Render.com** if:
- You want the easiest setup
- Happy with free tier limitations
- OK with database restarting daily
- Perfect for demo/learning

### Choose **Oracle Cloud** if:
- You want truly free forever
- Can spend 45 minutes on setup
- Need more power (2vCPU, 1GB RAM)
- Happy learning Docker

### Choose **Fly.io** if:
- You want global edge network
- Need moderate performance
- Fast deployment

---

## Total Cost Comparison

| Platform | Cost |
|----------|------|
| Render.com | $0 (free tier) |
| Oracle Cloud | $0 (always free) |
| Fly.io | $0 (free tier) |
| Railway.app | $5-20/month after trial |
| DigitalOcean | $6+/month |

---

## Recommended Path Forward

### For Learning/Demo:
1. Use **Render.com** (easiest, free)
2. Deploy in 20 minutes
3. Test your app
4. Share the URL

### For Production/Always-On:
1. Use **Oracle Cloud** (always free)
2. Setup takes 45 minutes
3. Runs forever, no cost
4. Can scale up later

---

## Next Steps

**Choose one:**

A. **Easy & Free (Render.com)**
   - Follow steps above
   - 20 minutes to live
   - Database resets daily

B. **Free Forever (Oracle Cloud)**
   - More complex
   - 45 minutes setup
   - Never pay

C. **Keep Local**
   - Already working
   - No deployment
   - Only accessible locally

Which do you prefer?
