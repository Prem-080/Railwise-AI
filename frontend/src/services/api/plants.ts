import { api } from "@/lib/api";
import type { Plant } from "@/types";

export const plantsApi = {
  list: () => api.get<Plant[]>("/api/plants"),
};
