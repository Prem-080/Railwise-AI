import { useQuery } from "@tanstack/react-query";
import { plantsApi } from "@/services/api/plants";

export function usePlants() {
  return useQuery({
    queryKey: ["plants"],
    queryFn: () => plantsApi.list(),
    staleTime: 5 * 60_000,
  });
}
