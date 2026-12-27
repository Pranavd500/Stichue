# Déployer Stichue sur le Cloud

## Options de Déploiement

### 1. Heroku (Le plus facile)
### 2. DigitalOcean (Recommandé)
### 3. AWS (Plus complexe)
### 4. Railway.app (Très facile)

---

## Option 1: Railway.app (RECOMMANDÉ - Le Plus Facile)

Railway.app est la solution la plus simple. Pas besoin de configurer Docker.

### Étape 1: Préparer le code

```bash
cd /Users/pranav/Documents/stichue

# Créer un fichier railway.json
cat > railway.json << 'EOF'
{
  "build": {
    "builder": "dockerfile"
  }
}
EOF
```

### Étape 2: Créer un compte Railway

1. Aller sur: https://railway.app
2. Cliquer "Sign Up"
3. Se connecter avec GitHub

### Étape 3: Déployer

```bash
# Installer Railway CLI
npm install -g @railway/cli

# Ou sur Mac avec Homebrew
brew install railway

# Se connecter
railway login

# Initialiser le projet
railway init

# Déployer
railway up
```

### Étape 4: Configurer les variables d'environnement

Dans le dashboard Railway:

1. Aller à "Variables"
2. Ajouter:
```
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

Railway créera automatiquement PostgreSQL et Redis pour vous!

---

## Option 2: DigitalOcean (Plus de contrôle)

### Étape 1: Créer un compte DigitalOcean

1. Aller sur: https://www.digitalocean.com
2. Se connecter
3. Créer une nouvelle Droplet (serveur)

### Étape 2: Créer une Droplet

```
- Choisir: Ubuntu 22.04
- Taille: $4/mois minimum
- Région: Plus proche de vous
```

### Étape 3: Se connecter au serveur

```bash
# SSH dans le serveur
ssh root@votre_ip_serveur
```

### Étape 4: Installer les dépendances

```bash
# Mettre à jour le système
apt update && apt upgrade -y

# Installer Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Installer Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Vérifier
docker --version
docker-compose --version
```

### Étape 5: Cloner le projet

```bash
# Installer Git
apt install -y git

# Cloner le projet
cd /root
git clone https://github.com/votre_username/stichue.git
cd stichue
```

### Étape 6: Configurer Docker pour le cloud

Créer un nouveau `docker-compose.prod.yml`:

```bash
cat > docker-compose.cloud.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: stichue
      POSTGRES_USER: stichue
      POSTGRES_PASSWORD: votre_mot_de_passe_securise
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U stichue"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

  api:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://stichue:votre_mot_de_passe_securise@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped

  worker-1:
    build:
      context: .
      dockerfile: Dockerfile.worker
    command: python -m app.queue
    environment:
      DATABASE_URL: postgresql://stichue:votre_mot_de_passe_securise@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped

  worker-2:
    build:
      context: .
      dockerfile: Dockerfile.worker
    command: python -m app.queue
    environment:
      DATABASE_URL: postgresql://stichue:votre_mot_de_passe_securise@postgres:5432/stichue
      REDIS_URL: redis://redis:6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped

volumes:
  postgres_data:
EOF
```

### Étape 7: Démarrer les conteneurs

```bash
# Démarrer tous les services
docker-compose -f docker-compose.cloud.yml up -d

# Vérifier le statut
docker-compose -f docker-compose.cloud.yml ps

# Voir les logs
docker-compose -f docker-compose.cloud.yml logs -f api
```

### Étape 8: Configurer Nginx (reverse proxy)

```bash
# Installer Nginx
apt install -y nginx

