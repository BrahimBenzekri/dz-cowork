# Diagramme de Cas d'Utilisation (Use Case)

```mermaid
flowchart LR
    Student([Étudiant / Freelance])
    Manager([Gestionnaire])
    Calendar[(Jours Fériés DZ / Nager.Date)]

    subgraph DZCowork["DZ-Cowork MVP"]
        UC1["S'inscrire / Se connecter (JWT)"]
        UC2["Consulter les salles et équipements"]
        UC3["Rechercher les disponibilités par date/heure"]
        UC4["Réserver un créneau (anti-conflit + tarif dynamique)"]
        UC5["Annuler une réservation personnelle"]
        UC6["Gérer les salles (CRUD)"]
        UC7["Consulter toutes les réservations"]
    end

    Student --> UC1
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5

    Manager --> UC1
    Manager --> UC2
    Manager --> UC6
    Manager --> UC7
    Manager --> UC5

    UC3 -.-> Calendar
    UC4 -.-> Calendar
```
