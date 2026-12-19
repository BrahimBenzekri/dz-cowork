# Diagramme de Classes (Modèle de Données)

Ce diagramme reflète directement les modèles SQLAlchemy dans `backend/app/models/`.

```mermaid
classDiagram
    class UserRole {
        <<enumeration>>
        STUDENT
        MANAGER
    }

    class ReservationStatus {
        <<enumeration>>
        CONFIRMED
        CANCELLED
        COMPLETED
    }

    class User {
        +int id
        +str full_name
        +str email
        +str hashed_password
        +UserRole role
        +bool is_university_email
        +datetime created_at
    }

    class Room {
        +int id
        +str name
        +str description
        +str location
        +int capacity
        +Decimal hourly_rate_dzd
        +list~str~ equipment
        +str image_url
        +bool is_active
        +datetime created_at
    }

    class Reservation {
        +int id
        +int user_id
        +int room_id
        +datetime start_time
        +datetime end_time
        +ReservationStatus status
        +Decimal base_price_dzd
        +Decimal total_price_dzd
        +str pricing_note
        +datetime created_at
    }

    User "1" --> "0..*" Reservation : effectue
    Room "1" --> "0..*" Reservation : concerne
    User --> UserRole
    Reservation --> ReservationStatus
```
