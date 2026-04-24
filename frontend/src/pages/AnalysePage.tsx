import { memo, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { Card } from "../components/Card";
import { ChartContainer } from "../components/ChartContainer";
import { useDashboardStore } from "../store/useDashboardStore";
import { healthColor } from "../utils/engineHealth";

export const AnalysePage = memo(function AnalysePage() {
  const summaryData = useDashboardStore((s) => s.summaryData);
  const chartsData = useDashboardStore((s) => s.chartsData);
  const alertsData = useDashboardStore((s) => s.alertsData);
  const [selectedSensor, setSelectedSensor] = useState<"temperature_huile" | "pression_huile" | "niveau_huile">("temperature_huile");
  if (!summaryData || !chartsData || !alertsData) return <Card>Loading...</Card>;

  const { rows, anomalyMap, bySensor, anomalyTimeline, byMonth } = useMemo(() => {
    const rows = chartsData.series;
    const anomalyMap = new Map(alertsData.alerts.map((a) => [`${a.timestamp}-${a.sensor}`, a]));
    const bySensor = Object.entries(alertsData.alerts.reduce<Record<string, number>>((acc, row) => {
      acc[row.sensor] = (acc[row.sensor] ?? 0) + 1;
      return acc;
    }, {})).map(([sensor, count]) => ({ sensor, count }));
    const anomalyTimeline = rows.slice(-48).map((r) => ({
      timestamp: r.timestamp,
      anomalies: alertsData.alerts.filter((a) => a.timestamp === r.timestamp).length
    }));
    const byMonth = Object.entries(alertsData.alerts.reduce<Record<string, number>>((acc, row) => {
      const month = row.timestamp.slice(0, 7);
      acc[month] = (acc[month] ?? 0) + 1;
      return acc;
    }, {})).map(([month, total]) => ({ month, total }));
    return { rows, anomalyMap, bySensor, anomalyTimeline, byMonth };
  }, [chartsData, alertsData]);

  const critical = alertsData.alerts.filter((a) => a.severity === "CRITIQUE").length;
  const warning = alertsData.alerts.filter((a) => a.severity !== "CRITIQUE").length;
  const activeSensors = new Set(chartsData.thresholds.map((t) => t.sensor)).size;
  const latest = alertsData.alerts[0];
  const selectedThreshold = chartsData.thresholds.find((t) => t.sensor === selectedSensor);

  return (
    <div className="space-y-4">
      <div className="grid md:grid-cols-4 xl:grid-cols-7 gap-3">
        <Card><div className="text-xs text-muted">Volume analyse</div><div className="text-2xl font-semibold">{rows.length}</div></Card>
        <Card><div className="text-xs text-muted">Anomalies critiques</div><div className="text-2xl font-semibold text-critical">{critical}</div></Card>
        <Card><div className="text-xs text-muted">Avertissements</div><div className="text-2xl font-semibold text-warning">{warning}</div></Card>
        <Card><div className="text-xs text-muted">Heures moteur</div><div className="text-2xl font-semibold">{Math.max(...rows.map((r) => r.engine_hours || 0), 0)}</div></Card>
        <Card><div className="text-xs text-muted">Engine Health Index</div><div className={`text-2xl font-semibold ${healthColor(summaryData.engine_health.status)}`}>{summaryData.engine_health.score}/100</div></Card>
        <Card><div className="text-xs text-muted">Capteurs actifs</div><div className="text-2xl font-semibold">{activeSensors}</div></Card>
        <Card><div className="text-xs text-muted">Mesures traitees</div><div className="text-2xl font-semibold">{chartsData.meta?.total_series_rows ?? rows.length}</div></Card>
      </div>

      <div className="grid lg:grid-cols-3 gap-3">
        <Card className="lg:col-span-2">
          <div className="text-sm font-semibold mb-2">Analyse detaillee & KPIs</div>
          <p className="text-sm text-muted">
            Derniere anomalie: {latest ? `${latest.sensor} (${latest.value.toFixed(1)} > ${latest.threshold})` : "Aucune"}.
            Priorisation orientee GMAO sur gravite, historique pannes et seuils statistiques.
          </p>
        </Card>
        <Card>
          <div className="text-sm font-semibold mb-2">Critique vs Avertissement</div>
          <div className="h-36">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={[{ name: "Critique", value: critical }, { name: "Warning", value: warning }]} dataKey="value" outerRadius={54}>
                  <Cell fill="#ef4444" />
                  <Cell fill="#f59e0b" />
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      <div className="grid lg:grid-cols-2 gap-3">
        <ChartContainer title="Tendance temporelle des anomalies">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={anomalyTimeline}>
              <CartesianGrid strokeDasharray="4 4" stroke="#334155" />
              <XAxis dataKey="timestamp" hide />
              <YAxis />
              <Tooltip />
              <Bar dataKey="anomalies" fill="#f38b15" />
            </BarChart>
          </ResponsiveContainer>
        </ChartContainer>
        <ChartContainer title="Repartition anomalies par capteur">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={bySensor}>
              <CartesianGrid strokeDasharray="4 4" stroke="#334155" />
              <XAxis dataKey="sensor" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#38bdf8" />
            </BarChart>
          </ResponsiveContainer>
        </ChartContainer>
      </div>

      <ChartContainer title="Graphe capteur avec seuils et anomalies">
        <div className="flex gap-2 mb-2">
          {(["temperature_huile", "pression_huile", "niveau_huile"] as const).map((sensor) => (
            <button key={sensor} onClick={() => setSelectedSensor(sensor)} className={`px-2 py-1 text-xs rounded border ${selectedSensor === sensor ? "border-[var(--accent)] text-[var(--accent)]" : "border-[var(--border)] text-muted"}`}>{sensor}</button>
          ))}
        </div>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows} isAnimationActive={false}>
            <CartesianGrid stroke="#334155" strokeDasharray="4 4" />
            <XAxis dataKey="timestamp" hide />
            <YAxis />
            <Tooltip />
            <Legend />
            {selectedThreshold && <ReferenceLine y={selectedThreshold.warning_threshold} stroke="#f59e0b" strokeDasharray="6 3" />}
            {selectedThreshold && <ReferenceLine y={selectedThreshold.critical_threshold} stroke="#ef4444" strokeDasharray="6 3" />}
            <Line type="monotone" dataKey={selectedSensor} stroke="#22d3ee" dot={false} />
            <Line
              type="monotone"
              dataKey={selectedSensor}
              stroke="transparent"
              isAnimationActive={false}
              dot={(p: any) => {
                const hit = anomalyMap.get(`${p.payload.timestamp}-${selectedSensor}`);
                if (!hit) return <></>;
                return <circle cx={p.cx} cy={p.cy} r={5} fill={hit.severity === "CRITIQUE" ? "#ef4444" : "#f59e0b"} />;
              }}
            />
          </LineChart>
        </ResponsiveContainer>
      </ChartContainer>

      <div className="grid lg:grid-cols-2 gap-3">
        <ChartContainer title="Timeline mensuelle des anomalies (structure GMAO)">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byMonth}>
              <CartesianGrid strokeDasharray="4 4" stroke="#334155" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="total" fill="#a78bfa" />
            </BarChart>
          </ResponsiveContainer>
        </ChartContainer>
        <Card>
          <div className="text-sm font-semibold mb-2">Interpretation metier</div>
          <ul className="text-sm space-y-1 text-muted">
            <li>Volume analyse: {rows.length} points capteurs sans vibration.</li>
            <li>Priorisation par gravite: {critical} critiques / {warning} avertissements.</li>
            <li>Pareto defaillances: top cause = {alertsData.alerts[0]?.related_failure ?? "N/A"}.</li>
            <li>Suivi simultane: temperature, pression, niveau + engine hours.</li>
            <li>Action recommandee: inspecter capteur {summaryData.summary.most_affected_sensor} et lancer controle maintenance.</li>
          </ul>
        </Card>
      </div>
      <div className="text-[11px] text-muted">
        Source: {chartsData.source_name} · rows: {chartsData.meta?.returned_series_rows}/{chartsData.meta?.total_series_rows} · version: {chartsData.data_version}
      </div>
    </div>
  );
});

