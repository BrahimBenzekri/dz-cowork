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

## ADR-03 : Sécurité RBAC et Contraintes d'Hébergement Gratuit

**Contexte :** Le projet doit être déployé exclusivement sur des offres 100 % gratuites (Vercel + Render + Neon/Supabase) sans compromettre la sécurité ni l'expérience utilisateur.

**Décision retenue :**
- **Authentification & RBAC :** JWT signés (HS256) avec expiration configurable, mots de passe hachés via `bcrypt`, et dépendances FastAPI strictes (`get_current_user`, `require_manager`). L'annulation d'une réservation vérifie systématiquement `reservation.user_id == current_user.id` sauf si rôle `manager`.
- **CORS :** Liste blanche stricte via `CORS_ORIGINS` (URL Vercel de production + `localhost:5173`).
- **Base persistante :** PostgreSQL hébergé sur Neon ou Supabase (évite l'expiration à 30 jours du plan Postgres gratuit de Render).
- **Cold Start Render :** Route légère `GET /health` côté backend + composant `ColdStartBanner` côté React affichant un message clair si le réveil dépasse 2,5 secondes.
- **Stockage éphémère :** Aucun upload disque local sur Render ; les images de salles utilisent uniquement des URLs externes (`image_url`).
