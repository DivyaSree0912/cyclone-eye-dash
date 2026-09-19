import { ClientOnly, createFileRoute } from "@tanstack/react-router";
import { Suspense, lazy, useState, type ReactNode } from "react";
import {
  Activity,
  AlertTriangle,
  BrainCircuit,
  CloudLightning,
  Crosshair,
  Radio,
  Satellite,
  ThermometerSun,
  Wind,
} from "lucide-react";

import { Button } from "@/components/ui/button";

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
  system_name: "Super Cyclone Amphan",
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
      { title: "MoES Cyclone AI Predictor | Live Operations" },
      {
        name: "description",
        content: "Operational AI-assisted cyclone tracking and forecast telemetry for the North Indian Ocean.",
      },
      { property: "og:title", content: "MoES Cyclone AI Predictor" },
      {
        property: "og:description",
        content: "Live operational cyclone intelligence for the Bay of Bengal and North Indian Ocean.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Index,
});

function Index() {
  const [showSst, setShowSst] = useState(false);
  const [showPredictedTrack, setShowPredictedTrack] = useState(true);

  const windKmh = Math.round(mockCycloneData.current_wind_knots * 1.852);
  const center: [number, number] = [mockCycloneData.current_lat, mockCycloneData.current_lon];

  return (
    <main className="flex min-h-screen flex-col overflow-hidden bg-background font-sans text-foreground">
      <header className="relative z-20 flex min-h-16 shrink-0 items-center justify-between border-b border-border bg-header px-4 md:px-6">
        <div className="flex min-w-0 items-center gap-3">
          <div className="grid h-10 w-10 shrink-0 place-items-center border border-cyan/50 bg-cyan/10">
            <CloudLightning className="h-5 w-5 text-cyan" aria-hidden />
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-mono text-[9px] uppercase tracking-[0.18em] text-muted-foreground">Ministry of Earth Sciences</span>
              <span className="hidden border-l border-border pl-2 font-mono text-[9px] uppercase text-cyan sm:block">Government of India</span>
            </div>
            <h1 className="truncate font-display text-base font-semibold uppercase tracking-[0.08em] sm:text-xl">
              MoES <span className="text-cyan">Cyclone AI Predictor</span>
            </h1>
          </div>
        </div>
        <div className="hidden items-center gap-6 md:flex">
          <Status icon={Satellite} label="SATELLITE" value="LINKED" />
          <Status icon={BrainCircuit} label="AI MODEL" value="RUNNING" />
          <div className="border-l border-border pl-6 text-right font-mono">
            <div className="text-xs text-foreground">20 MAY 2020</div>
            <div className="text-[10px] text-muted-foreground">02:30:16 UTC</div>
          </div>
        </div>
      </header>

      <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-[minmax(0,1fr)_370px]">
        <section className="flex min-h-[650px] min-w-0 flex-col border-r border-border lg:min-h-0">
          <div className="flex h-10 shrink-0 items-center justify-between border-b border-border bg-panel px-4 font-mono text-[10px] uppercase">
            <div className="flex items-center gap-2 text-cyan">
              <Crosshair className="h-3.5 w-3.5" /> North Indian Ocean / Bay of Bengal
            </div>
            <div className="hidden text-muted-foreground sm:block">Lat 5°N–25°N · Lon 75°E–100°E</div>
          </div>

          <div className="relative min-h-[520px] flex-1">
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

          <div className="grid shrink-0 gap-px border-t border-border bg-border sm:grid-cols-2">
            <Button
              type="button"
              variant={showSst ? "default" : "ghost"}
              className="h-14 justify-start rounded-none bg-panel px-5 font-mono text-[10px] uppercase tracking-[0.06em] shadow-none hover:bg-accent data-[active=true]:bg-cyan/10 data-[active=true]:text-cyan"
              data-active={showSst}
              aria-pressed={showSst}
              onClick={() => setShowSst((current) => !current)}
            >
              <ThermometerSun />
              <span className="flex-1 text-left">Overlay ERA5 Sea Surface Temperature</span>
              <ToggleState active={showSst} />
            </Button>
            <Button
              type="button"
              variant={showPredictedTrack ? "default" : "ghost"}
              className="h-14 justify-start rounded-none bg-panel px-5 font-mono text-[10px] uppercase tracking-[0.06em] shadow-none hover:bg-accent data-[active=true]:bg-alert/10 data-[active=true]:text-alert"
              data-active={showPredictedTrack}
              aria-pressed={showPredictedTrack}
              onClick={() => setShowPredictedTrack((current) => !current)}
            >
              <Activity />
              <span className="flex-1 text-left">Show AI Predicted Track (72hr)</span>
              <ToggleState active={showPredictedTrack} alert />
            </Button>
          </div>
        </section>

        <aside className="flex min-h-0 flex-col bg-panel">
          <div className="flex h-14 shrink-0 items-center justify-between border-b border-border px-5">
            <div className="flex items-center gap-2">
              <Radio className="h-4 w-4 text-cyan" />
              <h2 className="font-display text-sm font-semibold uppercase tracking-[0.1em]">Live AI Telemetry</h2>
            </div>
            <span className="flex items-center gap-1.5 font-mono text-[9px] text-status">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-status" /> LIVE
            </span>
          </div>

          <div className="flex-1 overflow-auto">
            <TelemetryBlock label="Target System" icon={Crosshair} accent>
              <div className="text-xl font-semibold text-foreground">{mockCycloneData.system_name}</div>
              <div className="mt-1 flex items-center gap-2 font-mono text-[10px] text-alert">
                <AlertTriangle className="h-3 w-3" /> ACTIVE SEVERE WEATHER EVENT
              </div>
            </TelemetryBlock>

            <TelemetryBlock label="Current Coordinates" icon={Satellite}>
              <div className="grid grid-cols-2 gap-5">
                <Metric label="LATITUDE" value={`${mockCycloneData.current_lat.toFixed(2)}° N`} />
                <Metric label="LONGITUDE" value={`${mockCycloneData.current_lon.toFixed(2)}° E`} />
              </div>
              <div className="mt-4 h-1 overflow-hidden bg-muted"><div className="h-full w-[68%] bg-cyan" /></div>
              <div className="mt-2 flex justify-between font-mono text-[9px] text-muted-foreground">
                <span>POSITION CONFIDENCE</span><span className="text-cyan">98.7%</span>
              </div>
            </TelemetryBlock>

            <TelemetryBlock label="Maximum Sustained Wind (3-min avg)" icon={Wind}>
              <div className="flex items-end gap-3">
                <span className="font-display text-5xl font-semibold text-alert">{windKmh}</span>
                <div className="pb-1 font-mono"><div className="text-sm text-alert">KM/H</div><div className="text-[9px] text-muted-foreground">{mockCycloneData.current_wind_knots} KNOTS</div></div>
              </div>
              <div className="mt-5 grid grid-cols-10 gap-1" aria-hidden>
                {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((bar) => <span key={bar} className={`h-5 ${bar < 8 ? "bg-alert" : "bg-muted"}`} />)}
              </div>
              <div className="mt-2 flex justify-between font-mono text-[9px] text-muted-foreground"><span>0</span><span>250+ KM/H</span></div>
            </TelemetryBlock>

            <TelemetryBlock label="Current IMD Classification" icon={CloudLightning}>
              <div className="border-l-2 border-alert bg-alert/8 px-4 py-3">
                <div className="font-display text-lg font-semibold uppercase text-alert">{mockCycloneData.imd_classification}</div>
                <div className="mt-1 font-mono text-[9px] text-muted-foreground">AI STATUS: ESCS · CODE RED</div>
              </div>
            </TelemetryBlock>
          </div>

          <div className="grid grid-cols-3 border-t border-border bg-header py-3 text-center font-mono">
            <MiniMetric label="PRESSURE" value="925 hPa" />
            <MiniMetric label="MOVEMENT" value="NNE 14 km/h" />
            <MiniMetric label="AI RMSE" value="38.2 km" />
          </div>
        </aside>
      </div>
    </main>
  );
}

