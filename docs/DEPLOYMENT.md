# Guide de Déploiement Gratuit — DZ-Cowork

Architecture cible 100 % gratuite (sans carte bancaire) :
- **Base de données PostgreSQL :** Neon (ou Supabase)
- **Backend FastAPI :** Render (Web Service gratuit)
- **Frontend React/Vite :** Vercel (Hobby gratuit)

---

## 1. Base de données PostgreSQL (Neon)

1. Créer un compte gratuit sur [neon.tech](https://neon.tech) et créer un projet `dz-cowork`.
2. Copier la chaîne de connexion PostgreSQL (ex. `postgresql://user:pass@ep-xxx.eu-central-1.aws.neon.tech/neondb?sslmode=require`).
3. Le backend convertit automatiquement `postgresql://` ou `postgres://` vers `postgresql+psycopg://`.

---

## 2. Backend FastAPI (Render)

1. Créer un compte gratuit sur [render.com](https://render.com) et connecter le dépôt GitHub.
2. Créer un **Web Service** (ou importer directement `render.yaml`) avec les paramètres suivants :
   - **Root Directory :** `backend`
   - **Runtime :** Python 3
   - **Build Command :** `pip install -r requirements.txt`
   - **Start Command :** `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path :** `/health`
3. Configurer les variables d'environnement sur Render :
   - `PYTHON_VERSION` = `3.12.8`
   - `ENVIRONMENT` = `production`
   - `DEBUG` = `false`
   - `DATABASE_URL` = *(URL PostgreSQL copiée depuis Neon)*
   - `JWT_SECRET_KEY` = *(chaîne aléatoire longue, ex. `openssl rand -hex 32`)*
   - `CORS_ORIGINS` = `https://<votre-app>.vercel.app,http://localhost:5173`
4. Une fois le déploiement actif, vérifier `https://<votre-api>.onrender.com/health` et `https://<votre-api>.onrender.com/docs`.
5. Peupler la base de démonstration une première fois depuis votre machine (en pointant `DATABASE_URL` vers Neon) :
   ```bash
   cd backend
   DATABASE_URL="postgresql://..." .venv/bin/python seed.py
   ```

---

## 3. Frontend React / Vite (Vercel)

1. Créer un compte gratuit sur [vercel.com](https://vercel.com) et importer le dépôt GitHub.
2. Configurer le projet :
   - **Root Directory :** `frontend`
   - **Framework Preset :** Vite
   - **Build Command :** `npm run build`
   - **Output Directory :** `dist`
3. Ajouter la variable d'environnement :
   - `VITE_API_BASE_URL` = `https://<votre-api>.onrender.com`
4. Déployer. Le fichier `frontend/vercel.json` gère automatiquement le routage SPA React Router.
5. Mettre à jour `CORS_ORIGINS` sur Render avec l'URL Vercel finale.
