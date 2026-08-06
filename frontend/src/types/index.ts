export type RakeStatus =
  | "INCOMING"
  | "ON_SCHEDULE"
  | "DELAYED"
  | "UNLOADING"
  | "DEPARTED";

export interface Rake {
  id: string;
  rake_number: string;
  cargo_type: string;
  origin: string;
  destination: string;
  eta: string;
  current_location: string;
  delay_minutes: number;
  status: RakeStatus;
  avg_speed_kmph: number;
  distance_km: number;
}

export interface EtaEvent {
  id: string;
  rake_id: string;
  previous_eta?: string | null;
  new_eta: string;
  delay_minutes: number;
  alert_type: "EARLY" | "ON_TIME" | "DELAYED";
  source: string;
  created_at: string;
}

export interface KpiSummary {
  active_rakes: number;
  avg_eta_delta_min: number;
  yard_readiness: number;
  delayed_rakes: number;
}

export interface DashboardResponse {
  kpis: KpiSummary;
  incoming_rakes: Rake[];
  eta_timeline: EtaEvent[];
}