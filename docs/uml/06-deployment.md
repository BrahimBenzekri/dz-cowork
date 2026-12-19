# Diagramme de Déploiement et Composants

```mermaid
flowchart LR
    subgraph Client["Poste Client / Mobile"]
        Browser["Navigateur Web<br/>(React SPA + Tailwind)"]
    end

    subgraph VM["Serveur Linux (VM — Docker Compose)"]
        Caddy["Caddy Reverse Proxy<br/>(Ports 80/443, HTTPS auto)"]
        FE["Conteneur Frontend<br/>Nginx + Build Vite/React"]
        API["Conteneur Backend<br/>FastAPI + Uvicorn + SQLAlchemy"]
        JSON["jours_feries_dz.json<br/>(Cache local)"]
        PG[("Conteneur PostgreSQL 16<br/>Volume persistant")]
    end

    subgraph Ext["API Externe Gratuite"]
        Nager["Nager.Date API<br/>(/PublicHolidays/{year}/DZ)"]
    end

    Browser -- "HTTPS / HTTP" --> Caddy
    Caddy -- "Routes /" --> FE
    Caddy -- "Routes /api/*, /docs, /health" --> API
    API -- "TCP / PostgreSQL (psycopg3)" --> PG
    API --- JSON
    API -. "HTTPS (timeout 5s + cache)" .-> Nager
```
