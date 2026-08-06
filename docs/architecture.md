# RailWise AI — Architecture (Round 2)

Skeleton architecture for the IEEE Hackathon **Round 2** deliverable. The system
takes live rake/arrival telemetry, computes yard readiness, simulates scenarios,
and recommends an unloading plan for a container/coal rake yard.

```
raw feeds                 services (Rule-based MVP)           APIs                 UI
                       ┌──────────────────────────┐
 FOIS / GPS feed ─────▶ │ 1. Arrival Monitor  (OK)│─┐
                       │ 2. Preparation      (TODO)│ │  GET /api/rakes        React + Vite
                       │ 3. Simulation       (TODO)│─┼─▶ GET /api/dashboard ──▶  Dashboard
                       │ 4. Decision         (TODO)│ │  (REST + OpenAPI /docs)  Arrival table
                       └──────────────────────────┘─┘
                                        model (SQLAlchemy ORM, Postgres / SQLite fallback)
```

## Tech stack
- **Backend**: FastAPI (Python 3.11), SQLAlchemy 2, Pydantic v2
- **DB**: Neon PostgreSQL (dev); SQLite fallback via `DATABASE_URL`
- **Frontend**: React 18 + Vite + TypeScript + Tailwind CSS (+ shadcn-style local UI)
- **Shared**: `shared/seed/*.json` fixtures, `shared/api-contracts.md` (sources of truth)

## Folder layout

```
backend/app
  core/config.py         # pydantic-settings (DATABASE_URL, CORS_ORIGINS, SEED env)
  database/              # engine, session, seed bootstrap
  domain/models/         # Rake, EtaEvent, Resource, Recommendation
  domain/schemas/        # Pydantic request/response shapes
  services/
    arrival_monitor/     # WORKING — module 1
    preparation_engine/  # TODO — module 2 (raises NotImplementedError)
    simulation_engine/   # TODO — module 3 (docstring only)
    decision_engine/     # TODO — module 4 (docstring only)
  api/routes/            # rakes.py, dashboard.py, placeholder.py
  main.py                # FastAPI app
frontend/src/
  services/api/          # axios + tRPC-style hooks
  components/*           # layout, dashboard, arrival
  pages/DashboardPage.tsx
shared/
  seed/                  # rakes.json, resources.json
  api-contracts.md
```

## Data model (MVP)

- `rakes` — moving wagon-consists into the yard (number, origin, dest, ETA, delay, status)
- `eta_events` — arrival-alert log produced by the arrival monitor
- `resource_warnings` — (module 2 TODO) equipment availability
  
## Module ownership (4 devs)

1. Arrival monitoring — **done** (service + simulator + API + table)
2. Preparation — implement `build_plan(...)`; add prep table + endpoint; card on dashboard
3. Simulation — implement scenario engine; card
4. Recommendation — implement decision heuristic; card

## Conventions

- REST under `/api`; dev proxy `/api → :8000`
- Every new model = SQLAlchemy table + Pydantic schema + route + seed
- Tests live in `backend/tests`, run `python -m pytest`
- `ruff` for lint/format; frontend `npm run build` runs `tsc -b`