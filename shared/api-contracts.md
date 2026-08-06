# Shared API Contracts

Canonical contract between frontend (Vite) and backend (FastAPI). Live docs: http://localhost:8000/docs

Base URL: `/api` (dev proxy `http://localhost:5173/api → http://localhost:8000/api`)

## Health

`GET /health` → `{"status": "ok", "app": "railwise-ai", "version": "0.2.0"}`

## Rakes (module 1 — live)

| Method | Path | Purpose |
|---|---|---|
| GET  | `/api/rakes` | list incoming rakes with fields below |
| GET  | `/api/rakes/{id}` | single rake |
| GET  | `/api/rakes/{id}/eta-events` | arrival-alert history |
| POST | `/api/rakes/{id}/tick` | advance simulated GPS/FOIS feed by one packet (status may change) |

Rake object:
```json
{
  "id": 1,
  "rake_number": "RW-8821",
  "origin": "Bokaro",
  "destination": "Yard GH-7",
  "current_location": "100 km trail",
  "eta": "2026-08-07T14:30:00+05:30",
  "delay_minutes": 45,
  "status": "DELAYED"
}
```
Statuses: `INCOMING | ON_SCHEDULE | DELAYED | UNLOADING | DEPARTED`

## Dashboard (module 1 — live)

`GET /api/dashboard`:
```json
{
  "kpis": { "active_rakes": 5, "avg_eta_delta_min": 18, "yard_readiness": 0.62, "delayed_rakes": 2 },
  "incoming_rakes": [ /* rake object */ ],
  "eta_timeline": [ { "id": 1, "source": "RW-8821", "alert_type": "DELAYED", "delay_minutes": 45, "created_at": "..." } ]
}
```

## Modules 2–4 (placeholders today)

- `GET /api/resources` — dummy resource inventory
- `POST /api/simulation/run` — `{"scenario_id": "...", "result": "TODO(dev) module 3"}`
- `GET /api/recommendation` — `{"message": "TODO(dev) module 4", ...}`

Additions for module 2 will target `POST /api/prep/plans`, module 3 `POST /api/simulation/run`
(real), module 4 `POST /api/decide`.

## Error shape

```json
{ "detail": "human readable message" }
```

`409` for conflicts (e.g. already stopped), `404` missing rake.

## Time format

All timestamps ISO-8601 with `+05:30` (IST). Frontend renders with `new Date(...)`.