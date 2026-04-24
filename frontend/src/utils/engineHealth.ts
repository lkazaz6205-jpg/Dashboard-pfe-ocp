import { DashboardPayload } from "../types";

export function healthColor(status: DashboardPayload["engine_health"]["status"]): string {
  if (status === "CRITICAL") return "text-critical";
  if (status === "WARNING") return "text-warning";
  return "text-ok";
}

