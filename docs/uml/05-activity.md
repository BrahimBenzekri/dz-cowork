# Diagramme d'Activité : Algorithme Anti-Chevauchement et Tarif Dynamique

```mermaid
flowchart TD
    Start([Début demande réservation]) --> SameDay{Même journée et<br/>end_time > start_time ?}
    SameDay -- Non --> Err400[Rejeter : 400 Bad Request]
    SameDay -- Oui --> CheckHol[Consulter HolidayService]
    CheckHol --> IsClosed{Jour férié fermé ?}
    IsClosed -- Oui --> ErrClosed[Rejeter : 409 Espace fermé]
    IsClosed -- Non --> LockRoom[Verrouiller la salle en BDD<br/>SELECT ... FOR UPDATE]
    LockRoom --> CheckQuota{Réservations actives<br/>utilisateur < 2 ?}
    CheckQuota -- Non --> RollbackQuota[ROLLBACK + 409 Quota atteint]
    CheckQuota -- Oui --> CheckOverlap{Chevauchement existant ?<br/>start < new_end AND end > new_start}
    CheckOverlap -- Oui --> RollbackOverlap[ROLLBACK + 409 Conflit créneau]
    CheckOverlap -- Non --> BasePrice[Calculer prix de base :<br/>hourly_rate × durée]
    BasePrice --> DiscountCheck{Heures creuses 08h-11h<br/>OU email universitaire ?}
    DiscountCheck -- Oui --> ApplyDiscount[Appliquer remise -30%]
    DiscountCheck -- Non --> NoDiscount[Remise 0%]
    ApplyDiscount --> SurchargeCheck{Week-end DZ Ven/Sam<br/>OU jour férié ouvert ?}
    NoDiscount --> SurchargeCheck
    SurchargeCheck -- Oui --> ApplySurcharge[Appliquer majoration +20%]
    SurchargeCheck -- Non --> NoSurcharge[Majoration 0%]
    ApplySurcharge --> Save[INSERT Reservation + COMMIT]
    NoSurcharge --> Save
    Save --> Done([Retourner 201 Created])
```
