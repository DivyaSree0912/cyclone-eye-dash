import { ClientOnly, createFileRoute } from "@tanstack/react-router";
import { Suspense, lazy, useState } from "react";
import {
  Activity,
  Compass,
  Crosshair,
  Radio,
  ThermometerSun,
} from "lucide-react";

import { Button } from "@/components/ui/button";
import { CinematicLanding } from "@/components/CinematicLanding";
import { CommandSidebar, type NavTab } from "@/components/CommandSidebar";
import { CommandHeader } from "@/components/CommandHeader";
import { RightIntelligencePanel } from "@/components/RightIntelligencePanel";
import { BottomAnalyticsDrawer } from "@/components/BottomAnalyticsDrawer";

import { LiveMonitoringView } from "@/components/views/LiveMonitoringView";
import { CycloneTrackView } from "@/components/views/CycloneTrackView";
import { IntensityAnalysisView } from "@/components/views/IntensityAnalysisView";
import { EnvironmentalDataView } from "@/components/views/EnvironmentalDataView";
import { SatelliteAnalysisView } from "@/components/views/SatelliteAnalysisView";
import { AIPredictionView } from "@/components/views/AIPredictionView";
import { ExplainabilityView } from "@/components/views/ExplainabilityView";
import { HistoricalStormsView } from "@/components/views/HistoricalStormsView";

const CycloneMap = lazy(() => import("@/components/CycloneMap"));

type ForecastPoint = {
  lat: number;
  lon: number;
  wind: number;
  time: string;
};

type CycloneData = {
  system_name: string;
  current_lat: number;
  current_lon: number;
  current_wind_knots: number;
  imd_classification: string;
  forecast_path: ForecastPoint[];
};

const mockCycloneData: CycloneData = {
  system_name: "Selected Storm",
  current_lat: 15.0,
  current_lon: 86.6,
  current_wind_knots: 115,
  imd_classification: "Extremely Severe Cyclonic Storm (ESCS)",
  forecast_path: [
    { lat: 16.5, lon: 86.9, wind: 120, time: "+12h" },
    { lat: 18.2, lon: 87.3, wind: 100, time: "+24h" },
    { lat: 20.1, lon: 87.8, wind: 85, time: "+36h" },
  ],
};

