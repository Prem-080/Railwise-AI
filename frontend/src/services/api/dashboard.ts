import { api } from "@/lib/api";
import type { DashboardResponse } from "@/types";

export const dashboardApi = {
  get: () => api.get<DashboardResponse>("/api/dashboard"),
};