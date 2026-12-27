# Déployer sur Railway.app en 5 Minutes

Railway.app est le plus facile. Pas de configuration Docker complexe!

## Prérequis

- Compte GitHub (gratuit)
- Compte Railway.app (gratuit)

## Étape 1: Créer un compte Railway

1. Aller sur: https://railway.app
2. Cliquer "Sign Up"
3. Se connecter avec GitHub
4. Autoriser Railway à accéder à votre GitHub

## Étape 2: Préparer votre code

Vérifier que vous avez un `requirements.txt`:

```bash
cd /Users/pranav/Documents/stichue
cat requirements.txt
```

## Étape 3: Pousser le code sur GitHub

```bash
# Initialiser Git (si pas déjà fait)
git init
git add .
git commit -m "Initial commit"

# Créer un repo sur GitHub
# Aller sur github.com/new

# Pousser le code
git remote add origin https://github.com/VOTRE_USERNAME/stichue.git
git branch -M main
git push -u origin main
```

## Étape 4: Créer un Procfile

Railway utilise un Procfile pour savoir comment démarrer l'app.

```bash
cat > Procfile << 'EOF'
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT
worker: python -m app.queue
EOF

git add Procfile
git commit -m "Add Procfile"
git push
```

## Étape 5: Créer une nouvelle application sur Railway

1. Aller sur: https://railway.app/dashboard
2. Cliquer "New Project"
3. Sélectionner "Deploy from GitHub repo"
4. Sélectionner votre repo "stichue"
5. Cliquer "Deploy"

## Étape 6: Ajouter PostgreSQL

1. Dans le dashboard, cliquer "New"
2. Chercher "PostgreSQL"
3. Cliquer pour ajouter
4. Railway va l'installer automatiquement!

## Étape 7: Ajouter Redis

1. Cliquer "New" à nouveau
2. Chercher "Redis"
3. Cliquer pour ajouter
4. Railway l'installe!

## Étape 8: Configurer les variables d'environnement

Railway génère automatiquement les variables. Vérifier:

1. Cliquer sur votre service "web"
2. Aller à "Variables"
3. Les variables doivent apparaître automatiquement

Les variables que Railway crée:
- `DATABASE_URL` (PostgreSQL)
- `REDIS_URL` (Redis)

## Étape 9: Configurer le port

```
PORT: 8000
```

Ajouter cette variable dans le dashboard.

## Étape 10: Accéder à votre application

1. Aller à "Deployments"
2. Attendre que le déploiement soit terminé (vert)
3. Voir l'URL publique (ex: https://stichue-prod.up.railway.app)
4. Ouvrir l'URL dans le navigateur
5. Voilà! C'est en ligne!

## Vérifier que tout marche

```bash
# Vérifier l'API
curl https://votre_url.railway.app/health

# Vérifier la base de données
# Allez sur l'URL et créez un problème
```

## Logs en temps réel

```bash
# Installer Railway CLI
npm install -g @railway/cli

# Se connecter
railway login

# Voir les logs
railway logs
```

## Redéployer après des changements

```bash
# Faire les changements
git add .
git commit -m "Mon changement"
git push

# Railway va automatiquement redéployer!
```

## Domaine personnalisé

1. Dans le dashboard Railway
2. Cliquer "Settings"
3. Ajouter un domaine personnalisé
4. Mettre à jour les DNS chez votre registraire

## Coûts

- **Gratuit** pour essayer avec limites
- **$5/mois** pour un usage de base
- Pas de frais pour PostgreSQL et Redis inclus!

## Troubleshooting

### Déploiement échoue?

```bash
# Vérifier les logs
railway logs

# Vérifier le Procfile
cat Procfile

# Vérifier requirements.txt
cat requirements.txt
```

### Application plante?

```bash
# Redémarrer
railway restart

# Vérifier les variables d'environnement
railway variables
```

### Base de données ne fonctionne pas?

```bash
# Vérifier la connexion
railway logs | grep DATABASE

# Redémarrer PostgreSQL
# Dans le dashboard, cliquer sur PostgreSQL > Restart
```

## Avantages de Railway

- Très facile à déployer
- PostgreSQL et Redis inclus
- SSL/HTTPS automatique
- Logs en temps réel
- Redéploiement automatique
- Prix raisonnables

## C'est fait!

Votre application est maintenant en ligne sur Railway!

URL: https://votre_url.railway.app

Partager avec vos amis ou collègues!

EOF
cat /Users/pranav/Documents/stichue/RAILWAY_QUICK_START.md
