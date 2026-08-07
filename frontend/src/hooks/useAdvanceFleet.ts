import { useMutation, useQueryClient } from "@tanstack/react-query";
import { rakesApi } from "@/services/api/rakes";

export function useAdvanceFleet() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (minutes: number) => rakesApi.advanceFleet(minutes),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["rakes"] });
      void qc.invalidateQueries({ queryKey: ["dashboard"] });
      void qc.invalidateQueries({ queryKey: ["eta-events"] });
    },
  });
}
