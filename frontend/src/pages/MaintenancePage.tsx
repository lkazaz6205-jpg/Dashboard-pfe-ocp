import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { Card } from "../components/Card";
import { useDashboardStore } from "../store/useDashboardStore";

export function MaintenancePage() {
  const alertsData = useDashboardStore((s) => s.alertsData);
  if (!alertsData) return <Card>Loading...</Card>;
  const issues = useMemo(() => alertsData.alerts.filter((a) => a.severity === "CRITIQUE"), [alertsData]);
  const byCause = useMemo(() => Object.entries(
    alertsData.alerts.reduce<Record<string, number>>((acc, r) => {
      acc[r.related_failure] = (acc[r.related_failure] ?? 0) + 1;
      return acc;
    }, {})
  ).map(([cause, count]) => ({ cause, count })), [alertsData]);

  return (
    <div className="space-y-4">
      <Card>
        <h3 className="font-semibold text-sm mb-2">Conditions critiques actuelles</h3>
        <ul className="text-sm space-y-1">
          {issues.length === 0 && <li>Aucune condition critique active.</li>}
          {issues.map((i, idx) => (
            <li key={`${i.timestamp}-${idx}`}>🔴 {i.sensor} ({i.value.toFixed(2)} &gt; {i.threshold})</li>
          ))}
        </ul>
      </Card>
      <Card>
        <h3 className="font-semibold text-sm mb-2">Pareto causes & priorite intervention</h3>
        <div className="h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byCause}>
              <CartesianGrid stroke="#17365f" strokeDasharray="3 3" />
              <XAxis dataKey="cause" hide />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#f59e0b" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>
      <Card>
        <h3 className="font-semibold text-sm mb-2">CBM aide a la decision (alerte -> panne -> action)</h3>
        <ul className="text-sm space-y-1">
          <li>IF temperature_huile high → Vérifier refroidissement</li>
          <li>IF pression_huile low → Vérifier pompe à huile</li>
          <li>IF niveau_huile low → Vérifier fuite / appoint</li>
          <li>Prioriser intervention sur les alertes critiques avec repetition > 3.</li>
        </ul>
      </Card>
    </div>
  );
}

