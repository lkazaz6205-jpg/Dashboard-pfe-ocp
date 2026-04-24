import { Database, Droplets, FileStack, Gauge, History, SlidersHorizontal, Upload } from "lucide-react";
import { useDashboardStore } from "../store/useDashboardStore";

export function Sidebar() {
  const { mode, setMode, upload, fileStatuses, uploadLoading, uploadParseMs, sourceTab, setSourceTab } = useDashboardStore();

  const sourceMenus = [
    { id: "SOURCES", label: "Sources de donnees", icon: <Database size={14} /> },
    { id: "CAPTEURS", label: "Capteurs moteur", icon: <Gauge size={14} /> },
    { id: "SEUILS", label: "Seuils Excel", icon: <SlidersHorizontal size={14} /> },
    { id: "PARETO", label: "Pareto causes", icon: <FileStack size={14} /> },
    { id: "HUILE", label: "Analyses d'huile", icon: <Droplets size={14} /> },
    { id: "PANNES", label: "Historique pannes", icon: <History size={14} /> }
  ] as const;

  return (
    <aside className="w-72 min-h-screen panel rounded-none border-r p-4 flex flex-col">
      <div className="flex items-center gap-2 pb-4 border-b border-[var(--border)]">
        <img src="/assets/ocp_logo.png" alt="OCP MainVision" className="h-10 w-auto object-contain" />
        <div>
          <div className="text-sm font-semibold">MainVision</div>
          <div className="text-[11px] text-muted">Engine Reliability Cockpit</div>
        </div>
      </div>

      <h2 className="text-xs tracking-widest text-muted mt-4 mb-2">SOURCES DE DONNEES</h2>
      <div className="space-y-1">
        {sourceMenus.map((menu) => (
          <button
            key={menu.id}
            onClick={() => setSourceTab(menu.id)}
            className={`w-full flex items-center gap-2 text-sm px-2 py-2 rounded ${sourceTab === menu.id ? "bg-orange-400/10 text-[var(--accent)] border border-[var(--accent)]" : "text-muted border border-transparent hover:border-[var(--border)]"}`}
          >
            {menu.icon}
            {menu.label}
          </button>
        ))}
      </div>

      <div className="panel-soft mt-4 p-3 space-y-2 text-xs">
        <div className="font-semibold text-[var(--text)]">Ingestion</div>
        <label className="flex items-center gap-2"><input type="radio" checked={mode === "auto"} onChange={() => setMode("auto")} /> Automatique</label>
        <label className="flex items-center gap-2"><input type="radio" checked={mode === "upload"} onChange={() => setMode("upload")} /> Import manuel</label>
        <input type="file" onChange={(e) => upload({ sensor: e.target.files?.[0] })} className="w-full" />
        <input type="file" onChange={(e) => upload({ failure: e.target.files?.[0] })} className="w-full" />
        <input type="file" onChange={(e) => upload({ thresholds: e.target.files?.[0] })} className="w-full" />
        {uploadLoading && <div className="text-info">Parsing files...</div>}
        {!uploadLoading && uploadParseMs !== null && <div className="text-muted">Parse: {uploadParseMs} ms</div>}
      </div>

      <div className="mt-auto pt-3">
        <button className="btn-accent w-full flex items-center justify-center gap-2">
          <Upload size={14} /> Nouvel import
        </button>
        <div className="mt-2 max-h-20 overflow-y-auto scrollbar-thin text-[11px] text-muted space-y-1">
          {fileStatuses.map((f) => (
            <div key={`${f.name}-${f.message}`} className="truncate">
              {f.loaded ? "OK" : "KO"} - {f.name}
            </div>
          ))}
        </div>
      </div>
    </aside>
  );
}

