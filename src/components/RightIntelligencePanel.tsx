import { useState } from "react";
import {
  AlertTriangle,
  ArrowUpRight,
  BrainCircuit,
  CheckCircle2,
  Clock,
  Compass,
  Cpu,
  Database,
  Layers,
  Radio,
  Satellite,
  ShieldAlert,
  Wind,
} from "lucide-react";

interface RightIntelligencePanelProps {
  systemName: string;
  currentLat: number;
  currentLon: number;
  windKnots: number;
  pressureHpa: number;
  movement: string;
  classification: string;
}

export function RightIntelligencePanel({
  systemName,
  currentLat,
  currentLon,
  windKnots,
  pressureHpa,
  movement,
  classification,
}: RightIntelligencePanelProps) {
  const [selectedHorizon, setSelectedHorizon] = useState<"24h" | "48h" | "72h">("24h");

  const windKmh = Math.round(windKnots * 1.852);

  // Prototype forecast waypoints corresponding to selected lead horizon
  const forecastDetails = {
    "24h": {
      leadHours: 24,
      lat: 18.2,
      lon: 87.4,
      windKnots: 105,
      windKmh: Math.round(105 * 1.852),
      pressure: 940,
      confidence: "88%",
      impactZone: "North Bay / Approaching Bengal Coast",
    },
    "48h": {
      leadHours: 48,
      lat: 21.8,
      lon: 88.3,
      windKnots: 85,
      windKmh: Math.round(85 * 1.852),
      pressure: 965,
      confidence: "76%",
      impactZone: "Sundarbans / West Bengal Landfall",
    },
    "72h": {
      leadHours: 72,
      lat: 25.1,
      lon: 89.6,
      windKnots: 45,
      windKmh: Math.round(45 * 1.852),
      pressure: 988,
      confidence: "64%",
      impactZone: "Inland Dissipation (Bangladesh)",
    },
  }[selectedHorizon];

  return (
    <aside className="flex min-h-0 w-full flex-col border-l border-border bg-[#070F1A] font-mono text-xs overflow-y-auto custom-scrollbar">
      {/* Panel Top Title */}
      <div className="flex h-12 shrink-0 items-center justify-between border-b border-border bg-[#091524] px-4">
        <div className="flex items-center gap-2">
          <Radio className="h-4 w-4 text-cyan" />
          <span className="font-display text-xs font-bold uppercase tracking-[0.14em] text-foreground">
            Intelligence Stream
          </span>
        </div>
        <span className="flex items-center gap-1 text-[9px] text-status">
          <span className="h-1.5 w-1.5 rounded-full bg-status animate-pulse" />
          ACTIVE
        </span>
      </div>

      <div className="space-y-4 p-4">
        {/* 1. CYCLONE STATUS */}
        <div className="border border-border/70 bg-panel/70 p-3.5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-muted-foreground">CYCLONE CLASSIFICATION</span>
            <span className="border border-alert/40 bg-alert/15 px-1.5 py-0.5 text-[9px] font-bold text-alert">
              CODE RED
            </span>
          </div>
          <div className="mt-1 font-display text-lg font-bold text-alert uppercase">
            {systemName}
          </div>
          <div className="text-[11px] text-foreground/90">{classification}</div>

          <div className="mt-3 grid grid-cols-2 gap-2 border-t border-border/50 pt-2.5">
            <div>
              <div className="text-[9px] text-muted-foreground">MAX WIND SPEED</div>
              <div className="font-display text-xl font-bold text-alert">
                {windKmh} <span className="text-[10px] font-mono text-muted-foreground">KM/H</span>
              </div>
              <div className="text-[9px] text-muted-foreground">{windKnots} KT</div>
            </div>
            <div>
              <div className="text-[9px] text-muted-foreground">CENTRAL PRESSURE</div>
              <div className="font-display text-xl font-bold text-foreground">
                {pressureHpa} <span className="text-[10px] font-mono text-muted-foreground">hPa</span>
              </div>
              <div className="text-[9px] text-muted-foreground">EXTREME LOW</div>
            </div>
          </div>

          <div className="mt-2.5 flex items-center justify-between border-t border-border/40 pt-2 text-[10px]">
            <span className="text-muted-foreground">MOVEMENT:</span>
            <span className="font-semibold text-cyan">{movement}</span>
          </div>
        </div>

        {/* 2. AI FORECAST HORIZONS */}
        <div className="border border-border/70 bg-panel/70 p-3.5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-muted-foreground">AI FORECAST HORIZON</span>
            <span className="text-[9px] text-forecast">PROTOTYPE TRACK</span>
          </div>

          {/* Horizon Selector Buttons */}
          <div className="mt-2 grid grid-cols-3 gap-1 bg-[#050C16] p-1 border border-border/60">
            {(["24h", "48h", "72h"] as const).map((h) => (
              <button
                key={h}
                onClick={() => setSelectedHorizon(h)}
                className={`py-1 text-center font-mono text-[10px] uppercase transition-colors ${
                  selectedHorizon === h
                    ? "bg-cyan/20 font-bold text-cyan border border-cyan/40"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                +{h.toUpperCase()}
              </button>
            ))}
          </div>

          {/* Forecasted Waypoint Coordinates & Intensity */}
          <div className="mt-3 space-y-2 text-[11px]">
            <div className="flex justify-between">
              <span className="text-muted-foreground">PROJECTED POSITION:</span>
              <span className="font-bold text-foreground">
                {forecastDetails.lat.toFixed(2)}°N, {forecastDetails.lon.toFixed(2)}°E
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">PREDICTED INTENSITY:</span>
              <span className="font-bold text-forecast">
                {forecastDetails.windKmh} KM/H ({forecastDetails.windKnots} KT)
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">CENTRAL PRESSURE:</span>
              <span>{forecastDetails.pressure} hPa</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">ESTIMATED CONFIDENCE:</span>
              <span className="text-cyan">{forecastDetails.confidence}</span>
            </div>
            <div className="rounded border border-border/40 bg-[#060D18] p-2 text-[10px] text-muted-foreground">
              <span className="text-cyan font-semibold">ESTIMATED IMPACT ZONE: </span>
              {forecastDetails.impactZone}
            </div>
          </div>
        </div>

        {/* 3. MODEL STATUS MATRIX */}
        <div className="border border-border/70 bg-panel/70 p-3.5">
          <div className="flex items-center justify-between pb-2 border-b border-border/50">
            <span className="text-[10px] uppercase text-muted-foreground">AI / PIPELINE STATUS MATRIX</span>
            <Cpu className="h-3.5 w-3.5 text-cyan" />
          </div>

          <div className="mt-2.5 space-y-2">
            <div className="flex items-center justify-between text-[10px]">
              <span className="text-muted-foreground">Data Pipeline</span>
              <span className="flex items-center gap-1 rounded bg-status/15 px-1.5 py-0.5 text-[8px] font-bold text-status">
                <CheckCircle2 className="h-2.5 w-2.5" /> IMPLEMENTED
              </span>
            </div>

            <div className="flex items-center justify-between text-[10px]">
              <span className="text-muted-foreground">Baseline FFN (233p)</span>
              <span className="rounded bg-cyan/15 px-1.5 py-0.5 text-[8px] font-bold text-cyan">
                PROTOTYPE
              </span>
            </div>

            <div className="flex items-center justify-between text-[10px]">
              <span className="text-muted-foreground">Multimodal Architecture</span>
              <span className="rounded bg-cyan/15 px-1.5 py-0.5 text-[8px] font-bold text-cyan">
                PROTOTYPE
              </span>
            </div>

            <div className="flex items-center justify-between text-[10px]">
              <span className="text-muted-foreground">INSAT-3D Pipeline</span>
              <span className="rounded bg-amber-500/15 px-1.5 py-0.5 text-[8px] font-bold text-amber-400">
                PLANNED
              </span>
            </div>
          </div>

          <div className="mt-3 rounded border border-border/40 bg-[#060D18] p-2 text-[9px] text-muted-foreground leading-relaxed">
            Note: Baseline model maps [lat, lon] to wind. Full multimodal model pending MOSDAC satellite dataset clearance.
          </div>
        </div>
      </div>
    </aside>
  );
}
