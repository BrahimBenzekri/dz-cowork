# DZ-Cowork — Réservation de Salles de Travail & Espaces d'Étude

![CI Status](https://github.com/BrahimBenzekri/dz-cowork/actions/workflows/ci.yml/badge.svg)

Plateforme web permettant aux étudiants et freelances en Algérie de réserver des créneaux horaires dans des salles de coworking ou boxes de révision universitaires, avec vérification anti-chevauchement transactionnelle, tarification dynamique et prise en compte des jours fériés algériens.

## Équipe (Projet GL 2025/2026)

| Membre | Rôle principal |
| :--- | :--- |
| **Bahitto** | Backend (FastAPI, PostgreSQL, Auth, Concurrence) & Déploiement / CI |
| **Fany** | Frontend (React, Vite, Tailwind CSS, Intégration API) |
| **Sarah** | Design UI/UX, Modélisation UML, Documentation & tâches Backend post-Auth |

## Liens du Projet

- **Application déployée (VM / Docker + Caddy) :** *(à compléter après déploiement)*
- **Documentation API Swagger (`/docs`) :** *(à compléter après déploiement)*
- **Healthcheck API (`/health`) :** *(à compléter après déploiement)*
- **Tableau Kanban (GitHub Projects) :** https://github.com/users/BrahimBenzekri/projects/1

## Comptes de Démonstration (via `seed.py`)

| Rôle | Email | Mot de passe | Remise universitaire |
| :--- | :--- | :--- | :--- |
| Gestionnaire | `manager@dzcowork.dz` | `Manager123!` | Oui |
| Étudiant (Université) | `amine@esi.dz` | `Student123!` | Oui (-30 %) |
| Étudiant / Freelance | `yasmine.freelance@gmail.com` | `Student123!` | Non (heures creuses 08h-11h uniquement) |

## Fonctionnalités et Contraintes Métier

- **Authentification JWT & RBAC :** Inscription, connexion, hachage `bcrypt`, séparation stricte `student` / `manager` et vérification d'appartenance des réservations.
- **Anti-chevauchement atomique :** Verrouillage transactionnel côté PostgreSQL (`SELECT ... FOR UPDATE` sur la salle) empêchant deux réservations simultanées sur un créneau qui se croise.
- **Tarification dynamique & Quota :** Remise automatique de `-30 %` aux heures creuses (`08h00–11h00`) ou pour les emails universitaires (`.edu`, `.edu.dz`, `esi.dz`, `univ-*.dz`), majoration week-end algérien (vendredi/samedi `+20 %`), et limite de 2 réservations actives simultanées par utilisateur.
- **Jours fériés algériens :** Intégration de `jours_feries_dz.json` (+ synchronisation optionnelle Nager.Date avec timeout et cache) bloquant les jours fermés ou appliquant la majoration jour férié.

## Installation et Lancement en Local

### 1. Prérequis
- Python 3.12+
- Node.js 20+
- Docker & Docker Compose (recommandé pour PostgreSQL local)

### 2. Lancer la base de données PostgreSQL (Docker)
```bash
cp .env.example .env
docker compose up -d db
```

### 3. Lancer le Backend (FastAPI)
```bash
cd backend
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload --port 8000
```
L'API est accessible sur `http://localhost:8000` et la documentation interactive sur `http://localhost:8000/docs`.

### 4. Lancer le Frontend (React + Vite)
```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```
Le frontend est accessible sur `http://localhost:5173`.

### 5. Lancer les tests et linters
```bash
# Backend
cd backend
.venv/bin/ruff check .
.venv/bin/black --check .
.venv/bin/pytest -v

# Frontend
cd frontend
npm run lint
npm run format:check
npm run build
```

## Workflow Git de l'Équipe

1. Ne jamais pousser directement sur `main`.
2. Créer une branche par tâche : `feat/auth-jwt`, `feat/rooms-ui`, `docs/uml-diagrams`, `fix/overlap-check`.
3. Ouvrir une Pull Request vers `main`, attendre que la CI GitHub Actions soit verte et faire relire par au moins un coéquipier.

## Documentation

- [Diagrammes UML (Mermaid)](docs/uml/)
- [Journal des Décisions d'Architecture (ADR)](docs/ADR.md)
- [Guide de Déploiement VM (Docker Compose + Caddy)](docs/DEPLOYMENT.md)
- [Rapport Sprint 1](docs/SPRINT_1.md) | [Rapport Sprint 2](docs/SPRINT_2.md)
