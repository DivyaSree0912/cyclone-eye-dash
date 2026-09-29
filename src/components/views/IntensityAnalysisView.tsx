import { Activity, ShieldAlert, Wind } from "lucide-react";

const IMD_CATEGORIES = [
  { name: "Super Cyclonic Storm (SuCS)", windKmh: "≥ 222 km/h", windKnots: "≥ 120 kt", alert: "Extremely Catastrophic" },
  { name: "Extremely Severe Cyclonic Storm (ESCS)", windKmh: "166–221 km/h", windKnots: "90–119 kt", alert: "Extensive Destruction" },
  { name: "Very Severe Cyclonic Storm (VSCS)", windKmh: "118–165 km/h", windKnots: "64–89 kt", alert: "Severe Destruction" },
  { name: "Severe Cyclonic Storm (SCS)", windKmh: "89–117 km/h", windKnots: "48–63 kt", alert: "Moderate Damage" },
  { name: "Cyclonic Storm (CS)", windKmh: "62–88 km/h", windKnots: "34–47 kt", alert: "Minor Damage" },
  { name: "Deep Depression (DD)", windKmh: "52–61 km/h", windKnots: "28–33 kt", alert: "Squally Winds" },
  { name: "Depression (D)", windKmh: "31–51 km/h", windKnots: "17–27 kt", alert: "Rough Seas" },
];

export function IntensityAnalysisView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-sans custom-scrollbar bg-[#F5F7FA]">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#2563EB]">
            Dvorak Technique &amp; Barometric Telemetry
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#172033]">
            Intensity Evolution &amp; IMD Classification
          </h2>
        </div>
        <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-1.5 text-xs text-[#DC2626] font-semibold font-mono">
          CURRENT: CODE RED (ESCS)
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* IMD Classification Scale */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="mb-3.5 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-sm font-bold uppercase tracking-wider text-[#172033]">
              Official IMD Cyclone Intensity Scale
            </span>
            <ShieldAlert className="h-4 w-4 text-[#2563EB]" />
          </div>

          <div className="space-y-2 text-xs">
            {IMD_CATEGORIES.map((cat, idx) => (
              <div
                key={cat.name}
                className={`rounded-lg border p-3 transition-colors ${
                  idx === 1
                    ? "border-red-300 bg-red-50/60 font-semibold"
                    : "border-[#E2E8F0] bg-[#F8FAFC]"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className={idx === 1 ? "text-[#DC2626] font-bold" : "text-[#172033] font-medium"}>
                    {cat.name}
                  </span>
                  <span className="text-[11px] text-[#64748B] font-mono">{cat.windKmh}</span>
                </div>
                <div className="mt-1 flex justify-between text-[11px] text-[#64748B] font-mono">
                  <span>{cat.windKnots}</span>
                  <span className={idx === 1 ? "text-[#DC2626] font-semibold" : ""}>{cat.alert}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Rapid Intensification (RI) Metrics */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="mb-3.5 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-sm font-bold uppercase tracking-wider text-[#172033]">
              Rapid Intensification (RI) Analysis
            </span>
            <Activity className="h-4 w-4 text-[#2563EB]" />
          </div>
          <p className="text-xs text-[#64748B] leading-relaxed">
            Cyclone Amphan demonstrated a historic Rapid Intensification phase on May 17–18, 2020,
            exploding from a Category 1 equivalent to Category 5 in under 24 hours (+65 kt gain),
            fueled by extraordinary ocean heat content in the central Bay of Bengal.
          </p>

          <div className="mt-4 space-y-3 text-xs font-mono">
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">
                24-Hour Maximum Wind Delta
              </div>
              <div className="mt-1 text-xl font-bold text-[#DC2626]">+120 KM/H (+65 KT)</div>
              <div className="text-[11px] text-[#2563EB] mt-0.5">Threshold for RI is +30 kt in 24 hours</div>
            </div>

            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">
                Lowest Recorded Central Pressure
              </div>
              <div className="mt-1 text-xl font-bold text-[#172033]">920 hPa</div>
              <div className="text-[11px] text-[#64748B] mt-0.5">May 18, 06:00 UTC (Super Cyclone peak)</div>
            </div>

            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">
                Estimated Dvorak T-Number
              </div>
              <div className="mt-1 text-xl font-bold text-[#D97706]">T6.5 – T7.0</div>
              <div className="text-[11px] text-[#64748B] mt-0.5">Clear pinhole eye detected in thermal IR</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
