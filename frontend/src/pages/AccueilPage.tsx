import { Card } from "../components/Card";
import { useDashboardStore } from "../store/useDashboardStore";

export function AccueilPage() {
  const summaryData = useDashboardStore((s) => s.summaryData);
  const sourceTab = useDashboardStore((s) => s.sourceTab);
  if (!summaryData) return <Card>Loading...</Card>;
  const summary = summaryData.summary;

  return (
    <div className="space-y-4">
      <Card className="p-6">
        <div className="grid lg:grid-cols-2 gap-4 items-center">
          <div>
            <div className="text-xs text-[var(--accent)] mb-2">MainVision - Digital Twin V1</div>
            <h1 className="text-4xl font-bold leading-tight">Cockpit de fiabilite moteur</h1>
            <p className="text-muted mt-2">AI-powered Digital Twin for Heavy Loader Engine Reliability</p>
            <div className="grid grid-cols-3 gap-2 mt-4 text-sm">
              <div className="panel-soft p-2">Detecte</div>
              <div className="panel-soft p-2">Priorise</div>
              <div className="panel-soft p-2">Interprete</div>
            </div>
            <div className="mt-3 text-xs text-muted">
              Source active: {sourceTab} · Capteur impacte: {summary.most_affected_sensor}
            </div>
          </div>
          <div className="panel-soft p-2">
            <img src="/assets/chargeuse.png" alt="Chargeuse CAT 994F" className="w-full h-60 object-contain" />
          </div>
        </div>
      </Card>

      <div className="grid md:grid-cols-4 gap-3">
        <Card><div className="text-xs text-muted">Sante moteur</div><div className="text-3xl font-semibold">{summaryData.engine_health.score}/100</div></Card>
        <Card><div className="text-xs text-muted">Dernieres alertes</div><div className="text-3xl font-semibold">{summary.critical_alerts + summary.warning_alerts}</div></Card>
        <Card><div className="text-xs text-muted">Statut ingestion</div><div className="text-3xl font-semibold">{summaryData.data_version}</div><div className="text-xs text-muted">imports</div></Card>
        <Card><div className="text-xs text-muted">CBM</div><div className="text-3xl font-semibold">V2</div><div className="text-xs text-muted">coming soon</div></Card>
      </div>

      <Card>
        <div className="text-sm font-semibold mb-2">Sources de donnees - {sourceTab}</div>
        <div className="grid md:grid-cols-3 gap-2 text-sm">
          <div className="panel-soft p-3">Import capteurs (CSV / Excel / JSON)</div>
          <div className="panel-soft p-3">Import seuils et mapping colonnes</div>
          <div className="panel-soft p-3">Import historique pannes / Pareto</div>
          <div className="panel-soft p-3">Historique imports et persistance locale</div>
          <div className="panel-soft p-3">Validation schema et qualite des colonnes</div>
          <div className="panel-soft p-3">Module oil-analysis-integration (API future)</div>
        </div>
      </Card>
    </div>
  );
}

