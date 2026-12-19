# Guide de Déploiement sur VM Linux (Docker Compose + Caddy) — DZ-Cowork

L'application complète (PostgreSQL 16, Backend FastAPI, Frontend React/Nginx et Reverse Proxy Caddy) est déployée sur une machine virtuelle Linux dédiée via Docker Compose.

## 1. Prérequis sur la VM

- Ubuntu / Debian Linux avec accès SSH
- Docker Engine et Docker Compose v2 installés (`docker compose version`)
- Ports `80` et `443` ouverts dans le pare-feu (`ufw allow 80/tcp && ufw allow 443/tcp`)

## 2. Cloner le dépôt et configurer `.env`

```bash
git clone https://github.com/BrahimBenzekri/dz-cowork.git
cd dz-cowork
cp .env.example .env
```

Éditer `.env` avec les valeurs de production :

```dotenv
# Mettre votre nom de domaine pour HTTPS automatique (ou :80 pour un accès par IP)
DOMAIN=dzcowork.votre-domaine.dz

POSTGRES_USER=dzcowork
POSTGRES_PASSWORD=<mot-de-passe-fort>
POSTGRES_DB=dzcowork

# Générer avec : openssl rand -hex 32
JWT_SECRET_KEY=<cle-secrete-aleatoire-longue>
CORS_ORIGINS=https://dzcowork.votre-domaine.dz

# Vide en prod : Caddy proxifie /api, /docs et /health sur la même origine
VITE_API_BASE_URL=
```

## 3. Construire et démarrer la stack

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Le conteneur `backend` exécute automatiquement `alembic upgrade head` au démarrage avant de lancer Uvicorn.

## 4. Peupler les données de démonstration (première installation)

```bash
docker compose -f docker-compose.prod.yml exec backend python seed.py
```

## 5. Vérification

- Frontend : `https://<DOMAIN>/` (ou `http://<IP_VM>/`)
- Healthcheck API : `https://<DOMAIN>/health`
- Documentation Swagger : `https://<DOMAIN>/docs`

## 6. Mise à jour après un merge sur `main`

```bash
git pull origin main
docker compose -f docker-compose.prod.yml up -d --build
```
