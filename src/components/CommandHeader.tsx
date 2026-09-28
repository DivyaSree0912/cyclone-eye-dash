import { useState, useEffect } from "react";
import { CloudLightning, Compass, Sparkles } from "lucide-react";
import { useBackendHealth } from "@/hooks/use-backend-health";

interface CommandHeaderProps {
  onOpenIntro: () => void;
}

export function CommandHeader({ onOpenIntro }: CommandHeaderProps) {
  const [timeStr, setTimeStr] = useState<string>("");
  const { data: healthResult } = useBackendHealth();

  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      const datePart = now.toUTCString().slice(5, 16).toUpperCase();
      const timePart = now.toISOString().slice(11, 19);
      setTimeStr(`${datePart} · ${timePart} UTC`);
    };
    updateTime();
    const interval = setInterval(updateTime, 1000);
    return () => clearInterval(interval);
  }, []);

  const isModelReady = healthResult?.status === "success" && healthResult.data.model_loaded;
  const isBackendOnline = healthResult?.status === "success";

  return (
    <header className="relative z-20 flex min-h-16 shrink-0 items-center justify-between border-b border-border bg-header px-4 md:px-6 font-mono">
      {/* Left: Product Identity & Subtitle */}
      <div className="flex min-w-0 items-center gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center border border-cyan/50 bg-cyan/10 text-cyan">
          <CloudLightning className="h-5 w-5" />
        </div>
        <div className="min-w-0">
          <div className="font-mono text-[9px] uppercase tracking-[0.2em] text-cyan/90">
            AI-Powered Tropical Cyclone Intelligence
          </div>
          <div className="flex items-center gap-2">
            <h1 className="truncate font-display text-lg font-bold uppercase tracking-[0.08em] sm:text-xl text-foreground">
              CYCLONE <span className="text-cyan">AI</span>
            </h1>
            <div className="hidden xl:flex items-center gap-1.5 text-[9px] text-muted-foreground ml-2 border-l border-border pl-2">
              <Compass className="h-3 w-3 text-cyan" />
              <span>[ NORTH INDIAN OCEAN ]</span>
              <span className="text-cyan">/</span>
              <span>[ BAY OF BENGAL ]</span>
            </div>
          </div>
        </div>
      </div>

      {/* Center: Storm Analysis Context */}
      <div className="hidden md:flex flex-col items-center justify-center text-center">
        <div className="flex items-center gap-2">
          <span className="font-display text-sm font-bold uppercase tracking-wider text-foreground">
            STORM ANALYSIS
          </span>
          <span className="border border-cyan/40 bg-cyan/10 px-1.5 py-0.5 text-[8px] font-semibold text-cyan">
            HISTORICAL DATA
          </span>
        </div>
        <div className="text-[9px] text-muted-foreground mt-0.5">
          NIO BASIN · MULTIMODAL DATASET ARCHIVE
        </div>
      </div>

      {/* Right: System Status, Telemetry & Controls */}
      <div className="flex items-center gap-3 md:gap-4 text-xs">
        {/* System Status Pill */}
        <div className="hidden sm:flex items-center gap-2 border border-border/70 bg-panel px-2.5 py-1">
          <span className="h-1.5 w-1.5 rounded-full bg-status animate-pulse" />
          <span className="text-[9px] uppercase text-muted-foreground">STATUS:</span>
          <span className="text-[9px] font-semibold text-status">
            {isModelReady
              ? "BASELINE FFN LOADED · REAL INFERENCE"
              : isBackendOnline
              ? "BACKEND ONLINE · STANDBY"
              : "ANALYSIS MODE"}
          </span>
        </div>

        {/* Model Spec Badge */}
        <div className="hidden lg:flex items-center gap-1.5 border border-border/70 bg-panel px-2.5 py-1 text-[9px]">
          <span className="text-muted-foreground">MODEL:</span>
          <span className="font-semibold text-cyan">BASELINE FFN (233 PARAMS)</span>
        </div>

        {/* Data Inputs Badge */}
        <div className="hidden 2xl:flex items-center gap-1.5 border border-border/70 bg-panel px-2.5 py-1 text-[9px]">
          <span className="text-muted-foreground">DATA:</span>
          <span className="text-foreground">IBTrACS (HISTORICAL) · ERA5 · INSAT-3D ARCHIVE</span>
        </div>

        {/* Live UTC Clock */}
        <div className="border-l border-border pl-3 text-right">
          <div className="text-[9px] text-muted-foreground">MISSION CLOCK</div>
          <div className="text-[11px] font-semibold text-foreground sm:text-xs">
            {timeStr || "LOADING UTC..."}
          </div>
        </div>

        {/* Return to Cinematic Intro Button */}
        <button
          onClick={onOpenIntro}
          type="button"
          className="flex items-center gap-1.5 border border-cyan/40 bg-cyan/10 px-2.5 py-1.5 text-[10px] uppercase tracking-wider text-cyan hover:bg-cyan hover:text-black transition-colors"
          title="Open Cinematic Entry Visualization"
        >
          <Sparkles className="h-3 w-3" />
          <span className="hidden md:inline">INTRO</span>
        </button>
      </div>
    </header>
  );
}
