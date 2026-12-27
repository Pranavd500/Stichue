# Render Deployment - Simplified Steps

## Current Status
✅ Web service is running (but failing because no database)
❌ Database not created
❌ Environment variables not set

---

## Step 1: Create PostgreSQL Database

1. Open: https://dashboard.render.com
2. Look for **"New +"** button (top right of page)
3. A menu will appear - look for **"PostgreSQL"**
4. Click **"PostgreSQL"**

**You'll see a form to fill:**

```
Name:              stichue-db
Database:          stichue
User:              stichue
Region:            Oregon (must match web service)
Plan:              Free
```

5. Click **"Create Database"**
6. **WAIT** - It will say "Provisioning..." 
7. After 1-2 minutes, it will show **"Available"** ✅

**Take note of this page - you'll need the connection URL next!**

---

## Step 2: Copy the Database URL

1. While on the stichue-db page (from Step 1)
2. Look for **"External Database URL"**
3. It will look like:
   ```
   postgresql://stichue:random_password@hostname:5432/stichue
   ```
4. **COPY THE ENTIRE URL** (use Ctrl+C or Cmd+C)
5. **Paste it somewhere safe** (notepad, notes app, etc.)

---

## Step 3: Add Database URL to Web Service

1. Go to: https://dashboard.render.com
2. Click on **"stichue-api"** (your web service)
3. Click on **"Environment"** tab
4. Click **"Add Environment Variable"** button
5. Fill in:
   - **Key:** DATABASE_URL
   - **Value:** [paste the URL from Step 2]
6. Click **"Save"**

**Important: Make sure you paste the ENTIRE URL exactly as it appears (no extra spaces)**

---

## What Happens Next

- Render will **automatically redeploy** your app
- It will take 2-3 minutes
- Then it should start successfully!

---

## How to Check if It Worked

1. Wait 3 minutes
2. Go to: https://dashboard.render.com
3. Click **"stichue-api"**
4. Look at the **Logs** section (bottom of page)
5. You should see:
   ```
   INFO:     Started server process [1]
   INFO:     Application startup complete
   INFO:     Uvicorn running on http://0.0.0.0:8000
   ```

If you see this: ✅ **SUCCESS!**

If you see errors, copy them and tell me.

---

## About Redis (Job Processing)

Your app needs Redis for submitting code (background jobs).

After PostgreSQL works:
1. Try to find Redis in "New +" menu
2. If not available, we'll use UpStash (free alternative)
3. Add REDIS_URL environment variable

For now, focus on getting **DATABASE_URL working first**.

---

## Troubleshooting

### "Still getting connection refused error"
- DATABASE_URL might not have saved
- Check Environment tab - is DATABASE_URL listed?
- If not, add it again
- Wait 3 minutes for redeploy

### "Can't find PostgreSQL in New +"
- Look for a search box when you click "New +"
- Type "postgres" and search
- Should find it

### "Don't know which URL to copy"
- Look for "External Database URL" (NOT "Internal")
- It starts with "postgresql://"
- Copy the ENTIRE thing including the password

---

## Next Steps After PostgreSQL Works

1. ✅ PostgreSQL created and working
2. Redis setup (search for it in "New +" menu)
3. Add REDIS_URL to environment variables
4. Create Background Worker
5. Done!

---

## Questions?

If anything is unclear:
1. Tell me what you see
2. Tell me what error appears
3. I'll help you fix it

For now: **Create PostgreSQL and add DATABASE_URL** 👇
