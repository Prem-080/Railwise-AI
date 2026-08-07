import { useState } from "react";
import { Clock, Gauge, TriangleAlert, Truck, FastForward } from "lucide-react";
import { RakeJourneyBoard } from "@/components/arrival/RakeJourneyCard";
import { KpiCard } from "@/components/dashboard/KpiCard";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { delayLabel, delayLabelCompact, fmtNumber, fmtTonnageKpi } from "@/lib/utils";
import { useDashboard } from "@/hooks/useDashboard";
import { useAdvanceFleet } from "@/hooks/useAdvanceFleet";
import type { PlantKpi } from "@/types";

export function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();
  const advance = useAdvanceFleet();
  const [plantCode, setPlantCode] = useState<string>("ALL");

  if (isLoading) {
    return <p className="text-muted-foreground">Loading live yard feed…</p>;
  }
  if (isError || !data) {
    return (
      <p className="text-red-400">
        Could not reach the backend. Start it with{" "}
        <code className="rounded bg-secondary px-1">uvicorn app.main:app --reload</code> in{" "}
        <code>backend/</code>.
      </p>
    );
  }

  const { kpis, plants, incoming_rakes, eta_timeline } = data;
  const filtered =
    plantCode === "ALL" ? incoming_rakes : incoming_rakes.filter((r) => r.plant?.code === plantCode);

  return (
    <div className="space-y-6">
      {/* Top KPI cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-6">
        <KpiCard label="Active Rakes" value={String(kpis.active_rakes)} icon={<Truck className="h-4 w-4 text-primary" />} />
        <KpiCard label="Wagons in Transit" value={fmtNumber(kpis.wagons_in_transit)} icon={<Truck className="h-4 w-4 text-primary" />} sub="freight wagons on the move" />
        <KpiCard label="Tonnes En Route" value={fmtTonnageKpi(kpis.tonnage_in_transit)} icon={<Gauge className="h-4 w-4 text-primary" />} />
        <KpiCard label="Avg ETA Drift" value={delayLabelCompact(kpis.avg_eta_delta_min)} icon={<Clock className="h-4 w-4 text-primary" />} />
        <KpiCard label="Yard Readiness" value={`${Math.round(kpis.yard_readiness)}%`} icon={<Gauge className="h-4 w-4 text-primary" />} sub="TODO(module 2): from Prep Engine" />
        <KpiCard
          label="Delayed Rakes"
          value={String(kpis.delayed_rakes)}
          icon={<TriangleAlert className="h-4 w-4 text-red-400" />}
          accent={kpis.delayed_rakes > 0 ? "text-red-400" : undefined}
        />
      </div>

      {/* Plant overview */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {plants.map((p) => (
          <PlantCard
            key={p.code}
            plant={p}
            selected={plantCode === p.code}
            onClick={() => setPlantCode(plantCode === p.code ? "ALL" : p.code)}
          />
        ))}
      </div>

      {/* Feed controls */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold">Incoming Rakes{plantCode !== "ALL" && ` — ${plantCode}`}</h2>
          <p className="text-xs text-muted-foreground">
            {filtered.length} rake(s) · live simulated FOIS feed · click a rake's rocket to send one GPS packet
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs text-muted-foreground">Advance fleet clock:</span>
          {[15, 30, 60].map((m) => (
            <Button
              key={m}
              size="sm"
              variant="outline"
              disabled={advance.isPending}
              onClick={() => advance.mutate(m)}
            >
              <FastForward className="h-3.5 w-3.5" />
              {m} min
            </Button>
          ))}
          {advance.isPending && <span className="text-xs text-muted-foreground">moving…</span>}
        </div>
      </div>

      {/* Working component: Arrival Monitoring table */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle>Live Tracking Board</CardTitle>
          <CardDescription>
            Every rake is simulated along its route — speed, section, ETA drift and arrivals are
            computed from the tracking feed
          </CardDescription>
        </CardHeader>
        <CardContent>
          <RakeJourneyBoard data={filtered} />
        </CardContent>
      </Card>

      {/* ETA update timeline */}
      <Card>
        <CardHeader>
          <CardTitle>ETA Updates</CardTitle>
          <CardDescription>Arrival alerts emitted by the monitor</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2">
          {eta_timeline.length === 0 && (
            <p className="text-sm text-muted-foreground">No ETA changes yet.</p>
          )}
          {eta_timeline.slice(0, 8).map((e) => (
            <div
              key={e.id}
              className="flex items-center justify-between rounded-md border border-border px-3 py-2 text-sm"
            >
              <span className="text-muted-foreground">{e.source}</span>
              <span className="font-medium">
                {e.alert_type === "DELAYED" ? "Delayed" : e.alert_type === "EARLY" ? "Early" : "On time"}{" "}
                · {delayLabel(e.delay_minutes)}
              </span>
              <span className="text-xs text-muted-foreground">
                {new Date(e.created_at).toLocaleTimeString("en-IN")}
              </span>
            </div>
          ))}
        </CardContent>
      </Card>

      {/* TODO(module 2/3/4): Preparation Checklist card, Scenario compare, Recommendation card */}
      <p className="text-xs text-muted-foreground">
        TODO(module 2): Preparation Checklist · TODO(module 3): Simulation compare ·{" "}
        TODO(module 4): Recommendation card
      </p>
    </div>
  );
}

function PlantCard({
  plant,
  selected,
  onClick,
}: {
  plant: PlantKpi;
  selected: boolean;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`rounded-xl border p-4 text-left transition-colors ${
        selected ? "border-primary bg-primary/10" : "border-border bg-card hover:border-primary/50"
      }`}
    >
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-sm font-semibold">{plant.name}</p>
          <p className="text-[11px] text-muted-foreground">{plant.cargo_type}</p>
        </div>
        <Badge variant={plant.delayed_rakes > 0 ? "warning" : "secondary"}>
          {plant.rakes_inbound} rakes
        </Badge>
      </div>
      <div className="mt-3 grid grid-cols-3 gap-2 text-center">
        <div>
          <p className="text-lg font-bold tabular-nums">{fmtNumber(plant.wagons_inbound)}</p>
          <p className="text-[10px] text-muted-foreground">wagons</p>
        </div>
        <div>
          <p className="text-lg font-bold tabular-nums">{fmtTonnageKpi(plant.tonnage_inbound)}</p>
          <p className="text-[10px] text-muted-foreground">tonnes</p>
        </div>
        <div>
          <p className="text-lg font-bold tabular-nums text-amber-400">{plant.delayed_rakes}</p>
          <p className="text-[10px] text-muted-foreground">delayed</p>
        </div>
      </div>
      {plant.earliest_eta && (
        <p className="mt-2 text-[11px] text-muted-foreground">
          Earliest ETA: {new Date(plant.earliest_eta).toLocaleTimeString("en-IN")}
        </p>
      )}
    </button>
  );
}
