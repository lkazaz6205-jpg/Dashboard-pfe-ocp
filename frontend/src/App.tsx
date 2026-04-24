import { useEffect } from "react";
import { Toaster } from "react-hot-toast";
import { Layout } from "./components/Layout";
import { AccueilPage } from "./pages/AccueilPage";
import { AnalysePage } from "./pages/AnalysePage";
import { AlertesPage } from "./pages/AlertesPage";
import { MaintenancePage } from "./pages/MaintenancePage";
import { ParametresPage } from "./pages/ParametresPage";
import { useDashboardStore } from "./store/useDashboardStore";

export default function App() {
  const { page, refreshForPage, mode, loading, theme } = useDashboardStore();

  useEffect(() => {
    refreshForPage(page);
  }, [refreshForPage, page]);

  useEffect(() => {
    const id = setInterval(() => refreshForPage(page), mode === "auto" ? 3000 : 15000);
    return () => clearInterval(id);
  }, [refreshForPage, mode, page]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  return (
    <Layout>
      {loading && <div className="panel p-2 text-xs text-info">Loading sensor ingestion...</div>}
      {page === "ACCUEIL" && <AccueilPage />}
      {page === "ANALYSE" && <AnalysePage />}
      {page === "ALERTES" && <AlertesPage />}
      {page === "MAINTENANCE" && <MaintenancePage />}
      {page === "PARAMETRES" && <ParametresPage />}
      <Toaster position="bottom-right" />
    </Layout>
  );
}

