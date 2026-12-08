# Deploy Stichue to the Cloud

## Best Options for Deployment

### 1. Railway.app (RECOMMENDED - Easiest)
### 2. DigitalOcean (More control, cheaper)
### 3. Heroku (Easy but expensive)
### 4. AWS (Most powerful)

---

## Option 1: Railway.app (RECOMMENDED)

Railway.app is the easiest. No Docker configuration needed!

### Why Railway?
- Deploy in 10 minutes
- PostgreSQL included
- Redis included
- SSL/HTTPS automatic
- Real-time logs
- Auto-redeploy with git push
- $5-20/month

### Step 1: Create a GitHub Account

Go to: https://github.com/signup

Create an account and verify your email.

### Step 2: Push Your Code to GitHub

```bash
cd /Users/pranav/Documents/stichue

# Initialize git (if not already done)
git init

# Add all files
git add .
git commit -m "Initial commit"

# Create a repo on GitHub (go to github.com/new)
# Then push your code

git remote add origin https://github.com/YOUR_USERNAME/stichue.git
git branch -M main
git push -u origin main
```

### Step 3: Create a Procfile

Railroad uses a Procfile to know how to start your app.

```bash
cat > Procfile << 'EOF'
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
worker: python -m app.queue
worker: python -m app.queue
EOF

git add Procfile
git commit -m "Add Procfile"
git push
```

### Step 4: Sign Up to Railway

Go to: https://railway.app

Click "Sign Up" → Select "GitHub" → Authorize Railway

### Step 5: Create a New Project

1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Find and select your "stichue" repo
4. Click "Deploy"

### Step 6: Add PostgreSQL

1. Click "New" in the dashboard
2. Search for "PostgreSQL"
3. Click to add it
4. Railway will install it automatically!

### Step 7: Add Redis

1. Click "New" again
2. Search for "Redis"
3. Click to add it
4. Done!

### Step 8: Check the Deployment

