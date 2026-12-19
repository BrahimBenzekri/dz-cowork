# Diagramme de Séquence : Réservation et Vérification de Conflit

```mermaid
sequenceDiagram
    actor Client as Étudiant (React)
    participant API as FastAPI Route
    participant Svc as ReservationService
    participant Hol as HolidayService
    participant DB as PostgreSQL

    Client->>API: POST /api/reservations (JWT + room_id, start, end)
    API->>Svc: create_reservation(user, payload)
    Svc->>Hol: get_holiday(start.date())
    Hol-->>Svc: HolidayInfo | None

    alt Jour férié fermé
        Svc-->>API: HTTP 409 Conflict (Espace fermé)
        API-->>Client: 409 Conflict
    else Ouvert
        Svc->>DB: BEGIN TRANSACTION
        Svc->>DB: SELECT * FROM rooms WHERE id = ? FOR UPDATE
        DB-->>Svc: Room (verrouillée)

        Svc->>DB: COUNT active reservations FOR user
        DB-->>Svc: active_count

        alt active_count >= 2
            Svc->>DB: ROLLBACK
            Svc-->>API: HTTP 409 Conflict (Quota dépassé)
            API-->>Client: 409 Conflict
        else Quota OK
            Svc->>DB: SELECT COUNT(*) overlaps (start < new_end AND end > new_start)
            DB-->>Svc: overlap_count

            alt overlap_count > 0
                Svc->>DB: ROLLBACK
                Svc-->>API: HTTP 409 Conflict (Chevauchement détecté)
                API-->>Client: 409 Conflict
            else Créneau libre
                Svc->>Svc: calculate_price(rate, slot, uni_email, holiday)
                Svc->>DB: INSERT INTO reservations (...)
                Svc->>DB: COMMIT
                DB-->>Svc: Reservation créée
                Svc-->>API: ReservationResponse
                API-->>Client: 201 Created
            end
        end
    end
```
