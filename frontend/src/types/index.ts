export type RakeStatus =
  | "INCOMING"
  | "ON_SCHEDULE"
  | "DELAYED"
  | "UNLOADING"
  | "DEPARTED";

export interface Plant {
  id: string;
  code: string;
  name: string;
  location: string;
  cargo_type: string;
  siding_count: number;
  capacity_wagons: number;
  unload_rate_wph: number;
}

export interface Wagon {
  id: string;
  rake_id: string;
  wagon_number: string;
  position: number;
  wagon_type: string;
  cargo_type: string;
  tonnage: number;
  loaded: boolean;
}

export interface Rake {
  id: string;
  rake_number: string;
  rake_type: string;
  cargo_type: string;
  origin: string;
  destination: string;
  eta: string;
  current_location: string;
  delay_minutes: number;
  status: RakeStatus;
  avg_speed_kmph: number;
  distance_km: number;
  progress_percent: number;
  last_track_at: string | null;
  route_points: { station: string; km: number }[] | null;
  plant: Plant | null;
  wagons: Wagon[];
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
  wagons_in_transit: number;
  tonnage_in_transit: number;
}

export interface PlantKpi {
  code: string;
  name: string;
  cargo_type: string;
  rakes_inbound: number;
  wagons_inbound: number;
  tonnage_inbound: number;
  delayed_rakes: number;
  earliest_eta: string | null;
}

export interface DashboardResponse {
  kpis: KpiSummary;
  plants: PlantKpi[];
  incoming_rakes: Rake[];
  eta_timeline: EtaEvent[];
}

export interface AdvanceResult {
  advanced_minutes: number;
  rakes_processed: number;
  arrivals: number;
  alerts: string[];
}
