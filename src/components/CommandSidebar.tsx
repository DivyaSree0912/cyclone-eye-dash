import {
  BarChart3,
  ChevronLeft,
  ChevronRight,
  CloudLightning,
  Eye,
  FileClock,
  Fingerprint,
  FlaskConical,
  Globe2,
  History,
  Layers,
  Navigation,
  Radio,
  Satellite,
  TrendingUp,
  Wind,
  BrainCircuit,
  Activity,
} from "lucide-react";

export type NavTab =
  | "overview"
  | "monitoring"
  | "track"
  | "intensity"
  | "environment"
  | "satellite"
  | "fingerprint"
  | "forecast"
  | "explainability"
  | "counterfactual"
  | "analogs"
  | "performance"
  | "historical";

interface CommandSidebarProps {
  activeTab: NavTab;
  onSelectTab: (tab: NavTab) => void;
  isCollapsed: boolean;
  onToggleCollapse: () => void;
  onOpenIntro: () => void;
}

interface NavItem {
  id: NavTab;
  label: string;
  icon: typeof Globe2;
  badge?: string;
}

interface NavSection {
  groupTitle: string;
  items: NavItem[];
}

const NAV_SECTIONS: NavSection[] = [
  {
    groupTitle: "Overview",
    items: [
      { id: "overview", label: "Dashboard", icon: Globe2 },
    ],
  },
  {
    groupTitle: "Operational Monitoring",
    items: [
      { id: "monitoring", label: "Live Monitoring", icon: Radio, badge: "LIVE" },
      { id: "track", label: "Cyclone Track", icon: Navigation },
      { id: "satellite", label: "Satellite Analysis", icon: Satellite },
      { id: "environment", label: "Environmental Data", icon: Layers },
    ],
  },
  {
    groupTitle: "AI & Forecasting",
    items: [
      { id: "intensity", label: "AI Prediction", icon: BrainCircuit },
      { id: "forecast", label: "Forecast & Uncertainty", icon: TrendingUp },
    ],
  },
  {
    groupTitle: "Research & Explainability",
    items: [
      { id: "fingerprint", label: "Evolution Fingerprint", icon: Fingerprint },
      { id: "explainability", label: "Explainability (XAI)", icon: Eye },
      { id: "counterfactual", label: "Counterfactual Lab", icon: FlaskConical },
      { id: "analogs", label: "Historical Analogs", icon: History },
    ],
  },
  {
    groupTitle: "Benchmark",
    items: [
      { id: "performance", label: "Model Performance", icon: BarChart3, badge: "233P" },
      { id: "historical", label: "Historical Storms", icon: FileClock },
    ],
  },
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
      className={`relative z-20 flex shrink-0 flex-col border-r border-[#E2E8F0] bg-white transition-all duration-200 ${
        isCollapsed ? "w-14" : "w-56"
      }`}
      style={{ boxShadow: "2px 0 8px rgba(0,0,0,0.04)" }}
    >
      {/* Logo strip */}
      {!isCollapsed && (
        <div
          className="flex h-14 shrink-0 cursor-pointer items-center gap-2.5 border-b border-[#E2E8F0] px-4"
          onClick={onOpenIntro}
          title="Return to intro"
        >
          <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#1D4ED8] text-white">
            <CloudLightning className="h-3.5 w-3.5" />
          </div>
          <div>
            <div className="text-sm font-bold leading-none text-[#0F172A]">
              Cyclo<span className="text-[#1D4ED8]">Gen</span>
            </div>
            <div className="text-[9px] font-medium uppercase tracking-wider text-[#94A3B8] mt-0.5">
              Navigation
            </div>
          </div>
        </div>
      )}
      {isCollapsed && (
        <div
          className="flex h-14 shrink-0 cursor-pointer items-center justify-center border-b border-[#E2E8F0]"
          onClick={onOpenIntro}
        >
          <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#1D4ED8] text-white">
            <CloudLightning className="h-3.5 w-3.5" />
          </div>
        </div>
      )}

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto custom-scrollbar py-3">
        {NAV_SECTIONS.map((section, si) => (
          <div key={si} className="mb-1">
            {!isCollapsed && (
              <div className="px-4 pb-1 pt-2 text-[9px] font-bold uppercase tracking-widest text-[#94A3B8]">
                {section.groupTitle}
              </div>
            )}
            {section.items.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onSelectTab(item.id)}
                  title={item.label}
                  className={`group flex w-full items-center gap-2.5 px-4 py-2 text-[13px] font-medium transition-colors ${
                    isActive
                      ? "border-l-[3px] border-[#1D4ED8] bg-[#EFF6FF] text-[#1D4ED8]"
                      : "border-l-[3px] border-transparent text-[#475569] hover:bg-[#F8FAFC] hover:text-[#0F172A]"
                  } ${isCollapsed ? "justify-center px-0" : ""}`}
                >
                  <Icon
                    className={`h-4 w-4 shrink-0 ${isActive ? "text-[#1D4ED8]" : "text-[#94A3B8] group-hover:text-[#475569]"}`}
                  />
                  {!isCollapsed && (
                    <span className="flex flex-1 items-center justify-between truncate">
                      <span className="truncate">{item.label}</span>
                      {item.badge && (
                        <span
                          className={`ml-2 rounded px-1.5 py-0.5 text-[9px] font-bold uppercase ${
                            isActive
                              ? "bg-[#BFDBFE] text-[#1E40AF]"
                              : "bg-slate-100 text-[#64748B]"
                          }`}
                        >
                          {item.badge}
                        </span>
                      )}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        ))}
      </nav>

      {/* Collapse toggle */}
      <div className="border-t border-[#E2E8F0] p-2">
        <button
          type="button"
          onClick={onToggleCollapse}
          className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] py-1.5 text-[11px] font-medium text-[#64748B] hover:bg-[#F1F5F9] hover:text-[#0F172A] transition-colors"
          title={isCollapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {isCollapsed ? <ChevronRight className="h-3.5 w-3.5" /> : (
            <>
              <ChevronLeft className="h-3.5 w-3.5" />
              <span>Collapse</span>
            </>
          )}
        </button>
      </div>
    </aside>
  );
}
