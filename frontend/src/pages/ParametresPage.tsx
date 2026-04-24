import { Card } from "../components/Card";
import { useDashboardStore } from "../store/useDashboardStore";

export function ParametresPage() {
  const { language, setLanguage, theme, setTheme } = useDashboardStore();

  return (
    <div className="space-y-4">
      <Card>
        <h3 className="text-lg font-semibold mb-3">Parametres</h3>
        <div className="grid md:grid-cols-2 gap-4">
          <div className="panel-soft p-3">
            <div className="text-sm font-semibold mb-2">Apparence</div>
            <div className="flex gap-2">
              <button onClick={() => setTheme("dark")} className={`px-3 py-1 rounded ${theme === "dark" ? "bg-[var(--accent)] text-black" : "border border-[var(--border)]"}`}>Sombre</button>
              <button onClick={() => setTheme("light")} className={`px-3 py-1 rounded ${theme === "light" ? "bg-[var(--accent)] text-black" : "border border-[var(--border)]"}`}>Clair</button>
            </div>
          </div>
          <div className="panel-soft p-3">
            <div className="text-sm font-semibold mb-2">Langue</div>
            <div className="flex gap-2">
              <button onClick={() => setLanguage("FR")} className={`px-3 py-1 rounded ${language === "FR" ? "bg-[var(--accent)] text-black" : "border border-[var(--border)]"}`}>Francais</button>
              <button onClick={() => setLanguage("EN")} className={`px-3 py-1 rounded ${language === "EN" ? "bg-[var(--accent)] text-black" : "border border-[var(--border)]"}`}>English</button>
            </div>
          </div>
        </div>
      </Card>

      <Card>
        <div className="text-sm font-semibold mb-3">Ponderation Engine Health (sans vibration)</div>
        <div className="space-y-3 text-sm">
          {["Thermique", "Lubrification", "Charge / exploitation", "Fiabilite historique"].map((name) => (
            <div key={name}>
              <div className="flex justify-between text-muted"><span>{name}</span><span>25%</span></div>
              <input type="range" min={0} max={100} value={25} readOnly className="w-full accent-orange-500" />
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
