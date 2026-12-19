# Diagramme de Déploiement et Composants

```mermaid
flowchart LR
    subgraph Client["Poste Client / Mobile"]
        Browser["Navigateur Web<br/>(React SPA + Tailwind)"]
    end

    subgraph Vercel["Vercel (Gratuit)"]
        FE["Frontend Statique<br/>Vite + React"]
    end

    subgraph Render["Render Web Service (Gratuit)"]
        API["Backend FastAPI<br/>Uvicorn + SQLAlchemy"]
        JSON["jours_feries_dz.json<br/>(Cache local)"]
    end

    subgraph Neon["Neon / Supabase (Gratuit)"]
        PG[("PostgreSQL 16<br/>Persistant")]
    end

    subgraph Ext["API Externe Gratuite"]
        Nager["Nager.Date API<br/>(/PublicHolidays/{year}/DZ)"]
    end

    Browser -- "HTTPS" --> FE
    Browser -- "HTTPS / REST JSON (JWT)" --> API
    API -- "TLS / PostgreSQL (psycopg3)" --> PG
    API --- JSON
    API -. "HTTPS (timeout 5s + cache)" .-> Nager
```
