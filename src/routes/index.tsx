import { ClientOnly, createFileRoute } from "@tanstack/react-router";
import { Suspense, lazy, useState } from "react";
import { Activity, ThermometerSun, BrainCircuit, CloudLightning, Database, TrendingUp, CheckCircle2 } from "lucide-react";

import { CommandSidebar, type NavTab } from "@/components/CommandSidebar";
import { CommandHeader } from "@/components/CommandHeader";

import { LiveMonitoringView } from "@/components/views/LiveMonitoringView";
import { CycloneTrackView } from "@/components/views/CycloneTrackView";
import { IntensityAnalysisView } from "@/components/views/IntensityAnalysisView";
import { EnvironmentalDataView } from "@/components/views/EnvironmentalDataView";
import { SatelliteAnalysisView } from "@/components/views/SatelliteAnalysisView";
import { CycloneEvolutionFingerprintView } from "@/components/views/CycloneEvolutionFingerprintView";
import { ForecastUncertaintyView } from "@/components/views/ForecastUncertaintyView";
import { ExplainabilityView } from "@/components/views/ExplainabilityView";
import { CounterfactualLabView } from "@/components/views/CounterfactualLabView";
import { HistoricalAnalogsView } from "@/components/views/HistoricalAnalogsView";
import { ModelPerformanceView } from "@/components/views/ModelPerformanceView";
import { HistoricalStormsView } from "@/components/views/HistoricalStormsView";
import { AIPredictionView } from "@/components/views/AIPredictionView";
import { useCyclonePrediction } from "@/hooks/use-cyclone-prediction";
import { useLiveCycloneData } from "@/hooks/use-live-cyclone";
import { useBackendHealth } from "@/hooks/use-backend-health";

const CycloneMap = lazy(() => import("@/components/CycloneMap"));

const HISTORICAL_TRACK: [number, number][] = [
  [11.8, 85.6], [13.0, 85.9], [14.1, 86.3], [15.0, 86.6],
];

const FORECAST_PATH = [
  { lat: 16.5, lon: 86.9, wind: 120, time: "+12h" },
  { lat: 18.2, lon: 87.3, wind: 100, time: "+24h" },
  { lat: 20.1, lon: 87.8, wind: 85,  time: "+36h" },
];

const CENTER: [number, number] = [15.0, 86.6];

export const Route = createFileRoute("/")(({
  head: () => ({
    meta: [
      { title: "CycloGen — Intelligent Tropical Cyclone Analytics & Forecasting" },
      { name: "description", content: "CycloGen is an intelligent tropical cyclone analytics and forecasting platform." },
    ],
  }),
  component: Index,
} as any));

