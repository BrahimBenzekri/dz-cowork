# Architecture Decision Records (ADR) — DZ-Cowork

## ADR-01 : Modélisation Relationnelle et Anti-Chevauchement Atomique

**Contexte :** Deux utilisateurs ne doivent jamais pouvoir réserver la même salle sur des créneaux horaires qui se croisent, même en cas de requêtes simultanées.

**Alternatives envisagées :**
1. Vérification simple côté applicatif avant `INSERT` (vulnérable aux race conditions TOCTOU).
2. Verrouillage pessimiste sur la ligne `rooms` (`SELECT ... FOR UPDATE`) dans une transaction PostgreSQL, couplé à un index composite `(room_id, status, start_time, end_time)` et une contrainte `CHECK (end_time > start_time)`.
3. Contrainte PostgreSQL `EXCLUDE USING gist` sur `tstzrange` (nécessite l'extension `btree_gist` et complique la portabilité des tests SQLite).

**Décision retenue :** Option 2 (`SELECT ... FOR UPDATE` sur la salle ciblée dans `ReservationService.create_reservation`).

**Justification :**
- Sérialise proprement toutes les tentatives de réservation concurrentes pour une même salle sans bloquer les autres salles.
- Garantit aussi la cohérence du quota utilisateur (2 réservations actives maximum) dans la même transaction.
- Reste 100 % compatible avec SQLAlchemy et la suite de tests `pytest` sur SQLite en mémoire (le verrou row-level s'active automatiquement sur PostgreSQL).

---

## ADR-02 : Intégration des Jours Fériés DZ et Performance SQL

**Contexte :** L'application doit bloquer les réservations les jours fériés fermés ou appliquer un tarif week-end/férié (+20 %) sans jamais planter si une API externe est lente ou indisponible.

**Alternatives envisagées :**
1. Appel synchrone à l'API Nager.Date à chaque requête de réservation (risque de latence élevée et panne en cascade).
2. Fichier local normalisé `jours_feries_dz.json` embarqué dans le backend, enrichi optionnellement par Nager.Date avec un timeout strict de 5 secondes et un cache en mémoire par année.

**Décision retenue :** Option 2.

**Justification :**
- Latence quasi nulle et fonctionnement garanti même hors-ligne ou en cas de timeout Nager.Date.
- Permet de distinguer précisément les jours fériés fermés (`is_closed: true`, ex. 1er Mai, 5 Juillet, Aïd) des jours fériés ouverts avec majoration (`surcharge_rate: 0.20`).
- Côté SQL, tous les `JOIN` (`Reservation -> Room`) utilisent `joinedload()` pour éviter le problème N+1, et des index dédiés couvrent `(room_id, status, start_time, end_time)` et `(user_id, status)`.

---

## ADR-03 : Sécurité RBAC et Déploiement Auto-Hébergé (VM + Docker Compose)

**Contexte :** L'application doit être déployée publiquement sans frais, de manière reproductible, sécurisée et sans dégradation d'expérience (cold starts).

**Alternatives envisagées :**
1. Déploiement éclaté sur plateformes PaaS gratuites (Vercel + Render + Neon), soumis au cold start (~30 s après 15 min d'inactivité sur Render gratuit) et au système de fichiers éphémère.
2. Déploiement unifié sur une VM Linux dédiée via Docker Compose (`PostgreSQL 16` + `FastAPI` + `Nginx/Vite` + reverse proxy `Caddy`).

**Décision retenue :** Option 2 (VM Linux + Docker Compose + Caddy).

**Justification :**
- **Authentification & RBAC :** JWT signés (HS256) avec expiration configurable, mots de passe hachés via `bcrypt`, et dépendances FastAPI strictes (`get_current_user`, `require_manager`). L'annulation d'une réservation vérifie systématiquement `reservation.user_id == current_user.id` sauf si rôle `manager`.
- **Same-origin & HTTPS automatique :** Caddy expose uniquement les ports `80/443`, gère automatiquement les certificats TLS Let's Encrypt lorsqu'un domaine est configuré, et route `/` vers le frontend et `/api/*`, `/docs`, `/health` vers le backend. PostgreSQL et FastAPI restent isolés sur le réseau interne Docker.
- **Zéro cold start & persistance :** Le backend reste chaud en permanence et la base PostgreSQL persiste sur un volume Docker dédié. La route `GET /health` et le bandeau de statut frontend restent conservés pour le monitoring et la résilience réseau.
