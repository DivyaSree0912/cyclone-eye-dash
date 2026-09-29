import { AlertCircle, CheckCircle2, Database, Radio, Satellite, ShieldCheck, Waves, Wind } from "lucide-react";
import { useLiveCycloneData } from "@/hooks/use-live-cyclone";

export function LiveMonitoringView() {
  const { data: liveResult, isLoading } = useLiveCycloneData();
  const livePayload = liveResult?.status === "success" ? (liveResult as any).data : null;

  const hasActiveCyclone = Boolean(
    livePayload?.cyclone?.latitude !== null &&
    livePayload?.cyclone?.name &&
    livePayload?.cyclone?.name !== "UNNAMED"
  );

  let statusText = "Checking upstream…";
  let statusClass = "cg-badge-slate";
  let statusColor = "text-[#475569]";
  let statusDot = "bg-slate-400";

  if (livePayload) {
    if (hasActiveCyclone && livePayload.status === "live") {
      statusText = `LIVE — ${livePayload.cyclone?.name}`;
      statusClass = "cg-badge-green";
      statusColor = "text-emerald-700";
      statusDot = "bg-emerald-500 cg-pulse";
    } else if (livePayload.status === "no_active_cyclone" || (!hasActiveCyclone && livePayload.status === "live")) {
      statusText = "NO ACTIVE CYCLONE DETECTED";
      statusClass = "cg-badge-slate";
      statusColor = "text-[#475569]";
      statusDot = "bg-slate-400";
    } else if (livePayload.status === "stale") {
      statusText = "STALE — Upstream cache expired";
      statusClass = "cg-badge-amber";
      statusDot = "bg-amber-400";
    } else if (livePayload.status === "degraded") {
      statusText = "DEGRADED — Partial ingestion";
      statusClass = "cg-badge-amber";
      statusDot = "bg-amber-400";
    } else {
      statusText = "ERROR — Upstream unavailable";
      statusClass = "cg-badge-red";
      statusDot = "bg-red-500";
    }
  }

  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Live Monitoring</div>
        <h2 className="cg-view-title">Real-Time Cyclone Monitoring</h2>
        <p className="cg-view-sub">Live IMD / RSMC advisory ingestion and NWP data pipeline status.</p>
      </div>

      {/* Status banner */}
      <div className={`rounded-xl border p-5 ${hasActiveCyclone ? "border-emerald-200 bg-[#F0FDF4]" : "border-[#E2E8F0] bg-white"}`}>
        <div className="flex items-center gap-3">
          <span className={`h-3 w-3 rounded-full ${statusDot}`} />
          <span className={`text-base font-bold ${statusColor}`}>{isLoading ? "Connecting to upstream…" : statusText}</span>
        </div>
        {!hasActiveCyclone && !isLoading && livePayload && (
          <p className="mt-2 text-sm text-[#64748B]">
            No active cyclone with sufficient structured observations from IMD/RSMC. Platform is operating in archive/historical analysis mode.
          </p>
        )}
      </div>

      {/* Source status grid */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          { label: "IMD / RSMC Advisory", icon: Radio,    status: livePayload ? "ok" : "loading", detail: "Indian Meteorological Department" },
          { label: "NOAA GFS / NWP",       icon: Waves,   status: livePayload?.nwp ? "ok" : (livePayload ? "degraded" : "loading"), detail: "Global Forecast System fields" },
          { label: "INSAT-3D Imagery",      icon: Satellite, status: "planned", detail: "Satellite IR / WV — planned" },
          { label: "IBTrACS Archive",        icon: Database, status: "ok",      detail: "Historical best-track data" },
        ].map(src => {
          const Icon = src.icon;
          const badge = src.status === "ok" ? "cg-badge-green" : src.status === "degraded" ? "cg-badge-amber" : src.status === "planned" ? "cg-badge-slate" : "cg-badge-slate";
          const label = src.status === "ok" ? "Operational" : src.status === "degraded" ? "Degraded" : src.status === "planned" ? "Planned" : "Checking…";
          return (
            <div key={src.label} className="cg-card p-4">
              <div className="mb-2 flex items-center justify-between">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#EFF6FF] text-[#1D4ED8]">
                  <Icon className="h-4 w-4" />
                </div>
                <span className={badge}>{label}</span>
              </div>
              <div className="text-sm font-bold text-[#0F172A]">{src.label}</div>
              <div className="text-[11px] text-[#64748B]">{src.detail}</div>
            </div>
          );
        })}
      </div>

      {/* Live fields */}
      {livePayload?.nwp ? (
        <div className="cg-card p-5">
          <div className="mb-4 flex items-center gap-2 border-b border-[#E2E8F0] pb-3">
            <ShieldCheck className="h-4 w-4 text-emerald-600" />
            <span className="text-sm font-bold text-[#0F172A]">Retrieved NWP Fields (NOAA GFS)</span>
            <span className="cg-badge-green ml-auto">Live</span>
          </div>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 font-mono text-xs">
            {Object.entries(livePayload.nwp).map(([k, v]) => (
              <div key={k} className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-2">
                <div className="text-[10px] uppercase tracking-wider text-[#64748B]">{k}</div>
                <div className="mt-1 font-bold text-[#0F172A]">{String(v)}</div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="cg-card p-5">
          <div className="mb-3 flex items-center gap-2 border-b border-[#E2E8F0] pb-3">
            <Wind className="h-4 w-4 text-[#1D4ED8]" />
            <span className="text-sm font-bold text-[#0F172A]">NWP Fields</span>
          </div>
          <div className="cg-awaiting" style={{ minHeight: 80 }}>
            <AlertCircle className="h-5 w-5 text-[#94A3B8]" />
            <div className="text-sm font-semibold text-[#64748B]">
              {isLoading ? "Fetching NWP data…" : "No NWP fields in current response"}
            </div>
            <div className="text-[11px] text-[#94A3B8]">Fields: u10, v10, t2m, d2m, msl, sst</div>
          </div>
        </div>
      )}

      {/* No fabrication notice */}
      <div className="cg-info-notice">
        <div className="flex items-start gap-2">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-[#1D4ED8]" />
          <div className="text-sm text-[#1E40AF]">
            All values displayed are sourced directly from <strong>GET /api/live/latest</strong>. No wind speeds, coordinates, pressure, or storm names are manufactured. If no active cyclone is detected by IMD/RSMC, the platform operates in archive mode.
          </div>
        </div>
      </div>
    </div>
  );
}
