# Diagramme d'États-Transitions : Cycle de Vie d'une Réservation

```mermaid
stateDiagram-v2
    [*] --> CONFIRMED : Création validée [créneau libre & quota < 2 & jour ouvert]

    CONFIRMED --> CANCELLED : Annulation [utilisateur propriétaire ou gestionnaire]
    CONFIRMED --> COMPLETED : Fin du créneau [now >= end_time]

    CANCELLED --> [*]
    COMPLETED --> [*]

    note right of CANCELLED
        État terminal : aucune transition
        sortante autorisée.
    end note

    note right of COMPLETED
        État terminal : annulation
        impossible après achèvement.
    end note
```
