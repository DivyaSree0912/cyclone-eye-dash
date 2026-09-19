import { useState, useEffect } from "react";
import { CloudLightning, Compass, Globe, Radio, Shield, Sparkles } from "lucide-react";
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
    <header className="relative z-20 flex min-h-16 shrink-0 items-center justify-between border-b border-border bg-header px-4 md:px-6">
      {/* Left: Branding & Organization */}
      <div className="flex min-w-0 items-center gap-3">
        <div className="grid h-10 w-10 shrink-0 place-items-center border border-cyan/50 bg-cyan/10 text-cyan">
          <CloudLightning className="h-5 w-5" />
        </div>
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <span className="font-mono text-[9px] uppercase tracking-[0.18em] text-muted-foreground">
              Ministry of Earth Sciences
            </span>
            <span className="hidden border-l border-border pl-2 font-mono text-[9px] uppercase text-cyan sm:block">
              Government of India
            </span>
          </div>
          <h1 className="truncate font-display text-base font-semibold uppercase tracking-[0.08em] sm:text-lg md:text-xl">
            MoES <span className="text-cyan">Cyclone AI Predictor</span>
          </h1>
        </div>
      </div>

      {/* Middle: Geographic Domain */}
      <div className="hidden items-center gap-2 font-mono text-xs text-muted-foreground lg:flex">
        <Compass className="h-4 w-4 text-cyan" />
        <span className="border border-border/80 bg-panel px-3 py-1 text-foreground">
          NORTH INDIAN OCEAN
        </span>
        <span className="text-cyan">/</span>
        <span className="border border-border/80 bg-panel px-3 py-1 text-foreground">
          BAY OF BENGAL
        </span>
      </div>

      {/* Right: Telemetry & Controls */}
      <div className="flex items-center gap-4 font-mono text-xs">
        {/* System Status Pill */}
        <div className="hidden items-center gap-2 border border-border/70 bg-panel px-3 py-1.5 sm:flex">
          <span className="h-2 w-2 rounded-full bg-status animate-pulse" />
          <span className="text-[10px] uppercase text-muted-foreground">STATUS:</span>
          <span className="text-[10px] font-semibold text-status">
            {isModelReady
              ? "INFERENCE ACTIVE"
              : isBackendOnline
              ? "AI PIPELINE READY"
              : "PROTOTYPE MODE"}
          </span>
        </div>

        {/* Live UTC Clock */}
        <div className="border-l border-border pl-4 text-right">
          <div className="text-[10px] text-muted-foreground">MISSION CLOCK</div>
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