# Créer config
cat > /etc/nginx/sites-available/stichue << 'EOF'
server {
    listen 80;
    server_name votre_domaine.com;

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

# Activer la config
ln -s /etc/nginx/sites-available/stichue /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default

# Redémarrer Nginx
systemctl restart nginx
```

### Étape 9: Installer SSL (HTTPS)

```bash
# Installer Certbot
apt install -y certbot python3-certbot-nginx

# Générer certificat SSL gratuit
certbot --nginx -d votre_domaine.com
```

---

## Option 3: Heroku

### Étape 1: Créer un compte Heroku

1. Aller sur: https://www.heroku.com
2. Se connecter

### Étape 2: Installer Heroku CLI

```bash
# Sur Mac
brew tap heroku/brew && brew install heroku

# Vérifier
heroku --version
```

### Étape 3: Créer un Procfile

```bash
cat > Procfile << 'EOF'
web: gunicorn app.main:app
worker: python -m app.queue
EOF
```

### Étape 4: Créer un requirements.txt avec Gunicorn

```bash
echo "gunicorn==21.2.0" >> requirements.txt
```

### Étape 5: Déployer

```bash
# Se connecter à Heroku
heroku login

# Créer une app Heroku
heroku create stichue

# Ajouter PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Ajouter Redis
heroku addons:create heroku-redis:premium-0

# Pousser le code
git push heroku main

# Voir les logs
heroku logs --tail
```

---

## Option 4: AWS (Complexe mais puissant)

### Étape 1: Créer un compte AWS

1. Aller sur: https://aws.amazon.com
2. Se connecter

### Étape 2: Utiliser Elastic Beanstalk

```bash
# Installer AWS CLI
pip install awscli

# Installer Elastic Beanstalk CLI
pip install awsebcli

# Initialiser le projet
eb init -p docker stichue --region eu-west-1

# Créer l'environnement
eb create stichue-env

# Déployer
eb deploy
```

---

## Comparaison des Options

| Option | Facilité | Coût | Support |
|--------|----------|------|---------|
| Railway.app | Très facile | $5/mois | Excellent |
| DigitalOcean | Moyen | $4-6/mois | Bon |
| Heroku | Facile | $7+/mois | Bon |
| AWS | Complexe | $1+/mois | Support 24/7 |

---

## Configuration du Domaine

### 1. Acheter un domaine

Allez sur:
- namecheap.com
- godaddy.com
- gandi.net

### 2. Pointer le domaine vers votre serveur

Dans les paramètres DNS du domaine, ajouter:

```
Type: A
Name: @
Value: votre_ip_serveur
```

Ou si vous utilisez Railway/Heroku, pointer vers leur DNS.

---

## Checklist de Déploiement

Avant de déployer:

- [ ] Code testé localement
- [ ] Variables d'environnement sécurisées
- [ ] Base de données configurée
- [ ] SSL/HTTPS activé
- [ ] Logs activés
- [ ] Backups configurés
- [ ] Monitoring en place
- [ ] Domaine pointé correctement

---

## Surveiller l'Application

### Logs

```bash
# DigitalOcean
docker-compose logs -f api

# Heroku
heroku logs --tail

# Railway
railway logs
```

### Redémarrer les services

```bash
# DigitalOcean
docker-compose restart api worker-1 worker-2

# Heroku
heroku ps:restart
```

---

## Troubleshooting

### Problème: Base de données non accessible

```bash
# Vérifier la connexion
docker-compose logs postgres

# Redémarrer
docker-compose restart postgres
```

### Problème: Workers ne traitent pas les jobs

```bash
# Vérifier Redis
docker-compose logs redis

# Vérifier les workers
docker-compose logs worker-1
```

### Problème: API non accessible

```bash
# Vérifier Nginx
systemctl status nginx

# Redémarrer
systemctl restart nginx
```

---

## Coûts Mensuels Estimés

### Railway.app
- PostgreSQL: $10/mois
- Redis: $5/mois
- Compute: $5-20/mois
- **Total: $20-35/mois**

### DigitalOcean
- Droplet 2GB: $12/mois
- Stockage: Inclus
- **Total: $12/mois**

### Heroku
- Dyno: $7/mois (ou gratuit)
- PostgreSQL: $9/mois
- Redis: $15/mois
- **Total: $31/mois minimum**

### AWS (Spot instances)
- Compute: $1-5/mois
- Database: $5-10/mois
- **Total: $6-15/mois**

---

## Prochaines Étapes

1. **Choisir une plateforme** (Railway.app recommandé)
2. **Créer un compte**
3. **Configurer les variables d'environnement**
4. **Déployer le code**
5. **Acheter un domaine**
6. **Configurer le domaine**
7. **Activer HTTPS**
8. **Surveiller les logs**

---

**Besoin d'aide? Allez sur la documentation officielle de votre plateforme.**

EOF
cat /Users/pranav/Documents/stichue/DEPLOYER_CLOUD.md
