import { create } from "zustand";
import toast from "react-hot-toast";
import { fetchAlerts, fetchCharts, fetchSummary, uploadData } from "../services/api";
import { AlertsPayload, AppPage, ChartsPayload, SummaryPayload } from "../types";

type UploadStatus = { name: string; loaded: boolean; message: string };

interface DashboardState {
  page: AppPage;
  sourceTab: "SOURCES" | "CAPTEURS" | "SEUILS" | "PARETO" | "HUILE" | "PANNES";
  language: "EN" | "FR";
  theme: "dark" | "light";
  mode: "auto" | "upload";
  summaryData: SummaryPayload | null;
  chartsData: ChartsPayload | null;
  alertsData: AlertsPayload | null;
  loading: boolean;
  uploadLoading: boolean;
  uploadParseMs: number | null;
  now: string;
  fileStatuses: UploadStatus[];
  lastDataVersion: number;
  setPage: (p: AppPage) => void;
  setSourceTab: (tab: DashboardState["sourceTab"]) => void;
  setMode: (m: "auto" | "upload") => void;
  setLanguage: (l: "EN" | "FR") => void;
  setTheme: (t: "dark" | "light") => void;
  refresh: () => Promise<void>;
  refreshForPage: (page: AppPage) => Promise<void>;
  fetchAlertsPage: (offset: number, limit: number) => Promise<void>;
  upload: (files: { sensor?: File; failure?: File; thresholds?: File }) => Promise<void>;
}

export const useDashboardStore = create<DashboardState>((set, get) => ({
  page: "ACCUEIL",
  sourceTab: "SOURCES",
  language: "EN",
  theme: "dark",
  mode: "auto",
  summaryData: null,
  chartsData: null,
  alertsData: null,
  loading: false,
  uploadLoading: false,
  uploadParseMs: null,
  now: new Date().toLocaleTimeString(),
  fileStatuses: [],
  lastDataVersion: -1,
  setPage: (p) => set({ page: p }),
  setSourceTab: (tab) => set({ sourceTab: tab }),
  setMode: (m) => set({ mode: m }),
  setLanguage: (l) => set({ language: l }),
  setTheme: (theme) => {
    document.documentElement.dataset.theme = theme;
    set({ theme });
  },
  refreshForPage: async (page) => {
    set({ loading: true, now: new Date().toLocaleTimeString() });
    try {
      const summary = await fetchSummary();
      set((state) => {
        if (state.lastDataVersion === summary.data_version && state.summaryData) {
          return { loading: false, now: new Date().toLocaleTimeString() };
        }
        return {
          summaryData: summary,
          mode: summary.mode === "auto" ? "auto" : "upload",
          lastDataVersion: summary.data_version
        };
      });
      if (page === "ANALYSE" || page === "MAINTENANCE") {
        const charts = await fetchCharts({ max_points: 220 });
        set({ chartsData: charts });
        const alerts = await fetchAlerts({ limit: 120, offset: 0 });
        set({ alertsData: alerts });
      } else if (page === "ALERTES") {
        const alerts = await fetchAlerts({ limit: 200, offset: 0 });
        set({ alertsData: alerts });
      }
    } catch (e) {
      console.error(e);
      toast.error("Erreur de chargement dashboard");
    } finally {
      set({ loading: false });
    }
  },
  refresh: async () => {
    await get().refreshForPage(get().page);
  },
  fetchAlertsPage: async (offset, limit) => {
    try {
      const alerts = await fetchAlerts({ offset, limit });
      set({ alertsData: alerts });
    } catch (e) {
      console.error(e);
      toast.error("Erreur chargement alertes");
    }
  },
  upload: async (files) => {
    const fd = new FormData();
    fd.append("mode", get().mode);
    if (files.sensor) fd.append("sensor_values", files.sensor);
    if (files.failure) fd.append("failure_history", files.failure);
    if (files.thresholds) fd.append("thresholds", files.thresholds);
    try {
      set({ uploadLoading: true, uploadParseMs: null });
      const res = await uploadData(fd);
      set({ fileStatuses: res.files ?? [], uploadParseMs: res.parse_ms ?? null });
      toast.success("Fichiers traités");
      await get().refresh();
    } catch (e) {
      console.error(e);
      toast.error("Upload échoué");
    } finally {
      set({ uploadLoading: false });
    }
  }
}));

