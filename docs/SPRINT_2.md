# Rapport de Sprint 2 (Semaines 3 & 4) — DZ-Cowork

## 1. Objectifs du Sprint
- Finaliser les contraintes métier (anti-chevauchement atomique, tarification dynamique -30 %, quota de 2 réservations actives, intégration `jours_feries_dz.json` / Nager.Date).
- Compléter l'interface de recherche de disponibilités, réservation, annulation et tableau de bord gestionnaire.
- Déployer en production sur la VM Linux (Docker Compose + Caddy) et préparer la soutenance / audit de code.

## 2. Répartition et Tâches Accomplies
- **Backend & Déploiement (Bahitto) :**
  - [ ] Tests unitaires et d'intégration complets (`pytest`).
  - [ ] Déploiement VM (Docker Compose : PostgreSQL, FastAPI, Nginx, Caddy) + vérification `/health` et `/docs`.
- **Frontend (Fany) :**
  - [ ] Parcours complet de réservation, affichage du détail tarifaire et états de chargement / erreurs API.
  - [ ] Espace Gestionnaire (CRUD salles + liste réservations).
- **Design, Documentation & Backend (Sarah) :**
  - [ ] Mise à jour finale des diagrammes UML pour fidélité stricte au code réel.
  - [ ] Finalisation `README.md`, `DEPLOYMENT.md` et support de présentation (8-12 slides).

## 3. Obstacles Rencontrés
- *(À compléter à la fin de la Semaine 4).*

## 4. Changement de Cap et Leçons Apprises
- *(Section obligatoire — à compléter à la fin du Sprint 2).*
