# RailWise AI — Backlog TODO

Not-yet-implemented items for Round 2. Modules are numbered; frontend shows placeholders.

## Backend (FastAPI)

### Module 2 — Preparation Engine
- [ ] `services/preparation_engine/preparation_plan.py`: implement `build_plan(...)`
  - `PrepPlan` SQLAlchemy model (`domain/models/prep_plan.py`) + Pydantic schema
  - plan output: unloading windows, crew/shift assignment per rake ETA, bin rows
- [ ] Route `POST /api/prep/plans` (return plan derived from arrival + resources)
- [ ] (nice-to-have) fold pending-action flags into decision engine

### Module 3 — Simulation Engine
- [ ] `services/simulation_engine` — given current rake state, generate "what-if" runs
- [ ] `POST /api/simulation/run` → `{ scenario_id, resume, score_var }`
- [ ] Scenario persistence table (SQLAlchemy model + migration)

### Module 4 — Decision Engine
- [ ] Score scenarios by simple heuristic; pick best
- [ ] Return `{ action: "...", confidence: 0.0, explanation: "..." }`
- [ ] Operator-ack endpoint to commit a recommendation

### Cross-cutting
- [ ] Async FOIS/GPS polling loop (`services/ingestion/`) to feed the arrival monitor
- [ ] Soft customer `tenant_id` filter on reads
- [ ] `POST /api/rakes/{id}/tick` batch mode (advance all demo rakes)

## Frontend (Vite + React)

- [ ] Dashboard cards for modules 2/3/4 (currently TODO placeholders)
- [ ] Rake detail drawer — sparkline of `/eta-events` per rake
- [ ] Per-rake "Advance Feed" button already wired (`useTickRake`); add confirmation UX
- [ ] Dark/light theme toggle (Tailwind `class` strategy already configured)

## Verification

- [ ] Optional `docker-compose.yml` (db/api/web) for judge demo
- [ ] Neon DB provisioning steps in README appendix
- [ ] Confirm `pytest` + `npm run build` green before each module PR

## Definition of Done (per module)

- SQLAlchemy model + schema + route + tests ✔
- Dashboard card wired to real endpoint ✔
- `ruff check` clean and `npm run build` green ✔