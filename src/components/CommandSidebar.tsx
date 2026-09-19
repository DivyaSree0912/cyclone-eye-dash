import {
  Activity,
  BrainCircuit,
  ChevronLeft,
  ChevronRight,
  CloudLightning,
  Compass,
  Database,
  Eye,
  FileClock,
  Globe2,
  Layers,
  LineChart,
  Navigation,
  Radio,
  Satellite,
  Settings,
  ShieldAlert,
  Wind,
} from "lucide-react";

export type NavTab =
  | "overview"
  | "monitoring"
  | "track"
  | "intensity"
  | "environment"
  | "satellite"
  | "ai_prediction"
  | "explainability"
  | "historical";

interface CommandSidebarProps {
  activeTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
  onOpenIntro: () => void;
}

const NAV_ITEMS: Array<{ id: NavTab; label: string; icon: typeof Globe2; badge?: string }> = [
  { id: "overview", label: "Overview", icon: Globe2 },
  { id: "monitoring", label: "Live Monitoring", icon: Radio, badge: "LIVE" },
  { id: "track", label: "Cyclone Track", icon: Navigation },
  { id: "intensity", label: "Intensity Analysis", icon: Wind },
  { id: "environment", label: "Environmental Data", icon: Layers },
  { id: "satellite", label: "Satellite Analysis", icon: Satellite, badge: "PENDING" },
  { id: "ai_prediction", label: "AI Prediction", icon: BrainCircuit },
  { id: "explainability", label: "Explainability", icon: Eye, badge: "XAI" },
  { id: "historical", label: "Historical Storms", icon: FileClock },
];

export function CommandSidebar({
  activeTab,
  onSelectTab,
  isCollapsed,
  onToggleCollapse,
  onOpenIntro,
}: CommandSidebarProps) {
  return (
    <aside
      className={`relative z-30 flex flex-col border-r border-border bg-[#070F1B] transition-all duration-300 ${
        isCollapsed ? "w-16" : "w-64"
      }`}
    >
      {/* Branding Header */}
      <div className="flex h-16 shrink-0 items-center justify-between border-b border-border px-4">
        <div
          onClick={onOpenIntro}
          className="flex cursor-pointer items-center gap-3 overflow-hidden text-left"
          title="Return to cinematic landing"
        >
          <div className="grid h-9 w-9 shrink-0 place-items-center border border-cyan/50 bg-cyan/10 text-cyan">
            <CloudLightning className="h-5 w-5" />
          </div>
          {!isCollapsed && (
            <div className="min-w-0">
              <div className="font-mono text-[9px] uppercase tracking-[0.2em] text-muted-foreground">
                MoES · SIH26070
              </div>
              <div className="truncate font-display text-sm font-bold uppercase tracking-wider text-foreground">
                Cyclone <span className="text-cyan">AI</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Navigation List */}
      <nav className="flex-1 space-y-1 overflow-y-auto p-2 font-mono text-xs">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              className={`group flex w-full items-center gap-3 rounded-none px-3 py-2.5 text-left transition-colors ${
                isActive
                  ? "border-l-2 border-cyan bg-cyan/10 font-semibold text-cyan"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground"
              }`}
              title={item.label}
            >
              <Icon className={`h-4 w-4 shrink-0 ${isActive ? "text-cyan" : "text-muted-foreground group-hover:text-foreground"}`} />
              {!isCollapsed && (
                <div className="flex flex-1 items-center justify-between truncate">
                  <span className="truncate">{item.label}</span>
                  {item.badge && (
                    <span
                      className={`ml-1.5 rounded px-1 py-0.2 text-[8px] uppercase tracking-wider ${
                        item.badge === "LIVE"
                          ? "bg-status/20 text-status"
                          : item.badge === "PENDING"
                          ? "bg-amber-500/20 text-amber-400"
                          : "bg-cyan/20 text-cyan"
                      }`}
                    >
                      {item.badge}
                    </span>
                  )}
                </div>
              )}
            </button>
          );
        })}
      </nav>

      {/* Footer System Status & Collapse toggle */}
      <div className="border-t border-border p-3 font-mono">
        {!isCollapsed && (
          <div className="mb-3 border border-border/60 bg-[#091524] p-2.5">
            <div className="flex items-center justify-between text-[10px]">
              <span className="text-muted-foreground">SYSTEM STATUS</span>
              <span className="flex items-center gap-1 text-status">
                <span className="h-1.5 w-1.5 rounded-full bg-status animate-pulse" />
                ONLINE
              </span>
            </div>
            <div className="mt-1 text-[9px] text-muted-foreground">
              MODE: <span className="text-cyan">AI PIPELINE READY</span>
            </div>
          </div>
        )}

        <button
          onClick={onToggleCollapse}
          className="flex w-full items-center justify-center gap-2 border border-border/60 bg-panel py-2 text-[10px] uppercase text-muted-foreground hover:bg-accent hover:text-foreground"
          title={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {isCollapsed ? <ChevronRight className="h-4 w-4" /> : <><ChevronLeft className="h-4 w-4" /><span>COLLAPSE</span></>}
        </button>
      </div>
    </aside>
  );
}
