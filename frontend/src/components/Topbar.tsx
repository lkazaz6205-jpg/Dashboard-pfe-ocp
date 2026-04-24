import { Clock3, Globe, Moon, Sun } from "lucide-react";
import { useDashboardStore } from "../store/useDashboardStore";
import { AppPage } from "../types";

const pages: AppPage[] = ["ACCUEIL", "ANALYSE", "ALERTES", "MAINTENANCE", "PARAMETRES"];

export function Topbar() {
  const { page, setPage, language, setLanguage, now, theme, setTheme } = useDashboardStore();
  return (
    <header className="panel px-4 py-3 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <nav className="flex gap-2 flex-wrap">
          {pages.map((p) => (
            <button
              key={p}
              onClick={() => setPage(p)}
              className={`px-3 py-1 rounded text-xs border ${page === p ? "text-[var(--accent)] border-[var(--accent)] bg-orange-400/10" : "border-transparent text-muted hover:border-[var(--border)]"}`}
            >
              {p}
            </button>
          ))}
        </nav>
      </div>
      <div className="flex items-center gap-2 text-xs">
        <span className="hidden md:flex items-center gap-1 text-muted">
          <Clock3 size={13} /> {now}
        </span>
        <div className="panel-soft px-1 py-1 flex items-center gap-1">
          <button className={`px-2 py-1 rounded ${language === "FR" ? "bg-[var(--accent)] text-black" : "text-muted"}`} onClick={() => setLanguage("FR")}>
            FR
          </button>
          <button className={`px-2 py-1 rounded ${language === "EN" ? "bg-[var(--accent)] text-black" : "text-muted"}`} onClick={() => setLanguage("EN")}>
            EN
          </button>
        </div>
        <button
          className="panel-soft p-2"
          title="Theme"
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
        >
          {theme === "dark" ? <Sun size={14} /> : <Moon size={14} />}
        </button>
        <span className="hidden md:flex items-center gap-1 text-muted"><Globe size={13} /> MainVision</span>
      </div>
    </header>
  );
}