// Plausible observed track leading to the current position from the mock data.
const historicalTrack: [number, number][] = [
  [11.8, 85.6],
  [13.0, 85.9],
  [14.1, 86.3],
  [15.0, 86.6],
];

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Cyclone AI | AI-Powered Tropical Cyclone Intelligence" },
      {
        name: "description",
        content: "AI-powered tropical cyclone tracking, intensity prediction, and satellite telemetry for the North Indian Ocean.",
      },
      { property: "og:title", content: "Cyclone AI | Meteorological Command Center" },
      {
        property: "og:description",
        content: "AI-powered command center for tropical cyclone tracking and prediction in the North Indian Ocean.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

function Index() {
  const [hasEntered, setHasEntered] = useState<boolean>(false);
  const [activeTab, setActiveTab] = useState<NavTab>("overview");
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState<boolean>(false);

  const [showSst, setShowSst] = useState<boolean>(false);
  const [showPredictedTrack, setShowPredictedTrack] = useState<boolean>(true);

  const windKmh = Math.round(mockCycloneData.current_wind_knots * 1.852);
  const center: [number, number] = [mockCycloneData.current_lat, mockCycloneData.current_lon];

  // 1. Initial Cinematic Landing View
  if (!hasEntered) {
    return <CinematicLanding onEnter={() => setHasEntered(true)} />;
  }

  // 2. Full Operational Command Center
  return (
    <main className="flex h-screen w-full flex-col overflow-hidden bg-background font-sans text-foreground">
      {/* Top Command Center Header */}
      <CommandHeader onOpenIntro={() => setHasEntered(false)} />

      {/* Main Workspace with Sidebar & Dynamic View */}
      <div className="flex min-h-0 flex-1 overflow-hidden">
        {/* Left Persistent Navigation Sidebar */}
        <CommandSidebar
          activeTab={activeTab}
          onSelectTab={setActiveTab}
          isCollapsed={isSidebarCollapsed}
          onToggleCollapse={() => setIsSidebarCollapsed(!isSidebarCollapsed)}
          onOpenIntro={() => setHasEntered(false)}
        />

        {/* View Router */}
        <div className="flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden bg-[#050B14]">
          {activeTab === "overview" && (
            <div className="flex min-h-0 flex-1 flex-col lg:flex-row overflow-hidden">
              {/* Central Map Workspace */}
              <section className="relative flex min-h-0 min-w-0 flex-1 flex-col border-r border-border">
                {/* Tactical Telemetry Strip over Map */}
                <div className="flex flex-wrap items-center justify-between border-b border-border bg-[#081220] px-4 py-2 font-mono text-xs">
                  <div className="flex items-center gap-3">
                    <span className="font-display font-bold uppercase text-alert">
                      CYCLONE MONITORING · SELECTED STORM
                    </span>
                    <span className="border border-cyan/40 bg-cyan/10 px-2 py-0.5 text-[9px] text-cyan uppercase font-semibold">
                      HISTORICAL DATA
                    </span>
                  </div>
                  <div className="flex flex-wrap items-center gap-4 text-[10px] text-muted-foreground sm:text-[11px]">
                    <span>
                      POS: <strong className="text-foreground">15.00°N, 86.60°E</strong>
                    </span>
                    <span>
                      MOVE: <strong className="text-cyan">NNE · 14 km/h</strong>
                    </span>
                    <span>
                      WIND: <strong className="text-alert">{windKmh} km/h ({mockCycloneData.current_wind_knots} kt)</strong>
                    </span>
                    <span>
                      PRESS: <strong className="text-foreground">925 hPa</strong>
                    </span>
                  </div>
                </div>

                {/* Map Display */}
                <div className="relative min-h-[360px] flex-1">
                  <ClientOnly fallback={<MapFallback />}>
                    <Suspense fallback={<MapFallback />}>
                      <CycloneMap
                        center={center}
                        showSst={showSst}
                        showPredictedTrack={showPredictedTrack}
                        historicalTrack={historicalTrack}
                        forecastTrack={mockCycloneData.forecast_path}
                        systemName={mockCycloneData.system_name}
                        windKnots={mockCycloneData.current_wind_knots}
                      />
                    </Suspense>
                  </ClientOnly>
                </div>

                {/* Tactical Layer Toggle Controls */}
                <div className="grid shrink-0 gap-px border-t border-border bg-border sm:grid-cols-2">
                  <Button
                    type="button"
                    variant={showSst ? "default" : "ghost"}
                    className="h-12 justify-start rounded-none bg-panel px-4 font-mono text-[10px] uppercase tracking-[0.06em] shadow-none hover:bg-accent data-[active=true]:bg-cyan/10 data-[active=true]:text-cyan"
                    data-active={showSst}
                    aria-pressed={showSst}
                    onClick={() => setShowSst((c) => !c)}
                  >
                    <ThermometerSun className="h-4 w-4 mr-2" />
                    <span className="flex-1 text-left">ERA5 Sea Surface Temperature</span>
                    <ToggleState active={showSst} />
                  </Button>
                  <Button
                    type="button"
                    variant={showPredictedTrack ? "default" : "ghost"}
                    className="h-12 justify-start rounded-none bg-panel px-4 font-mono text-[10px] uppercase tracking-[0.06em] shadow-none hover:bg-accent data-[active=true]:bg-alert/10 data-[active=true]:text-alert"
                    data-active={showPredictedTrack}
                    aria-pressed={showPredictedTrack}
                    onClick={() => setShowPredictedTrack((c) => !c)}
                  >
                    <Activity className="h-4 w-4 mr-2" />
                    <span className="flex-1 text-left">Demo / Historical Track Visualization</span>
                    <ToggleState active={showPredictedTrack} alert />
                  </Button>
                </div>

                {/* Bottom Collapsible Analytics Drawer */}
                <BottomAnalyticsDrawer />
              </section>

              {/* Right Intelligence Panel */}
              <div className="w-full lg:w-80 xl:w-96 shrink-0 flex flex-col">
                <RightIntelligencePanel
                  systemName={mockCycloneData.system_name}
                  currentLat={mockCycloneData.current_lat}
                  currentLon={mockCycloneData.current_lon}
                  windKnots={mockCycloneData.current_wind_knots}
                  pressureHpa={925}
                  movement="NNE · 14 km/h"
                  classification={mockCycloneData.imd_classification}
                />
              </div>
            </div>
          )}

          {activeTab === "monitoring" && <LiveMonitoringView />}
          {activeTab === "track" && <CycloneTrackView />}
          {activeTab === "intensity" && <IntensityAnalysisView />}
          {activeTab === "environment" && <EnvironmentalDataView />}
          {activeTab === "satellite" && <SatelliteAnalysisView />}
          {activeTab === "ai_prediction" && <AIPredictionView />}
          {activeTab === "explainability" && <ExplainabilityView />}
          {activeTab === "historical" && <HistoricalStormsView />}
        </div>
      </div>
    </main>
  );
}

function ToggleState({ active, alert = false }: { active: boolean; alert?: boolean }) {
  return (
    <span className={`relative h-3.5 w-7 border ${active ? (alert ? "border-alert" : "border-cyan") : "border-muted-foreground"}`}>
      <span
        className={`absolute top-0.5 h-2 w-2 transition-transform ${
          active ? `translate-x-3.5 ${alert ? "bg-alert" : "bg-cyan"}` : "translate-x-0.5 bg-muted-foreground"
        }`}
      />
    </span>
  );
}

function MapFallback() {
  return (
    <div className="grid h-full min-h-[450px] place-items-center bg-map">
      <div className="font-mono text-xs uppercase tracking-[0.15em] text-cyan">
        <span className="mr-2 inline-block h-2 w-2 animate-pulse bg-cyan" />
        Acquiring geospatial telemetry feed
      </div>
    </div>
  );
}
