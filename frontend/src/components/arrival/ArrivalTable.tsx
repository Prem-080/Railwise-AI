import { Loader2, Rocket } from "lucide-react";
import { useTickRake } from "@/hooks/useRakes";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { delayLabel, formatEta } from "@/lib/utils";
import type { Rake, RakeStatus } from "@/types";

const statusVariant: Record<RakeStatus, "success" | "warning" | "destructive" | "secondary"> = {
  ON_SCHEDULE: "success",
  INCOMING: "secondary",
  DELAYED: "destructive",
  UNLOADING: "warning",
  DEPARTED: "secondary",
};

/**
 * Round 2 working component — Arrival Monitoring table.
 * Data comes from FastAPI GET /api/rakes via TanStack Query.
 */
export function ArrivalTable({ data }: { data: Rake[] }) {
  const tick = useTickRake();
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Rake Number</TableHead>
          <TableHead>Origin → Destination</TableHead>
          <TableHead>Current Location</TableHead>
          <TableHead>ETA</TableHead>
          <TableHead>Delay</TableHead>
          <TableHead>Status</TableHead>
          <TableHead className="text-right">Feed</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {data.map((rake) => (
          <TableRow key={rake.id}>
            <TableCell className="font-mono text-primary">{rake.rake_number}</TableCell>
            <TableCell className="text-muted-foreground">
              {rake.origin} → {rake.destination}
            </TableCell>
            <TableCell>
              <span className="inline-flex items-center gap-1.5">
                <span className="h-1.5 w-1.5 rounded-full bg-primary" />
                {rake.current_location}
              </span>
            </TableCell>
            <TableCell className="tabular-nums">{formatEta(rake.eta)}</TableCell>
            <TableCell
              className={
                rake.delay_minutes > 0 ? "font-medium text-red-400" : "text-muted-foreground"
              }
            >
              {delayLabel(rake.delay_minutes)}
            </TableCell>
            <TableCell>
              <Badge variant={statusVariant[rake.status]}>{rake.status}</Badge>
            </TableCell>
            <TableCell className="text-right">
              <Button
                variant="ghost"
                size="icon"
                disabled={tick.isPending && tick.variables === rake.id}
                onClick={() => tick.mutate(rake.id)}
                title="Send one simulated GPS feed packet for this rake"
              >
                {tick.isPending && tick.variables === rake.id ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Rocket className="h-4 w-4" />
                )}
              </Button>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}