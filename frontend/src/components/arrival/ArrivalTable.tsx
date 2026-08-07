import { useState } from "react";
import { ChevronDown, ChevronUp, Loader2, Rocket } from "lucide-react";
import { useTickRake } from "@/hooks/useRakes";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { delayLabel, formatEta, fmtDistance, fmtProgress, fmtSpeed, fmtTonnage, fmtWagonCount } from "@/lib/utils";
import type { Rake, RakeStatus } from "@/types";

const statusVariant: Record<RakeStatus, "success" | "warning" | "destructive" | "secondary"> = {
  ON_SCHEDULE: "success",
  INCOMING: "secondary",
  DELAYED: "destructive",
  UNLOADING: "warning",
  DEPARTED: "secondary",
};

/**
 * Round 2 working component — Arrival Monitoring table with live GPS tracking.
 */
export function ArrivalTable({ data }: { data: Rake[] }) {
  const tick = useTickRake();
  const [openRake, setOpenRake] = useState<string | null>(null);

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead />
          <TableHead>Rake</TableHead>
          <TableHead>Plant / Cargo</TableHead>
          <TableHead>Live Position</TableHead>
          <TableHead>ETA</TableHead>
          <TableHead>Delay</TableHead>
          <TableHead>Wagons</TableHead>
          <TableHead>Progress</TableHead>
          <TableHead>Status</TableHead>
          <TableHead className="text-right">Feed</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {data.map((rake) => {
          const open = openRake === rake.id;
          return (
            <WagonRow
              key={rake.id}
              rake={rake}
              open={open}
              onToggle={() => setOpenRake(open ? null : rake.id)}
              tick={tick}
            />
          );
        })}
      </TableBody>
    </Table>
  );
}

function WagonRow({
  rake,
  open,
  onToggle,
  tick,
}: {
  rake: Rake;
  open: boolean;
  onToggle: () => void;
  tick: ReturnType<typeof useTickRake>;
}) {
  const busy = tick.isPending && tick.variables === rake.id;
  return (
    <>
      <TableRow>
        <TableCell>
          <Button variant="ghost" size="icon" onClick={onToggle} title="Wagon manifest">
            {open ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
          </Button>
        </TableCell>
        <TableCell>
          <span className="font-mono text-primary">{rake.rake_number}</span>
          <p className="text-[11px] text-muted-foreground">{rake.rake_type}</p>
        </TableCell>
        <TableCell>
          <p className="font-medium">{rake.plant?.name ?? rake.destination}</p>
          <p className="text-[11px] text-muted-foreground">{rake.cargo_type} · {rake.origin}</p>
        </TableCell>
        <TableCell>
          <p>{rake.current_location}</p>
          <p className="text-[11px] text-muted-foreground">
            {fmtSpeed(rake.avg_speed_kmph)} · {fmtDistance(rake.distance_km)} left
          </p>
        </TableCell>
        <TableCell className="tabular-nums">{formatEta(rake.eta)}</TableCell>
        <TableCell
          className={
            rake.delay_minutes > 0 ? "font-medium text-red-400" : "text-muted-foreground"
          }
        >
          {delayLabel(rake.delay_minutes)}
        </TableCell>
        <TableCell className="tabular-nums">
          {rake.wagons.length}
          <p className="text-[11px] text-muted-foreground">
            {fmtTonnage(rake.wagons.reduce((s, w) => s + w.tonnage, 0))}
          </p>
        </TableCell>
        <TableCell className="min-w-[110px]">
          <Progress value={rake.progress_percent} />
          <p className="mt-1 text-[11px] text-muted-foreground tabular-nums">
            {fmtProgress(rake.progress_percent)}
          </p>
        </TableCell>
        <TableCell>
          <Badge variant={statusVariant[rake.status]}>{rake.status}</Badge>
        </TableCell>
        <TableCell className="text-right">
          <Button
            variant="ghost"
            size="icon"
            disabled={busy}
            onClick={() => tick.mutate(rake.id)}
            title="Send one simulated GPS feed packet for this rake"
          >
            {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <Rocket className="h-4 w-4" />}
          </Button>
        </TableCell>
      </TableRow>
      {open && (
        <TableRow>
          <TableCell colSpan={10} className="bg-accent/30 p-4">
            <p className="mb-2 text-xs font-medium uppercase tracking-wide text-muted-foreground">
              Wagon manifest — {fmtWagonCount(rake.wagons.length)} wagons ·{" "}
              {fmtTonnage(rake.wagons.reduce((s, w) => s + w.tonnage, 0))} tonnes loaded
            </p>
            <div className="flex flex-wrap gap-1.5">
              {rake.wagons.map((w) => (
                <span
                  key={w.id}
                  className="rounded border border-border bg-card px-1.5 py-0.5 font-mono text-[11px] tabular-nums"
                >
                  {w.wagon_number}
                  <span className="text-muted-foreground"> · {fmtTonnage(w.tonnage)}</span>
                </span>
              ))}
            </div>
          </TableCell>
        </TableRow>
      )}
    </>
  );
}
