import { useQuery } from "@tanstack/react-query";
import { dashboardApi } from "@/services/api/dashboard";

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: () => dashboardApi.get(),
    refetchInterval: 20_000,
  });
}