function Status({ icon: Icon, label, value }: { icon: typeof Satellite; label: string; value: string }) {
  return <div className="flex items-center gap-2 font-mono"><Icon className="h-3.5 w-3.5 text-status" /><div><div className="text-[8px] text-muted-foreground">{label}</div><div className="text-[10px] text-status">{value}</div></div></div>;
}

function TelemetryBlock({ label, icon: Icon, accent = false, children }: { label: string; icon: typeof Satellite; accent?: boolean; children: ReactNode }) {
  return <section className={`border-b border-border px-5 py-5 ${accent ? "bg-cyan/3" : ""}`}><div className="mb-4 flex items-center gap-2 font-mono text-[9px] uppercase tracking-[0.1em] text-muted-foreground"><Icon className="h-3.5 w-3.5 text-cyan" />{label}</div>{children}</section>;
}

function Metric({ label, value }: { label: string; value: string }) {
  return <div><div className="font-mono text-[9px] text-muted-foreground">{label}</div><div className="mt-1 font-display text-lg font-medium text-foreground">{value}</div></div>;
}

function MiniMetric({ label, value }: { label: string; value: string }) {
  return <div className="border-r border-border px-1 last:border-0"><div className="text-[8px] text-muted-foreground">{label}</div><div className="mt-1 text-[9px] text-foreground">{value}</div></div>;
}

function ToggleState({ active, alert = false }: { active: boolean; alert?: boolean }) {
  return <span className={`relative h-4 w-8 border ${active ? alert ? "border-alert" : "border-cyan" : "border-muted-foreground"}`}><span className={`absolute top-0.5 h-2.5 w-2.5 transition-transform ${active ? `translate-x-4 ${alert ? "bg-alert" : "bg-cyan"}` : "translate-x-0.5 bg-muted-foreground"}`} /></span>;
}

function MapFallback() {
  return <div className="grid h-full min-h-[520px] place-items-center bg-map"><div className="font-mono text-xs uppercase tracking-[0.15em] text-cyan"><span className="mr-2 inline-block h-2 w-2 animate-pulse bg-cyan" />Acquiring geospatial feed</div></div>;
}