1. Wait for the status to turn green
2. This takes a few minutes
3. Once green, click on your "web" service
4. Copy the URL (looks like: https://stichue-prod.railway.app)
5. That's your live application!

### Step 9: Test Your App

Open the URL in your browser:
```
https://stichue-prod.up.railway.app
```

It should work exactly like localhost!

---

## Option 2: DigitalOcean (More Control)

DigitalOcean is cheaper but requires more setup.

### Cost: $12/month

### Step 1: Create Account

Go to: https://www.digitalocean.com

### Step 2: Create a Droplet (Server)

1. Click "Create" → "Droplets"
2. Choose: Ubuntu 22.04
3. Size: $12/month (2GB RAM)
4. Click "Create"
5. Wait for it to boot

### Step 3: Connect to Your Server

You'll get an IP address. SSH into it:

```bash
ssh root@YOUR_IP_ADDRESS
```

Enter the password from the email.

### Step 4: Install Docker

```bash
# Update system
apt update && apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Verify
docker --version
```

### Step 5: Install Docker Compose

```bash
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify
docker-compose --version
```

### Step 6: Clone Your Project

```bash
# Install Git
apt install -y git

# Clone your repo
cd /root
git clone https://github.com/YOUR_USERNAME/stichue.git
cd stichue
```

### Step 7: Create docker-compose File

```bash
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: stichue
      POSTGRES_USER: stichue
      POSTGRES_PASSWORD: your_secure_password_here
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://stichue:your_secure_password_here@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  worker-1:
    build:
      context: .
      dockerfile: Dockerfile.worker
    command: python -m app.queue
    environment:
      DATABASE_URL: postgresql://stichue:your_secure_password_here@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

  worker-2:
    build:
      context: .
      dockerfile: Dockerfile.worker
    command: python -m app.queue
    environment:
      DATABASE_URL: postgresql://stichue:your_secure_password_here@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      - postgres
      - redis
    restart: unless-stopped

volumes:
  postgres_data:
EOF
```

### Step 8: Start the Containers

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

### Step 9: Install Nginx (Reverse Proxy)

```bash
# Install Nginx
apt install -y nginx

# Create config
cat > /etc/nginx/sites-available/stichue << 'EOF'
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
EOF

# Enable config
ln -s /etc/nginx/sites-available/stichue /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default

# Restart Nginx
systemctl restart nginx
```

### Step 10: Add SSL Certificate (HTTPS)

```bash
# Install Certbot
apt install -y certbot python3-certbot-nginx

# Get free SSL certificate
certbot --nginx -d your_domain.com
```

Your app is now live on your domain with HTTPS!

---

## Option 3: Heroku

### Cost: $31+/month

### Steps:

```bash
# Install Heroku CLI
brew install heroku

# Login
heroku login

# Create app
heroku create stichue

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Add Redis
heroku addons:create heroku-redis:premium-0

# Create Procfile
cat > Procfile << 'EOF'
web: gunicorn app.main:app
worker: python -m app.queue
EOF

# Add gunicorn to requirements.txt
echo "gunicorn==21.2.0" >> requirements.txt

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

---

## Comparison

| Platform | Cost | Time | Difficulty | Recommendation |
|----------|------|------|------------|-----------------|
| **Railway.app** | $5-20/mo | 10 min | Very Easy | YES |
| DigitalOcean | $12/mo | 30 min | Medium | Yes |
| Heroku | $31+/mo | 15 min | Easy | No (expensive) |
| AWS | $6-15/mo | 45 min | Hard | Yes (if experienced) |

---

## My Recommendation: Railway.app

Why?
- Easiest (10 minutes)
- Cheapest ($5-20/month)
- PostgreSQL included
- Redis included
- SSL/HTTPS automatic
- Real-time logs
- Auto-redeploy with git push
- 24/7 support

---

## Domain Setup

### 1. Buy a Domain

Go to:
- namecheap.com (recommended)
- godaddy.com
- gandi.net

Cost: $5-15/year

### 2. Point Domain to Railway

In Railway dashboard:
1. Click "Settings"
2. Add custom domain
3. Update DNS records at your registrar
4. Wait 24 hours

---

## Monthly Costs

### Railway.app
- Compute: $5-20
- PostgreSQL: Included
- Redis: Included
- Domain: $0.50
- **Total: $5-20/month**

### DigitalOcean
- Droplet: $12
- Domain: $0.50
- **Total: $12/month**

### Heroku
- Dyno: $7
- PostgreSQL: $9
- Redis: $15
- Domain: $0.50
- **Total: $31+/month**

---

## Checklist Before Deployment

- [ ] Code tested locally
- [ ] All dependencies in requirements.txt
- [ ] Environment variables configured
- [ ] Database migrations work
- [ ] Logs configured
- [ ] Backups configured
- [ ] SSL/HTTPS enabled
- [ ] Domain configured

---

## Monitoring Your App

### Check Status
```bash
# Railway
railway logs

# DigitalOcean
docker-compose logs -f

# Heroku
heroku logs --tail
```

### Restart Services
```bash
# Railway
railway restart

# DigitalOcean
docker-compose restart

# Heroku
heroku ps:restart
```

---

## Troubleshooting

### "Database connection failed"
```bash
# Check logs
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

### "Workers not processing jobs"
```bash
# Check Redis
docker-compose logs redis

# Check workers
docker-compose logs worker-1
```

### "API not responding"
```bash
# Check Nginx
systemctl status nginx

# Restart
systemctl restart nginx
```

---

## Next Steps

1. Choose a platform (Railway.app recommended)
2. Create an account
3. Push code to GitHub
4. Deploy in 10 minutes
5. Buy a domain
6. Configure domain
7. Share your URL!

---

## Need Help?

- Railway docs: https://docs.railway.app
- DigitalOcean docs: https://www.digitalocean.com/docs
- Heroku docs: https://devcenter.heroku.com
- AWS docs: https://docs.aws.amazon.com

---

**Your app will be live and accessible to everyone on the internet!**

