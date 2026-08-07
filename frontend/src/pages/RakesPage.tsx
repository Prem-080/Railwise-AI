import { RakeJourneyBoard } from "@/components/arrival/RakeJourneyCard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useRakes } from "@/hooks/useRakes";

export function RakesPage() {
  const { data, isLoading, isError } = useRakes();

  if (isLoading) {
    return <p className="text-muted-foreground">Loading rake list…</p>;
  }
  if (isError || !data) {
    return (
      <p className="text-red-400">
        Could not reach the backend. Start it with uvicorn in backend/.
      </p>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>All Incoming Rakes</CardTitle>
      </CardHeader>
      <CardContent>
        <RakeJourneyBoard data={data} />
      </CardContent>
    </Card>
  );
}