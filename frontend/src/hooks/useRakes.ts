import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { rakesApi } from "@/services/api/rakes";

export function useRakes(status?: string) {
  return useQuery({
    queryKey: ["rakes", status],
    queryFn: () => rakesApi.list(status),
  });
}

export function useEtaEvents(rakeId: string) {
  return useQuery({
    queryKey: ["eta-events", rakeId],
    queryFn: () => rakesApi.etaEvents(rakeId),
    enabled: Boolean(rakeId),
  });
}

export function useTickRake() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => rakesApi.tick(id),
    onSuccess: (_data, id) => {
      void qc.invalidateQueries({ queryKey: ["rakes"] });
      void qc.invalidateQueries({ queryKey: ["dashboard"] });
      void qc.invalidateQueries({ queryKey: ["eta-events", id] });
    },
  });
}