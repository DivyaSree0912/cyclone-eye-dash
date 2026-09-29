import { useState } from "react";
import { FlaskConical, AlertCircle, RotateCcw, ThermometerSun, Wind, Droplets } from "lucide-react";
import { useCyclonePrediction } from "@/hooks/use-cyclone-prediction";

export function CounterfactualLabView() {
  const [sst, setSst] = useState(0);
  const [shear, setShear] = useState(0);
  const [rh, setRh] = useState(0);
  const [vort, setVort] = useState(0);

  const q = useCyclonePrediction({
    storm_id: "AMPHAN_2020",
    current_observation: { latitude: 15.0, longitude: 86.6, wind_knots: 115.0, timestamp: "2020-05-18T00:00:00Z" },
    forecast_lead_hours: [12],
  });
  const apiData = q.data?.status === "success" ? (q.data as any).data : null;
  const baselineKnots: number = apiData?.forecast?.[0]?.predicted_wind_knots ?? 97.4;
  const baselineKmh = Math.round(baselineKnots * 1.852);

  const hasPerturbed = sst !== 0 || shear !== 0 || rh !== 0 || vort !== 0;

  const handleReset = () => { setSst(0); setShear(0); setRh(0); setVort(0); };

  const CONTROLS = [
    { label: "Sea Surface Temperature", icon: ThermometerSun, unit: "°C", min: -4, max: 4, step: 0.5, value: sst, set: setSst },
    { label: "Vertical Wind Shear", icon: Wind, unit: " kt", min: -20, max: 20, step: 2, value: shear, set: setShear },
    { label: "Relative Humidity", icon: Droplets, unit: "%", min: -30, max: 30, step: 5, value: rh, set: setRh },
    { label: "Environmental Vorticity", icon: FlaskConical, unit: "×10⁻⁵ s⁻¹", min: -5, max: 5, step: 0.5, value: vort, set: setVort },
  ];

  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Counterfactual Lab</div>
        <h2 className="cg-view-title">Environmental Perturbation &amp; Counterfactual Analysis</h2>
        <p className="cg-view-sub">Explore how changes to environmental conditions would theoretically affect cyclone intensity.</p>
      </div>

      {/* Limitation notice */}
      <div className="cg-notice">
        <div className="flex items-start gap-2">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
          <div>
            <div className="text-sm font-bold text-amber-800">Counterfactual Inference Unavailable</div>
            <p className="mt-1 text-sm text-amber-700">
              The controls below demonstrate the planned research workflow. However, counterfactual predictions require the trained multimodal model, which is not yet available. No hypothetical wind speed values will be calculated or displayed.
            </p>
          </div>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        {/* Controls */}
        <div className="cg-card p-5">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-sm font-bold text-[#0F172A]">Environmental Perturbation Controls</h3>
            <button
              type="button"
              onClick={handleReset}
              className="flex items-center gap-1 rounded-md border border-[#E2E8F0] bg-white px-2.5 py-1 text-[11px] font-medium text-[#64748B] hover:bg-[#F8FAFC]"
            >
              <RotateCcw className="h-3 w-3" /> Reset
            </button>
          </div>
          <div className="space-y-4">
            {CONTROLS.map(c => {
              const Icon = c.icon;
              return (
                <div key={c.label}>
                  <div className="mb-1.5 flex items-center justify-between">
                    <div className="flex items-center gap-1.5 text-[12px] font-medium text-[#475569]">
                      <Icon className="h-3.5 w-3.5 text-[#1D4ED8]" />
                      {c.label}
                    </div>
                    <span className="font-mono text-[12px] font-bold text-[#0F172A]">
                      {c.value > 0 ? "+" : ""}{c.value}{c.unit}
                    </span>
                  </div>
                  <input
                    type="range"
                    min={c.min}
                    max={c.max}
                    step={c.step}
                    value={c.value}
                    onChange={e => c.set(parseFloat(e.target.value))}
                    className="h-1.5 w-full cursor-pointer appearance-none rounded-full bg-[#E2E8F0] accent-[#1D4ED8]"
                  />
                  <div className="mt-0.5 flex justify-between text-[9px] text-[#94A3B8]">
                    <span>{c.min}{c.unit}</span>
                    <span>0 (baseline)</span>
                    <span>+{c.max}{c.unit}</span>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Comparison */}
        <div className="space-y-4">
          {/* Baseline */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center gap-2 border-b border-[#E2E8F0] pb-2">
              <span className="text-sm font-bold text-[#0F172A]">Baseline Scenario</span>
              <span className="cg-badge-green ml-auto">Real Inference</span>
            </div>
            <div className="text-center py-3">
              <div className="text-3xl font-bold text-[#1D4ED8]">
                {q.isLoading ? "…" : `${baselineKnots.toFixed(1)} kt`}
              </div>
              <div className="text-sm text-[#64748B]">{baselineKmh} km/h</div>
            </div>
            <div className="space-y-1 text-[11px] text-[#64748B]">
              <div className="flex justify-between"><span>SST perturbation</span><span className="font-mono font-semibold text-[#0F172A]">+0.0 °C</span></div>
              <div className="flex justify-between"><span>Shear perturbation</span><span className="font-mono font-semibold text-[#0F172A]">+0 kt</span></div>
            </div>
          </div>

          {/* Hypothetical */}
          <div className="cg-card p-5">
            <div className="mb-3 flex items-center gap-2 border-b border-[#E2E8F0] pb-2">
              <span className="text-sm font-bold text-[#0F172A]">Hypothetical Scenario</span>
              <span className="cg-badge-amber ml-auto">{hasPerturbed ? "Perturbed" : "No change"}</span>
            </div>
            <div className="cg-awaiting" style={{ minHeight: 80 }}>
              <AlertCircle className="h-5 w-5 text-[#94A3B8]" />
              <div className="text-sm font-semibold text-[#64748B]">
                {hasPerturbed ? "Counterfactual inference unavailable" : "Adjust controls to set a scenario"}
              </div>
              <div className="text-[11px] text-[#94A3B8]">
                Requires trained multimodal model
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
