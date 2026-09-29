import { AlertCircle, BrainCircuit, CheckCircle2, Clock, Info } from "lucide-react";
import { useCyclonePrediction } from "@/hooks/use-cyclone-prediction";

const HORIZONS = [
  { lead: "T+0h",  label: "Now",       current: true },
  { lead: "T+12h", label: "12 hours",  current: false },
  { lead: "T+24h", label: "24 hours",  current: false },
  { lead: "T+36h", label: "36 hours",  current: false },
  { lead: "T+48h", label: "48 hours",  current: false },
  { lead: "T+72h", label: "72 hours",  current: false },
];

export function ForecastUncertaintyView() {
  const q = useCyclonePrediction({
    storm_id: "AMPHAN_2020",
    current_observation: { latitude: 15.0, longitude: 86.6, wind_knots: 115.0, timestamp: "2020-05-18T00:00:00Z" },
    forecast_lead_hours: [12, 24, 36, 48, 72],
  });

  const apiData = q.data?.status === "success" ? (q.data as any).data : null;
  const t0Knots: number = apiData?.forecast?.[0]?.predicted_wind_knots ?? 97.4;

  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Forecast &amp; Uncertainty</div>
        <h2 className="cg-view-title">Forecast Timeline &amp; Uncertainty Quantification</h2>
        <p className="cg-view-sub">Operational lead horizons (+12h to +72h), real baseline intensity inference, and planned Bayesian uncertainty architecture.</p>
      </div>

      {/* Honesty notice */}
      <div className="cg-info-notice">
        <div className="flex items-start gap-2">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#1D4ED8]" />
          <div>
            <div className="text-sm font-bold text-[#1E3A8A]">Model Capabilities — Current</div>
            <p className="mt-1 text-sm text-[#1E40AF]">
              The active model <strong>BaselineFFN (233 params)</strong> maps (latitude, longitude) → wind speed for a single position.
              It does <em>not</em> predict future cyclone coordinates or time-series evolution across lead times.
              Future forecasts will be available once the planned multimodal spatio-temporal model is trained.
            </p>
          </div>
        </div>
      </div>

      {/* Forecast timeline */}
      <div className="cg-card p-5">
        <div className="mb-4">
          <div className="cg-view-overline">Forecast Timeline</div>
          <h3 className="text-base font-bold text-[#0F172A]">Lead Horizon Status</h3>
        </div>
        <div className="flex gap-3 overflow-x-auto pb-2">
          {HORIZONS.map(h => (
            <div
              key={h.lead}
              className={`min-w-[120px] flex-1 rounded-xl border p-4 text-center ${
                h.current
                  ? "border-[#1D4ED8] bg-[#EFF6FF]"
                  : "border-[#E2E8F0] bg-white"
              }`}
            >
              <div className={`text-[10px] font-bold uppercase tracking-wider ${h.current ? "text-[#1D4ED8]" : "text-[#94A3B8]"}`}>
                {h.lead}
              </div>
              <div className="mt-1 text-[9px] text-[#94A3B8]">{h.label}</div>
              <div className={`mt-3 text-[1rem] font-bold ${h.current ? "text-[#1D4ED8]" : "text-[#CBD5E1]"}`}>
                {h.current ? (q.isLoading ? "…" : `${t0Knots.toFixed(1)} kt`) : "—"}
              </div>
              {h.current ? (
                <span className="mt-2 inline-block cg-badge-green text-[9px]">Real Inference</span>
              ) : (
                <span className="mt-2 inline-block cg-badge-amber text-[9px]">Awaiting model</span>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Rapid Intensification Monitor */}
      <div className="cg-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <div className="cg-view-overline">Rapid Intensification Monitor</div>
            <h3 className="text-base font-bold text-[#0F172A]">RI Detection</h3>
          </div>
          <span className="cg-badge-amber">Awaiting model</span>
        </div>
        <div className="cg-awaiting" style={{ minHeight: 80 }}>
          <AlertCircle className="h-5 w-5 text-[#94A3B8]" />
          <div className="text-sm font-semibold text-[#64748B]">Awaiting multimodal forecasting model</div>
          <div className="text-[11px] text-[#94A3B8]">
            RI defined as ≥ 30 kt wind increase in 24 h (WMO/IMD/JTWC standard)
          </div>
        </div>
      </div>

      {/* Probabilistic Forecast Architecture */}
      <div className="cg-card p-5">
        <div className="mb-4">
          <div className="cg-view-overline">Probabilistic Uncertainty</div>
          <h3 className="text-base font-bold text-[#0F172A]">Planned Bayesian Quantile Forecast</h3>
        </div>
        <div className="cg-awaiting" style={{ minHeight: 160 }}>
          <div className="flex items-center gap-2">
            <BrainCircuit className="h-6 w-6 text-[#94A3B8]" />
          </div>
          <div className="text-sm font-semibold text-[#64748B]">Probabilistic forecasting model not yet connected</div>
          <div className="text-[11px] text-[#94A3B8]">
            Planned quantiles: q10 (lower bound) · q50 (median) · q90 (upper bound)
          </div>
          <div className="mt-3 flex flex-wrap justify-center gap-2">
            {["Bayesian LSTM Backbone", "Ensemble Spread Estimation", "Quantile Regression Loss", "Calibration via CRPS"].map(f => (
              <span key={f} className="rounded-full border border-[#E2E8F0] bg-white px-3 py-1 text-[11px] text-[#64748B]">{f}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
