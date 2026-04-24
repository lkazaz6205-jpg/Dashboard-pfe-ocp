export type AppPage = "ACCUEIL" | "ANALYSE" | "ALERTES" | "MAINTENANCE" | "PARAMETRES";

export interface SensorRow {
  timestamp: string;
  temperature_huile: number;
  pression_huile: number;
  niveau_huile: number;
  engine_hours: number;
}

export interface AlertRow {
  timestamp: string;
  sensor: string;
  value: number;
  threshold: number;
  severity: "CRITIQUE" | "WARNING";
  related_failure: string;
  action: string;
  status?: "NOUVEAU" | "EN_COURS" | "RESOLU";
}

export interface DashboardPayload {
  mode: string;
  source_name: string;
  data_version: number;
  summary: {
    critical_alerts: number;
    warning_alerts: number;
    last_anomaly: string | null;
    most_affected_sensor: string;
  };
  engine_health: {
    score: number;
    status: "NORMAL" | "WARNING" | "CRITICAL";
  };
  series: SensorRow[];
  alerts: AlertRow[];
  thresholds: { sensor: string; warning_threshold: number; critical_threshold: number; direction?: string }[];
  failure_history: Array<Record<string, unknown>>;
  meta?: {
    total_series_rows: number;
    returned_series_rows: number;
    alerts_returned: number;
  };
}

export interface SummaryPayload {
  mode: string;
  source_name: string;
  data_version: number;
  summary: DashboardPayload["summary"];
  engine_health: DashboardPayload["engine_health"];
}

export interface ChartsPayload {
  source_name: string;
  data_version: number;
  series: SensorRow[];
  thresholds: DashboardPayload["thresholds"];
  meta?: {
    total_series_rows: number;
    returned_series_rows: number;
  };
}

export interface AlertsPayload {
  source_name: string;
  data_version: number;
  total: number;
  limit: number;
  offset: number;
  alerts: AlertRow[];
}
