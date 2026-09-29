import { useState, useEffect } from "react";
import { CloudLightning, Database, Activity, Cpu, Clock } from "lucide-react";
import { useBackendHealth } from "@/hooks/use-backend-health";
import { useLiveCycloneData } from "@/hooks/use-live-cyclone";

interface CommandHeaderProps {
  onOpenIntro: () => void;
}

export function CommandHeader({ onOpenIntro }: CommandHeaderProps) {
  const [timeStr, setTimeStr] = useState<string>("");
  const { data: healthResult } = useBackendHealth();
  const { data: liveResult } = useLiveCycloneData();

  useEffect(() => {
    const update = () => {
      const now = new Date();
      setTimeStr(now.toUTCString().replace("GMT", "UTC").slice(5));
    };
    update();
    const id = setInterval(update, 1000);
    return () => clearInterval(id);
  }, []);

  const isModelReady = healthResult?.status === "success" && (healthResult as any).data?.model_loaded;
  const livePayload = liveResult?.status === "success" ? (liveResult as any).data : null;
  const hasActiveCyclone = Boolean(
    livePayload?.cyclone?.name && livePayload.cyclone.name !== "UNNAMED" &&
    livePayload.cyclone.latitude !== null
  );

  let modeLabel = "ARCHIVE MODE";
  let modeColor = "bg-slate-100 text-slate-600 border-slate-200";
  if (hasActiveCyclone && livePayload?.status === "live") {
    modeLabel = "LIVE";
    modeColor = "bg-emerald-50 text-emerald-700 border-emerald-200";
  }

  return (
    <header className="z-30 flex h-14 shrink-0 items-center justify-between border-b border-[#E2E8F0] bg-white px-4 shadow-sm">
      {/* Logo */}
      <div className="flex items-center gap-3 cursor-pointer" onClick={onOpenIntro} title="Return to intro">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#1D4ED8] text-white">
          <CloudLightning className="h-4 w-4" />
        </div>
        <div>
          <div className="text-base font-bold leading-none text-[#0F172A]">
            Cyclo<span className="text-[#1D4ED8]">Gen</span>
          </div>
          <div className="text-[10px] font-medium text-[#64748B] leading-none mt-0.5">
            Cyclone Intelligence Platform
          </div>
        </div>
      </div>

      {/* Center status pills */}
      <div className="hidden lg:flex items-center gap-2">
        {/* Mode pill */}
        <span className={`flex items-center gap-1.5 rounded-full border px-3 py-1 text-[11px] font-semibold ${modeColor}`}>
          <span className={`h-1.5 w-1.5 rounded-full ${hasActiveCyclone ? "bg-emerald-500 cg-pulse" : "bg-slate-400"}`} />
          {modeLabel}
        </span>

        {/* Model status */}
        <span className="flex items-center gap-1.5 rounded-full border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-1 text-[11px] font-medium text-[#475569]">
          <Cpu className="h-3 w-3 text-[#1D4ED8]" />
          <span className="font-semibold text-[#0F172A]">BaselineFFN</span>
          <span className="text-[#94A3B8]">·</span>
          <span>233 params</span>
          <span className={`h-1.5 w-1.5 rounded-full ml-0.5 ${isModelReady ? "bg-emerald-500" : "bg-amber-400"}`} />
        </span>

        {/* Data pill */}
        <span className="flex items-center gap-1.5 rounded-full border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-1 text-[11px] font-medium text-[#475569]">
          <Database className="h-3 w-3 text-[#1D4ED8]" />
          IBTrACS · ERA5 · IMD
        </span>
      </div>

      {/* Right: time */}
      <div className="flex items-center gap-3">
        <div className="hidden sm:flex items-center gap-1.5 rounded-full border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-1 text-[11px] font-mono font-medium text-[#475569]">
          <Clock className="h-3 w-3" />
          {timeStr || "Loading…"}
        </div>
      </div>
    </header>
  );
}
