# RailWise AI — Intelligent Rail Yard Planning & Decision Support

A Decision Support Layer **above** execution systems (e.g. Rake Guard).

RailWise AI does **not** control physical yard operations. It answers planning
questions *before* the rake arrives:

- When will the rake arrive?
- Is the yard ready?
- What happens if the ETA changes?
- Which preparation plan is best?

## Round 2 scope (IEEE Hackathon)

This starter ships **one fully working module** — **Arrival Monitoring** — plus
clean scaffolding and TODO placeholders for the other modules, so four developers
can work independently for the rest of the hackathon.

| Module              | Status |
|---------------------|--------|
| 1. Arrival Monitoring | ✅ Working (backend + frontend + tests) |
| 2. Preparation Engine | 📋 TODO placeholder |
| 3. Simulation Engine  | 📋 TODO placeholder (mock route) |
| 4. Decision Support   | 📋 TODO placeholder (mock route) |
| 5. Dashboard          | ✅ KPI cards + arrival table working |

> Everything is **mocked**. No AI models, no railway APIs, no PLC/OCR/ERP.

## Stack

- **Backend** — FastAPI, SQLAlchemy 2.0, Pydantic v2. Store: **PostgreSQL** (Neon cloud or local) with a **SQLite fallback** for zero-setup demos.
- **Frontend** — React 18 + Vite, TypeScript, Tailwind CSS, shadcn-style UI, TanStack Query.
- No Docker required (all local processes).

## Quick start

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -e ".[dev]"

copy .env.example .env            # pick a DATABASE_URL (default = SQLite)

uvicorn app.main:app --reload     # http://localhost:8000/docs
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev                       # http://localhost:5173  (proxies /api → :8000)
```

## Working demo (Arrival Monitoring)

Backend loads seed rakes from `shared/seed/rakes.json` on startup.
`GET /api/rakes` returns all simulated rakes; the frontend dashboard shows
KPI cards (active rakes, average ETA, yard readiness, delayed rakes) and an
**Arrival Monitoring table** (Rake Number · Current Location · ETA · Delay ·
Status). Use the **Advance simulated feed** button to feed a new synthetic
GPS packet and watch ETA/delay change.

## Docs

- `shared/api-contracts.md` — REST contract
- `docs/architecture.md` — module boundaries & data flow
- `docs/TODOs.md` — assignment of TODO modules to your 4 developers

## Tests

```bash
cd backend
.venv\Scripts\python -m pytest        # arrival-monitor tests
```

## Project layout

```
railwise-ai/
├─ backend/   FastAPI app (api, core, models, schemas, services/, database/, seed/)
├─ frontend/  React + Vite app
├─ shared/    seed data + API contracts
└─ docs/      architecture + TODOs
```