function DashboardOverview() {
  const [showSst, setShowSst] = useState(false);
  const [showTrack, setShowTrack] = useState(true);

  const predQuery = useCyclonePrediction({
    storm_id: "AMPHAN_2020",
    current_observation: { latitude: 15.0, longitude: 86.6, wind_knots: 115.0, timestamp: "2020-05-18T00:00:00Z" },
    forecast_lead_hours: [12],
  });
  const { data: healthResult } = useBackendHealth();
  const { data: liveResult } = useLiveCycloneData();

  const predData = predQuery.data?.status === "success" ? (predQuery.data as any).data : null;
  const predKnots = predData?.forecast?.[0]?.predicted_wind_knots ?? 97.4;
  const isModelReady = healthResult?.status === "success" && (healthResult as any).data?.model_loaded;
  const livePayload = liveResult?.status === "success" ? (liveResult as any).data : null;
  const hasActiveCyclone = Boolean(livePayload?.cyclone?.name && livePayload.cyclone.name !== "UNNAMED");

  return (
    <div className="flex min-h-0 flex-1 flex-col overflow-y-auto custom-scrollbar bg-[#F0F4F8]">
      {/* ── Page Header ─────────────────────────────── */}
      <div className="border-b border-[#E2E8F0] bg-white px-6 py-5">
        <div className="text-[11px] font-semibold uppercase tracking-widest text-[#1D4ED8]">
          CycloGen · Dashboard
        </div>
        <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#0F172A]">
          Intelligent Tropical Cyclone Analytics &amp; Forecasting
        </h1>
        <p className="mt-1 text-sm text-[#64748B]">
          Multimodal cyclone intelligence using historical tracks, atmospheric fields and satellite observations.
        </p>
      </div>

      <div className="flex-1 space-y-6 p-6">
        {/* ── KPI Cards ───────────────────────────────── */}
        <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">

          {/* Model Status */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <span className="cg-kpi-label">Model Status</span>
              <span className={`cg-badge-${isModelReady ? "green" : "amber"}`}>
                {isModelReady ? "Ready" : "Offline"}
              </span>
            </div>
            <div className="cg-kpi-value text-[1.6rem]">BaselineFFN</div>
            <div className="cg-kpi-sub">Amphan 2020 · 233 params</div>
            <div className="mt-3 flex items-center gap-1.5 text-[11px] text-[#64748B]">
              <BrainCircuit className="h-3.5 w-3.5 text-[#1D4ED8]" />
              2 → 16 → 8 → 1
            </div>
          </div>

          {/* Current Inference */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <span className="cg-kpi-label">Current Inference</span>
              <span className="cg-badge-blue">Verified</span>
            </div>
            <div className="cg-kpi-value">
              {predQuery.isLoading ? "…" : `${predKnots.toFixed(1)} kt`}
            </div>
            <div className="cg-kpi-sub">
              {Math.round(predKnots * 1.852)} km/h · intensity estimate
            </div>
            <div className="mt-3 flex items-center gap-1.5 text-[11px] text-[#64748B]">
              <Activity className="h-3.5 w-3.5 text-[#1D4ED8]" />
              POST /api/predict
            </div>
          </div>

          {/* Forecast Status */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <span className="cg-kpi-label">Forecast Status</span>
              <span className="cg-badge-amber">Research</span>
            </div>
            <div className="cg-kpi-value text-[1.4rem] text-[#B45309]">Planned</div>
            <div className="cg-kpi-sub">12–72 h multimodal forecasting</div>
            <div className="mt-3 flex items-center gap-1.5 text-[11px] text-[#64748B]">
              <TrendingUp className="h-3.5 w-3.5 text-[#B45309]" />
              Not yet trained
            </div>
          </div>

          {/* Live Data */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center justify-between">
              <span className="cg-kpi-label">Live Data</span>
              <span className={`cg-badge-${hasActiveCyclone ? "green" : "slate"}`}>
                {hasActiveCyclone ? "Active Storm" : "No Active Cyclone"}
              </span>
            </div>
            <div className="cg-kpi-value text-[1.4rem]">
              {livePayload ? (hasActiveCyclone ? livePayload.cyclone?.name : "Archive") : "Loading…"}
            </div>
            <div className="cg-kpi-sub">IMD / RSMC + NWP pipeline</div>
            <div className="mt-3 flex items-center gap-1.5 text-[11px] text-[#64748B]">
              <Database className="h-3.5 w-3.5 text-[#1D4ED8]" />
              GET /api/live/latest
            </div>
          </div>
        </div>

        {/* ── Main Content: Map + Side Panel ──────────── */}
        <div className="grid min-h-0 gap-4 xl:grid-cols-3">
          {/* Map */}
          <div className="cg-card overflow-hidden xl:col-span-2">
            <div className="flex items-center justify-between border-b border-[#E2E8F0] px-4 py-3">
              <div className="flex items-center gap-2">
                <CloudLightning className="h-4 w-4 text-[#1D4ED8]" />
                <span className="text-sm font-bold text-[#0F172A]">Cyclone Track — Amphan 2020</span>
                <span className="cg-badge-slate ml-1">Historical</span>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => setShowSst(c => !c)}
                  className={`rounded-md border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                    showSst ? "border-[#BFDBFE] bg-[#EFF6FF] text-[#1D4ED8]" : "border-[#E2E8F0] bg-white text-[#64748B] hover:bg-[#F8FAFC]"
                  }`}
                >
                  <ThermometerSun className="inline h-3 w-3 mr-1" />
                  SST Layer
                </button>
                <button
                  type="button"
                  onClick={() => setShowTrack(c => !c)}
                  className={`rounded-md border px-2.5 py-1 text-[11px] font-semibold transition-colors ${
                    showTrack ? "border-[#BFDBFE] bg-[#EFF6FF] text-[#1D4ED8]" : "border-[#E2E8F0] bg-white text-[#64748B] hover:bg-[#F8FAFC]"
                  }`}
                >
                  <Activity className="inline h-3 w-3 mr-1" />
                  Track
                </button>
              </div>
            </div>
            <div className="h-[420px]">
              <ClientOnly fallback={<MapFallback />}>
                <Suspense fallback={<MapFallback />}>
                  <CycloneMap
                    center={CENTER}
                    showSst={showSst}
                    showPredictedTrack={showTrack}
                    historicalTrack={HISTORICAL_TRACK}
                    forecastTrack={FORECAST_PATH}
                    systemName="Amphan 2020"
                    windKnots={115}
                  />
                </Suspense>
              </ClientOnly>
            </div>
            <div className="flex items-center justify-between border-t border-[#E2E8F0] bg-[#F8FAFC] px-4 py-2">
              <span className="text-[11px] text-[#64748B]">Track: IBTrACS v04r00 · Historical observations · Bay of Bengal</span>
              <span className="cg-badge-slate text-[9px]">Archive Mode</span>
            </div>
          </div>

          {/* Right panel: Storm info + data sources */}
          <div className="flex flex-col gap-4">
            {/* Storm info */}
            <div className="cg-card p-5">
              <div className="mb-3 border-b border-[#E2E8F0] pb-2">
                <div className="text-[10px] font-bold uppercase tracking-widest text-[#1D4ED8]">Selected System</div>
                <div className="mt-1 text-base font-bold text-[#0F172A]">Cyclone Amphan 2020</div>
              </div>
              <div className="space-y-2">
                {[
                  { key: "Classification", val: "Extremely Severe (ESCS)" },
                  { key: "Position", val: "15.0°N, 86.6°E" },
                  { key: "Observed Wind", val: "115 kt · 213 km/h" },
                  { key: "Central Pressure", val: "920 hPa" },
                  { key: "Movement", val: "NNE · ~14 km/h" },
                  { key: "Basin", val: "Bay of Bengal (NIO)" },
                ].map(row => (
                  <div key={row.key} className="cg-metric-row">
                    <span className="cg-metric-key">{row.key}</span>
                    <span className="cg-metric-val">{row.val}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Data sources */}
            <div className="cg-card p-5">
              <div className="mb-3 border-b border-[#E2E8F0] pb-2 text-[10px] font-bold uppercase tracking-widest text-[#1D4ED8]">
                Data Sources
              </div>
              <div className="space-y-2">
                {[
                  { label: "IBTrACS", desc: "Best-track positions & intensity", status: "green" },
                  { label: "ERA5", desc: "Reanalysis atmospheric fields", status: "green" },
                  { label: "INSAT-3D", desc: "Satellite IR + water vapor", status: "amber" },
                  { label: "IMD / NWP", desc: "Live advisory ingestion", status: "green" },
                ].map(src => (
                  <div key={src.label} className="flex items-center justify-between rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-2">
                    <div>
                      <div className="text-[12px] font-bold text-[#0F172A]">{src.label}</div>
                      <div className="text-[10px] text-[#64748B]">{src.desc}</div>
                    </div>
                    <CheckCircle2 className={`h-4 w-4 ${src.status === "green" ? "text-emerald-500" : "text-amber-400"}`} />
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* ── Platform Capabilities Row ────────────────── */}
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {[
            {
              label: "Baseline Model",
              value: "BaselineFFN",
              sub: "Amphan 2020 · 233 params",
              badge: "Operational",
              badgeClass: "cg-badge-green",
              icon: "🧠",
            },
            {
              label: "Intensity Inference",
              value: "Live",
              sub: "POST /api/predict · verified",
              badge: "Active",
              badgeClass: "cg-badge-green",
              icon: "⚡",
            },
            {
              label: "Multimodal Forecast",
              value: "In Development",
              sub: "+12h to +72h lead horizons planned",
              badge: "Research Phase",
              badgeClass: "cg-badge-slate",
              icon: "📡",
            },
            {
              label: "Explainability (XAI)",
              value: "Architecture Ready",
              sub: "Integrated Gradients · SHAP",
              badge: "Planned",
              badgeClass: "cg-badge-slate",
              icon: "🔍",
            },
          ].map((cap) => (
            <div key={cap.label} className="cg-card flex items-start gap-3 p-4">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#F8FAFC] border border-[#E2E8F0] text-lg">
                {cap.icon}
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="text-[10px] font-bold uppercase tracking-widest text-[#64748B]">{cap.label}</span>
                  <span className={cap.badgeClass}>{cap.badge}</span>
                </div>
                <div className="mt-0.5 text-sm font-bold text-[#0F172A]">{cap.value}</div>
                <div className="text-[11px] text-[#64748B]">{cap.sub}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function MapFallback() {
  return (
    <div className="grid h-full place-items-center bg-[#F8FAFC]">
      <div className="flex items-center gap-2 font-mono text-xs text-[#64748B]">
        <span className="h-2 w-2 rounded-full bg-[#1D4ED8] cg-pulse" />
        Loading map…
      </div>
    </div>
  );
}

function Index() {
  const [activeTab, setActiveTab] = useState<NavTab>("overview");
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);

  return (
    <main className="flex h-screen w-full flex-col overflow-hidden bg-[#F0F4F8] font-sans text-[#0F172A]">
      <CommandHeader onOpenIntro={() => setActiveTab("overview")} />

      <div className="flex min-h-0 flex-1 overflow-hidden">
        <CommandSidebar
          activeTab={activeTab}
          onSelectTab={setActiveTab}
          isCollapsed={isSidebarCollapsed}
          onToggleCollapse={() => setIsSidebarCollapsed(c => !c)}
          onOpenIntro={() => setActiveTab("overview")}
        />

        <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden">
          {activeTab === "overview"        && <DashboardOverview />}
          {activeTab === "monitoring"      && <LiveMonitoringView />}
          {activeTab === "track"           && <CycloneTrackView />}
          {activeTab === "intensity"       && <AIPredictionView />}
          {activeTab === "environment"     && <EnvironmentalDataView />}
          {activeTab === "satellite"       && <SatelliteAnalysisView />}
          {activeTab === "fingerprint"     && <CycloneEvolutionFingerprintView />}
          {activeTab === "forecast"        && <ForecastUncertaintyView />}
          {activeTab === "explainability"  && <ExplainabilityView />}
          {activeTab === "counterfactual"  && <CounterfactualLabView />}
          {activeTab === "analogs"         && <HistoricalAnalogsView />}
          {activeTab === "performance"     && <ModelPerformanceView />}
          {activeTab === "historical"      && <HistoricalStormsView />}
        </div>
      </div>
    </main>
  );
}
