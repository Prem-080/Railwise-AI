import { api } from "@/lib/api";
import type { Rake, AdvanceResult } from "@/types";

export const rakesApi = {
  list: (params?: { status?: string; plant?: string }) => {
    const qs = new URLSearchParams();
    if (params?.status) qs.set("status", params.status);
    if (params?.plant) qs.set("plant", params.plant);
    const suffix = qs.toString() ? `?${qs}` : "";
    return api.get<Rake[]>(`/api/rakes${suffix}`);
  },
  detail: (id: string) => api.get<Rake>(`/api/rakes/${id}`),
  etaEvents: (rakeId: string) => api.get(`/api/rakes/${rakeId}/eta-events`),
  tick: (id: string) => api.post<Record<string, unknown>>(`/api/rakes/${id}/tick`),
  advanceFleet: (minutes: number) =>
    api.post<AdvanceResult>(`/api/simulation/advance?minutes=${minutes}`),
};
