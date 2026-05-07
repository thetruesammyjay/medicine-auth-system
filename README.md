# Medicine Authentication System

A web application that allows Nigerian consumers to verify the authenticity of NAFDAC-registered medicines using barcode scanning or manual NAFDAC registration number entry.

**Repository:** [github.com/thetruesammyjay/medicine-auth-system](https://github.com/thetruesammyjay/medicine-auth-system)

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [File Structure](#file-structure)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Deployment](#deployment)
- [Environment Variables](#environment-variables)

---

## Overview

This system addresses drug counterfeiting in Nigeria by providing a fast, accessible verification tool. Users scan or enter a NAFDAC registration number and receive an instant verified or unverified result, along with drug details sourced from a locally synced NAFDAC registry.

---

## Architecture

### System Architecture

```mermaid
flowchart TD
    User([Consumer])

    subgraph Frontend["Frontend — React / Vite (Vercel)"]
        Scanner[Barcode Scanner\nZXing.js]
        ManualEntry[Manual Entry\nNAFDAC reg. number]
        ResultScreen[Result Display\nAuth status + details]
    end

    subgraph Backend["Backend — FastAPI (Hugging Face Spaces)"]
        Gateway[API Gateway\nAuth + rate limiting]
        VerifyService[Verification Service\nLookup + validate]
        ResultBuilder[Result Builder\nFormat response]
        SyncJob[NAFDAC Sync Job\nAPScheduler]
        Scraper[Scraper\nBeautifulSoup / httpx]
    end

    subgraph DataLayer["Data Layer"]
        Postgres[(PostgreSQL\nNeonDB)]
        Redis[(Redis Cache\nUpstash)]
    end

    NAFDACWeb[NAFDAC Website\nnafdac.gov.ng]

    User --> Scanner
    User --> ManualEntry
    Scanner --> Gateway
    ManualEntry --> Gateway
    Gateway --> VerifyService
    VerifyService --> Redis
    Redis -->|cache miss| Postgres
    VerifyService --> ResultBuilder
    ResultBuilder --> ResultScreen
    SyncJob --> Scraper
    Scraper --> NAFDACWeb
    Scraper --> Postgres
    SyncJob --> Redis
```

### Data Flow — Verification Request

```mermaid
sequenceDiagram
    participant U as Consumer
    participant FE as React Frontend
    participant API as FastAPI
    participant Cache as Redis
    participant DB as PostgreSQL (NeonDB)

    U->>FE: Scan barcode or enter NAFDAC number
    FE->>API: POST /api/v1/verify { identifier }
    API->>Cache: GET drug:{identifier}
    alt Cache hit
        Cache-->>API: Drug record
    else Cache miss
        API->>DB: SELECT * FROM drugs WHERE nafdac_number = ?
        DB-->>API: Drug record
        API->>Cache: SET drug:{identifier} TTL 1hr
    end
    API-->>FE: { verified, drug_name, manufacturer, status, expiry }
    FE-->>U: Display result
```

### NAFDAC Sync Flow

```mermaid
flowchart LR
    Scheduler[APScheduler\nCron job] --> Scraper
    Scraper[httpx + BeautifulSoup] --> NAFDAC[nafdac.gov.ng]
    NAFDAC --> Parser[Data parser\n+ normaliser]
    Parser --> Upsert[Upsert into\nPostgreSQL]
    Upsert --> Invalidate[Invalidate\nRedis cache]
```

---

## File Structure

```
medicine-auth-system/                   # Monorepo root
│
├── apps/
│   ├── web/                            # React + Vite frontend
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── assets/
│   │   │   ├── components/
│   │   │   │   ├── BarcodeScanner.tsx  # ZXing.js camera scanner
│   │   │   │   ├── ManualEntry.tsx     # NAFDAC number input form
│   │   │   │   ├── ResultCard.tsx      # Verification result display
│   │   │   │   └── StatusBadge.tsx     # Verified / unverified badge
│   │   │   ├── pages/
│   │   │   │   ├── Home.tsx
│   │   │   │   └── Result.tsx
│   │   │   ├── services/
│   │   │   │   └── api.ts              # API client (axios / fetch)
│   │   │   ├── hooks/
│   │   │   │   └── useScanner.ts       # Barcode scanner hook
│   │   │   ├── types/
│   │   │   │   └── drug.ts             # Drug record types
│   │   │   ├── App.tsx
│   │   │   └── main.tsx
│   │   ├── index.html
│   │   ├── vite.config.ts
│   │   ├── tsconfig.json
│   │   └── package.json
│   │
│   └── api/                            # FastAPI backend
│       ├── app/
│       │   ├── api/
│       │   │   └── v1/
│       │   │       ├── routes/
│       │   │       │   ├── verify.py   # POST /api/v1/verify
│       │   │       │   └── health.py   # GET /api/v1/health
│       │   │       └── __init__.py
│       │   ├── core/
│       │   │   ├── config.py           # Settings via pydantic-settings
│       │   │   ├── database.py         # NeonDB connection (asyncpg)
│       │   │   └── cache.py            # Redis client (upstash-redis)
│       │   ├── models/
│       │   │   └── drug.py             # SQLAlchemy models
│       │   ├── schemas/
│       │   │   └── drug.py             # Pydantic request/response schemas
│       │   ├── services/
│       │   │   ├── verification.py     # Core lookup + validation logic
│       │   │   └── sync/
│       │   │       ├── scraper.py      # httpx + BeautifulSoup scraper
│       │   │       ├── parser.py       # NAFDAC data normaliser
│       │   │       └── scheduler.py    # APScheduler cron config
│       │   └── main.py                 # FastAPI app entry point
│       ├── migrations/                 # Alembic migrations
│       │   ├── versions/
│       │   └── env.py
│       ├── tests/
│       │   ├── test_verify.py
│       │   └── test_scraper.py
│       ├── pyproject.toml              # uv project config
│       ├── uv.lock
│       └── README.md
│
├── packages/                           # Shared code (optional)
│   └── types/                          # Shared TypeScript types (if needed)
│
├── .github/
│   └── workflows/
│       ├── deploy-web.yml              # Vercel deployment
│       └── deploy-api.yml              # Hugging Face deployment
│
├── .env.example
├── .gitignore
└── README.md                           # This file
```

---

## Tech Stack

| Layer | Technology | Hosting |
|---|---|---|
| Frontend | React, Vite, TypeScript | Vercel |
| Backend | Python, FastAPI | Hugging Face Spaces |
| Database | PostgreSQL | NeonDB |
| Cache | Redis | Upstash |
| Python packaging | uv | — |
| Barcode scanning | ZXing.js (`@zxing/browser`) | — |
| Scraping | httpx, BeautifulSoup4 | — |
| Scheduling | APScheduler | — |
| DB migrations | Alembic | — |

---

## Getting Started

### Prerequisites

- Node.js 20+
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) installed globally
- A NeonDB database provisioned at [neon.tech](https://neon.tech)

### Frontend setup

```bash
cd apps/web
npm install
cp ../../.env.example .env.local
npm run dev
```

### Backend setup

```bash
cd apps/api

# Install dependencies using uv
uv sync

# Copy and fill in environment variables
cp ../../.env.example .env

# Run database migrations
uv run alembic upgrade head

# Start the dev server
uv run uvicorn app.main:app --reload --port 8000
```

### Running the sync job manually

```bash
cd apps/api
uv run python -m app.services.sync.scheduler --run-once
```

---

## Deployment

### Frontend — Vercel

```bash
# Install Vercel CLI
npm install -g vercel

# From the web app directory
cd apps/web
vercel login
vercel --prod
```

Set the following in your Vercel project environment variables:

```
VITE_API_BASE_URL=https://your-api.hf.space
```

### Backend — Hugging Face Spaces

The API is deployed as a Hugging Face Space using the Docker SDK.

```bash
# Install the Hugging Face CLI
pip install huggingface_hub

# Login
huggingface-cli login

# From the repo root
cd apps/api

# Create a new Space (first time only)
huggingface-cli repo create medicine-auth-api --type space --space-sdk docker

# Push to the Space
git remote add hf https://huggingface.co/spaces/thetruesammyjay/medicine-auth-api
git subtree push --prefix apps/api hf main
```

### Database — NeonDB

```bash
# Install the Neon CLI
npm install -g neonctl

# Login
neonctl auth

# Create a new project (first time only)
neonctl projects create --name medicine-auth

# List connection strings
neonctl connection-string --project-id <your-project-id>

# Run migrations against the production database
cd apps/api
DATABASE_URL=<neon-connection-string> uv run alembic upgrade head
```

---

## Environment Variables

Create a `.env` file in `apps/api/` and a `.env.local` in `apps/web/` based on `.env.example`.

```env
# Database (NeonDB)
DATABASE_URL=postgresql+asyncpg://user:password@host/dbname?sslmode=require

# Cache (Upstash Redis)
REDIS_URL=rediss://default:password@host:port

# App
SECRET_KEY=your-secret-key
ENVIRONMENT=development

# Frontend
VITE_API_BASE_URL=http://localhost:8000
```

---

## License

MIT License. See [LICENSE](./LICENSE) for details.
