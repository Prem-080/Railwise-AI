import { useState } from "react";
import { ChevronDown, ChevronUp, Loader2, Rocket } from "lucide-react";
import { useTickRake } from "@/hooks/useRakes";
import { Button } from "@/components/ui/button";
import { fmtDistance, fmtSpeed, fmtTonnage, fmtWagonCount } from "@/lib/utils";
import type { Rake } from "@/types";
import "./journey.css";

type StagePoint = { station: string; km: number };

/**
 * RailOS-style yard control tower card — one rake per journey.
 * The train slides along the rake's route; nodes light green (passed),
 * amber (next station), and each stage shows its projected arrival time.
 */
export function RakeJourneyCard({ rake }: { rake: Rake }) {
  const tick = useTickRake();
  const busy = tick.isPending && tick.variables === rake.id;
  const [open, setOpen] = useState(false);

  const route = parseRoute(rake);
  const totalKm = route[0]?.km || 1;
  const progress = Math.max(0, Math.min(100, rake.progress_percent));
  const status = rake.status;

  const stages = route.map((p, i) => {
    const pctAt = totalKm > 0 ? (1 - p.km / totalKm) * 100 : 100;
    const done = progress > pctAt + 1;
    const active = !done && progress >= pctAt - 1;
    const state = done ? "done" : active ? "active" : "pending";
    return { ...p, i, state, pctAt };
  });

  const systems = systemStates(progress, status);

  return (
    <div className="journey">
      {/* identity strip */}
      <div className="rake-id">
        <div className="field">
          <label>Rake ID</label>
          <div className="val amber">#{rake.rake_number.replace("RW-", "")}</div>
        </div>
        <div className="field">
          <label>Cargo</label>
          <div className="val">
            {rake.cargo_type} — {fmtWagonCount(rake.wagons.length)} Wagons
          </div>
        </div>
        <div className="field">
          <label>Origin</label>
          <div className="val">{rake.origin}</div>
        </div>
        <div className="field">
          <label>Siding</label>
          <div className="val">{rake.destination}</div>
        </div>
        <div className="field">
          <label>Status</label>
          <div className={`val ${status === "UNLOADING" ? "green" : "amber"}`}>
            {statusLabel(status)}
          </div>
        </div>
        <div className="id-actions">
          {status !== "UNLOADING" && (
            <span className="dot-live" title="Live GPS feed" />
          )}
          <Button
            variant="ghost"
            size="sm"
            disabled={busy}
            onClick={() => tick.mutate(rake.id)}
            title="Send one simulated GPS feed packet for this rake"
            className="h-7 px-2"
          >
            {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Rocket className="h-3.5 w-3.5" />}
          </Button>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setOpen(!open)}
            title="Wagon manifest"
            className="h-7 px-2"
          >
            {open ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
            <span className="ml-1 text-[10px]">Wagons</span>
          </Button>
        </div>
      </div>

      {/* track */}
      <div className="track-wrap">
        <div className="track-label">
          Rake Journey — {rake.rake_number} · {fmtSpeed(rake.avg_speed_kmph)} ·{" "}
          {fmtDistance(rake.distance_km)} remaining
        </div>
        <div className="track">
          <div className="rail-line" />
          <div className="rail-line-fill" style={{ width: `${progress}%` }} />
          <div className="train" style={{ left: `${progress}%` }}>
            🚆
          </div>
          <div className="stages">
            {stages.map((s) => (
              <div key={s.i} className={`stage ${s.state}`}>
                <div className="node" />
                <div className="stage-name">{s.station}</div>
                <div className="stage-time">{stageTime(rake, s.pctAt)}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* connected systems */}
      <div className="sys-label">Connected Systems</div>
      <div className="systems">
        {systems.map((s) => (
          <div key={s.name} className={`sys-card${s.on ? " on" : ""}`}>
            <div className="sys-top">
              <div className="sys-name">{s.name}</div>
              <div className="light" />
            </div>
            <div className="sys-status">{s.on ? s.status : "Standby"}</div>
          </div>
        ))}
      </div>

      {/* wagon manifest */}
      {open && (
        <div className="manifest">
          <p className="mb-2 text-[10px] uppercase tracking-wider text-[var(--j-dim)]">
            Wagon manifest — {fmtWagonCount(rake.wagons.length)} wagons ·{" "}
            {fmtTonnage(rake.wagons.reduce((sum, w) => sum + w.tonnage, 0))} tonnes loaded
          </p>
          <div className="flex flex-wrap gap-1.5">
            {rake.wagons.map((w) => (
              <span key={w.id} className="manifest-tag">
                {w.wagon_number}
                <span style={{ color: "var(--j-faint)" }}> · {fmtTonnage(w.tonnage)}</span>
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function parseRoute(rake: Rake): StagePoint[] {
  const points = rake.route_points?.length
    ? [...rake.route_points].sort((a, b) => b.km - a.km)
    : [
        { station: rake.origin, km: rake.distance_km || 100 },
        { station: rake.destination, km: 0 },
      ];
  if (points.length === 1) {
    points.push({ station: rake.destination, km: 0 });
  }
  return points;
}

function statusLabel(status: Rake["status"]): string {
  switch (status) {
    case "UNLOADING":
      return "Unloading";
    case "DEPARTED":
      return "Dispatched";
    case "DELAYED":
      return "Delayed";
    case "ON_SCHEDULE":
      return "On Schedule";
    default:
      return "In Progress";
  }
}

const SYSTEM_BANDS: { name: string; status: string; at: number }[] = [
  { name: "Security Gate", status: "Gate Open", at: 8 },
  { name: "Weighbridge", status: "Weighing", at: 30 },
  { name: "Tippler PLC", status: "Unloading", at: 55 },
  { name: "ERP / SAP", status: "Syncing", at: 78 },
  { name: "IR Dispatch", status: "Notified", at: 95 },
];

function systemStates(progress: number, status: Rake["status"]) {
  const done = status === "UNLOADING" || status === "DEPARTED";
  return SYSTEM_BANDS.map((s) => ({
    ...s,
    on: done || progress >= s.at,
  }));
}

function stageTime(rake: Rake, pctAt: number): string {
  const eta = rake.eta ? new Date(rake.eta) : null;
  if (!eta) return "";
  const speed = Math.max(rake.avg_speed_kmph || 1, 1);
  const route = parseRoute(rake);
  const totalKm = route[0]?.km || 1;
  const kmAt = totalKm * (1 - pctAt / 100);
  const projected = new Date(eta.getTime() - (kmAt / speed) * 3600_000);
  return projected.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false });
}

export function RakeJourneyBoard({ data }: { data: Rake[] }) {
  return (
    <div className="space-y-4">
      {data.map((rake) => (
        <RakeJourneyCard key={rake.id} rake={rake} />
      ))}
    </div>
  );
}
