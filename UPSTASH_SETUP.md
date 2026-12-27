# UpStash Redis Setup - Complete Guide

This guide will walk you through getting FREE Redis from UpStash in 5 minutes.

---

## Step 1: Go to UpStash Website (1 minute)

1. Open your browser
2. Go to: https://upstash.com/register
3. You'll see a sign-up page

---

## Step 2: Create Account (2 minutes)

You have 2 options:

### Option A: Sign Up with GitHub (Easiest)

1. Click **"Continue with GitHub"** button
2. Click **"Authorize upstash"**
3. Done! Account created

### Option B: Sign Up with Email

1. Enter your email
2. Enter a password
3. Click **"Sign Up"**
4. Verify email (check inbox)

---

## Step 3: Create Redis Database (1 minute)

After signing up, you'll see the dashboard.

1. Click **"Create Database"** button (or **"New Database"**)
2. A form will appear
3. Fill in:
   ```
   Database Name:    stichue-redis
   Type:             Redis
   Region:           Pick closest to you (us-east-1 for USA)
   Plan:             Free
   ```
4. Click **"Create"**
5. Wait 10-30 seconds while it creates...

---

## Step 4: Get the Connection URL (1 minute)

After database is created, you'll see the details page:

**Look for one of these:**
- "Redis URL" 
- "Connection String"
- "URL"

The URL will look like:
```
redis://default:password123@host123.upstash.io:12345
```

### How to Copy It

1. Find the URL box
2. Click the **copy button** (small icon next to the URL)
3. Or highlight and copy manually (Ctrl+C / Cmd+C)
4. **Save it somewhere safe** (notepad, notes app, etc.)

---

## Step 5: Add to Render (1 minute)

Now you need to tell Render about your Redis:

1. Go to: https://dashboard.render.com
2. Click **"stichue-api"** (your web service)
3. Click **"Environment"** tab
4. Click **"Add Environment Variable"** button
5. Fill in:
   - **Key:** `REDIS_URL`
   - **Value:** [paste the UpStash URL from Step 4]
6. Click **"Save"**

**Render will automatically redeploy!** ✅

---

## Step 6: Verify It Works (1 minute)

Wait 2-3 minutes for Render to redeploy, then:

1. Open: https://stichue-1.onrender.com/health
2. You should see: `{"status": "ok"}`
3. If you see this: ✅ **SUCCESS!**

---

## What You Now Have

✅ API running on Render  
✅ Database on Render  
✅ Redis on UpStash  
✅ All FREE!

---

## Common Issues & Fixes

### "Can't find the Redis URL"

Look for one of these labels:
- "Redis URL"
- "Connection String"
- "URL"
- It starts with `redis://`

If you can't find it:
1. Click on the database name
2. Look in "Details" or "Connection" section
3. It's the long string with password

### "Copy button not working"

Just select the URL and copy it:
1. Click in the URL box
2. Select all (Ctrl+A / Cmd+A)
3. Copy (Ctrl+C / Cmd+C)

### "Redis URL has special characters"

That's normal! Include everything:
- The `redis://` part
- The password (after the colon)
- The host name
- The port number
- The database number (if any)

Example:
```
redis://default:aB1cD2eF3gH4iJ5@host.upstash.io:12345
```

Copy the ENTIRE thing!

---

## UpStash Free Tier Limits

Your UpStash free Redis:
- 10,000 commands per day
- 1 GB storage
- Perfect for learning!

For your Stichue:
- Way more than enough
- Job queue uses very little Redis

---

## Next: Run Workers Locally (Optional)

If you want code submissions to work:

```bash
cd /Users/pranav/Documents/stichue
./start.sh
```

This runs:
- API locally (port 8000)
- 2 Workers (process submissions)
- Web UI (port 5000)

Submissions will be processed!

---

## Complete Setup Checklist

After following this guide:

- [ ] UpStash account created
- [ ] Redis database created
- [ ] Redis URL copied
- [ ] REDIS_URL added to Render
- [ ] Render redeployed
- [ ] API health check works
- [ ] Ready to run workers!

---

## Summary

| Step | Time | Action |
|------|------|--------|
| 1 | 1 min | Go to UpStash |
| 2 | 2 min | Create account |
| 3 | 1 min | Create Redis |
| 4 | 1 min | Copy URL |
| 5 | 1 min | Add to Render |
| **Total** | **5 min** | **Done!** ✅ |

---

## Questions?

If you get stuck:
1. Take a screenshot
2. Tell me what you see
3. I'll help you!

For now: **Go to https://upstash.com/register and create your Redis!** 🚀
