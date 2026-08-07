import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatEta(value?: string | null): string {
  if (!value) return "—";
  return new Date(value).toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function delayLabel(minutes: number): string {
  if (minutes === 0) return "On time";
  const h = Math.floor(Math.abs(minutes) / 60);
  const m = Math.abs(minutes) % 60;
  const sign = minutes > 0 ? "+" : "−";
  return `${sign}${h ? `${h}h ` : ""}${m}m`;
}

/** Compact form for narrow KPI cards: +1h · −3h · +25m (avoids overflow) */
export function delayLabelCompact(minutes: number): string {
  if (minutes === 0) return "On time";
  const sign = minutes > 0 ? "+" : "−";
  const abs = Math.abs(minutes);
  const h = Math.floor(abs / 60);
  const m = Math.round(abs % 60);
  if (h > 0 && m > 0) return `${sign}${h}h ${m}m`;
  if (h > 0) return `${sign}${h}h`;
  return `${sign}${m}m`;
}

/** Specified decimal places per value type */
export const fmtSpeed = (v: number) => `${v.toFixed(1)} km/h`; // 1 decimal
export const fmtDistance = (v: number) => `${v.toFixed(1)} km`; // 1 decimal
export const fmtProgress = (v: number) => `${v.toFixed(1)}%`; // 1 decimal
export const fmtTonnage = (v: number) => `${v.toFixed(1)} t`; // 1 decimal (wagon/manifest level)
export const fmtTonnageKpi = (v: number) => `${v.toFixed(0)} t`; // 0 decimals (KPIs, thousands)
export const fmtNumber = (v: number) => v.toLocaleString("en-IN"); // thousands separators
export const fmtWagonCount = (v: number) => String(v); // integers only