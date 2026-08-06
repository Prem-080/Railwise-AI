import { Clock, Gauge, TriangleAlert, Truck } from "lucide-react";
import { ArrivalTable } from "@/components/arrival/ArrivalTable";
import { KpiCard } from "@/components/dashboard/KpiCard";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { delayLabel } from "@/lib/utils";
import { useDashboard } from "@/hooks/useDashboard";

export function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();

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

  const { kpis, incoming_rakes, eta_timeline } = data;

  return (
    <div className="space-y-6">
      {/* Top KPI cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="Active Rakes"
          value={String(kpis.active_rakes)}
          icon={<Truck className="h-4 w-4 text-primary" />}
        />
        <KpiCard
          label="Average ETA Drift"
          value={delayLabel(kpis.avg_eta_delta_min)}
          icon={<Clock className="h-4 w-4 text-primary" />}
        />
        <KpiCard
          label="Yard Readiness"
          value={`${Math.round(kpis.yard_readiness)}%`}
          icon={<Gauge className="h-4 w-4 text-primary" />}
          sub="TODO(module 2): live readiness from Preparation Engine"
        />
        <KpiCard
          label="Delayed Rakes"
          value={String(kpis.delayed_rakes)}
          icon={<TriangleAlert className="h-4 w-4 text-red-400" />}
          accent={kpis.delayed_rakes > 0 ? "text-red-400" : undefined}
        />
      </div>

      {/* Working component: Arrival Monitoring table */}
      <Card>
        <CardHeader>
          <CardTitle>Incoming Rakes</CardTitle>
          <CardDescription>
            Live simulated FOIS feed · use the rocket to advance one GPS packet per rake
          </CardDescription>
        </CardHeader>
        <CardContent>
          <ArrivalTable data={incoming_rakes} />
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