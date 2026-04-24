import { useMemo, useState } from "react";
import { AlertBadge } from "../components/AlertBadge";
import { Card } from "../components/Card";
import { useDashboardStore } from "../store/useDashboardStore";

export function AlertesPage() {
  const alertsData = useDashboardStore((s) => s.alertsData);
  const fetchAlertsPage = useDashboardStore((s) => s.fetchAlertsPage);
  const [pageIndex, setPageIndex] = useState(0);
  const pageSize = 80;
  if (!alertsData) return <Card>Loading...</Card>;
  const rows = useMemo(() => [...alertsData.alerts].sort((a, b) => {
    if (a.severity !== b.severity) return a.severity === "CRITIQUE" ? -1 : 1;
    return a.timestamp < b.timestamp ? 1 : -1;
  }), [alertsData]);

  return (
    <Card>
      <h3 className="text-sm font-semibold mb-3">Alertes - Detection d'anomalies critiques</h3>
      <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
        <span>Total: {alertsData.total}</span>
        <div className="flex gap-2">
          <button
            className="px-2 py-1 border border-border rounded disabled:opacity-40"
            disabled={pageIndex === 0}
            onClick={async () => {
              const n = Math.max(0, pageIndex - 1);
              setPageIndex(n);
              await fetchAlertsPage(n * pageSize, pageSize);
            }}
          >
            Prev
          </button>
          <button
            className="px-2 py-1 border border-border rounded disabled:opacity-40"
            disabled={(pageIndex + 1) * pageSize >= alertsData.total}
            onClick={async () => {
              const n = pageIndex + 1;
              setPageIndex(n);
              await fetchAlertsPage(n * pageSize, pageSize);
            }}
          >
            Next
          </button>
        </div>
      </div>
      <div className="max-h-[520px] overflow-y-auto">
        <table className="w-full text-sm">
          <thead className="text-slate-400 sticky top-0 bg-panel">
            <tr>
              <th className="text-left p-2">Timestamp</th>
              <th className="text-left p-2">Capteur</th>
              <th className="text-left p-2">Valeur</th>
              <th className="text-left p-2">Seuil</th>
              <th className="text-left p-2">Sévérité</th>
              <th className="text-left p-2">Statut</th>
              <th className="text-left p-2">Recommandation</th>
              <th className="text-left p-2">Action</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r, idx) => (
              <tr key={`${r.timestamp}-${idx}`} className="border-t border-border">
                <td className="p-2">{r.timestamp}</td>
                <td className="p-2">{r.sensor}</td>
                <td className="p-2">{r.value.toFixed(2)}</td>
                <td className="p-2">{r.threshold}</td>
                <td className="p-2"><AlertBadge severity={r.severity} /></td>
                <td className="p-2 text-xs">{r.status ?? "NOUVEAU"}</td>
                <td className="p-2 text-xs text-slate-300">{r.related_failure || "Inspection terrain"}</td>
                <td className="p-2 text-xs text-slate-300">{r.action}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

