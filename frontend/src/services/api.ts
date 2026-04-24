import axios from "axios";
import { AlertsPayload, ChartsPayload, DashboardPayload, SummaryPayload } from "../types";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000"
});

export async function fetchDashboard(params?: { max_points?: number; alerts_limit?: number }): Promise<DashboardPayload> {
  const { data } = await api.get<DashboardPayload>("/api/dashboard", { params });
  return data;
}

export async function fetchSummary(): Promise<SummaryPayload> {
  const { data } = await api.get<SummaryPayload>("/api/summary");
  return data;
}

export async function fetchCharts(params?: { max_points?: number }): Promise<ChartsPayload> {
  const { data } = await api.get<ChartsPayload>("/api/charts", { params });
  return data;
}

export async function fetchAlerts(params?: { limit?: number; offset?: number }): Promise<AlertsPayload> {
  const { data } = await api.get<AlertsPayload>("/api/alerts", { params });
  return data;
}

export async function uploadData(formData: FormData) {
  const { data } = await api.post("/api/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
}

