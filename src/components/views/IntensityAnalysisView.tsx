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
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            Dvorak Technique & Barometric Telemetry
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Intensity Evolution & IMD Classification
          </h2>
        </div>
        <div className="border border-alert/40 bg-alert/10 px-3 py-1.5 text-xs text-alert">
          CURRENT: CODE RED (ESCS)
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* IMD Classification Scale */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-3 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Official IMD Cyclone Intensity Scale
            </span>
            <ShieldAlert className="h-4 w-4 text-cyan" />
          </div>

          <div className="space-y-2 text-xs">
            {IMD_CATEGORIES.map((cat, idx) => (
              <div
                key={cat.name}
                className={`border p-2.5 ${
                  idx === 1
                    ? "border-alert bg-alert/15 font-bold"
                    : "border-border/50 bg-[#060D18]"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className={idx === 1 ? "text-alert" : "text-foreground"}>{cat.name}</span>
                  <span className="text-[10px] text-muted-foreground">{cat.windKmh}</span>
                </div>
                <div className="mt-1 flex justify-between text-[10px] text-muted-foreground">
                  <span>{cat.windKnots}</span>
                  <span className={idx === 1 ? "text-alert font-bold" : ""}>{cat.alert}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Rapid Intensification (RI) Metrics */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-3 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Rapid Intensification (RI) Analysis
            </span>
            <Activity className="h-4 w-4 text-cyan" />
          </div>
          <p className="text-[11px] text-muted-foreground leading-relaxed">
            Cyclone Amphan demonstrated a historic Rapid Intensification phase on May 17–18, 2020,
            exploding from a Category 1 equivalent to Category 5 in under 24 hours (+65 kt gain),
            fueled by extraordinary ocean heat content in the central Bay of Bengal.
          </p>

          <div className="mt-4 space-y-3 text-xs">
            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="text-[10px] text-muted-foreground">24-HOUR MAXIMUM WIND DELTA</div>
              <div className="mt-1 font-display text-xl font-bold text-alert">+120 KM/H (+65 KT)</div>
              <div className="text-[10px] text-cyan">Threshold for RI is +30 kt in 24 hours</div>
            </div>

            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="text-[10px] text-muted-foreground">LOWEST RECORDED CENTRAL PRESSURE</div>
              <div className="mt-1 font-display text-xl font-bold text-foreground">920 hPa</div>
              <div className="text-[10px] text-muted-foreground">May 18, 06:00 UTC (Super Cyclone peak)</div>
            </div>

            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="text-[10px] text-muted-foreground">ESTIMATED DVORAK T-NUMBER</div>
              <div className="mt-1 font-display text-xl font-bold text-forecast">T6.5 – T7.0</div>
              <div className="text-[10px] text-muted-foreground">Clear pinhole eye detected in thermal IR</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
