import { api } from "@/lib/api";
import type { EtaEvent, Rake, RakeStatus } from "@/types";

export interface TickResult {
  packet: { current_location: string; eta: string };
  alert: string | null;
  new_status: RakeStatus;
  new_eta: string;
}

export const rakesApi = {
  list: (status?: string) =>
    api.get<Rake[]>(`/api/rakes${status ? `?status=${status}` : ""}`),
  get: (id: string) => api.get<Rake>(`/api/rakes/${id}`),
  etaEvents: (id: string) => api.get<EtaEvent[]>(`/api/rakes/${id}/eta-events`),
  tick: (id: string) => api.post<TickResult>(`/api/rakes/${id}/tick`),
};