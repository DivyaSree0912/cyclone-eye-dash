import { Eye, AlertCircle, Info, BarChart3, Zap } from "lucide-react";

const SECTIONS = [
  {
    title: "Feature Attribution",
    icon: BarChart3,
    method: "Integrated Gradients",
    desc: "Quantifies the contribution of each input feature (lat, lon) to the model output by integrating gradients along a path from baseline to input.",
  },
  {
    title: "Environmental Drivers",
    icon: Zap,
    method: "ERA5 Correlation",
    desc: "Correlates observed atmospheric fields (SST, shear, RH, MSLP) with cyclone intensity to identify dominant thermodynamic and kinematic drivers.",
  },
  {
    title: "Satellite Saliency",
    icon: Eye,
    method: "Gradient-weighted CAM",
    desc: "Highlights pixels in INSAT-3D IR imagery most influential to the model's intensity estimate using class activation mapping.",
  },
  {
    title: "Model Explanation",
    icon: Info,
    method: "SHAP Values",
    desc: "Provides a game-theoretically grounded attribution of feature contributions using SHapley Additive exPlanations.",
  },
];

export function ExplainabilityView() {
  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Explainability (XAI)</div>
        <h2 className="cg-view-title">Model Explainability &amp; Feature Attribution</h2>
        <p className="cg-view-sub">
          Interpretability tools for understanding what drives the model's intensity predictions.
        </p>
      </div>

      {/* Status notice */}
      <div className="cg-notice">
        <div className="flex items-start gap-2">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
          <div>
            <div className="text-sm font-bold text-amber-800">Awaiting Trained Multimodal Model</div>
            <p className="mt-1 text-sm text-amber-700">
              All attribution values shown here require the full multimodal model to be trained and connected.
              The current BaselineFFN only uses 2 inputs (lat, lon), making meaningful attribution trivial and not representative of the planned system.
            </p>
          </div>
        </div>
      </div>

      {/* Attribution sections */}
      <div className="grid gap-4 sm:grid-cols-2">
        {SECTIONS.map((s) => {
          const Icon = s.icon;
          return (
            <div key={s.title} className="cg-card p-5">
              <div className="mb-3 flex items-center gap-3 border-b border-[#E2E8F0] pb-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#EFF6FF] text-[#1D4ED8]">
                  <Icon className="h-4 w-4" />
                </div>
                <div>
                  <div className="text-sm font-bold text-[#0F172A]">{s.title}</div>
                  <div className="text-[11px] font-semibold text-[#1D4ED8]">{s.method}</div>
                </div>
              </div>
              <p className="text-[12px] text-[#64748B] leading-relaxed">{s.desc}</p>
              <div className="mt-4 cg-awaiting" style={{ minHeight: 60 }}>
                <span className="text-[11px] font-semibold text-[#94A3B8]">Awaiting feature attribution</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Supporting / Opposing Factors */}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="cg-card p-5">
          <div className="mb-3 text-sm font-bold text-[#15803D]">⬆ Supporting Factors (Intensification)</div>
          {["Sea Surface Temperature Enthalpy Flux", "Low Vertical Wind Shear (< 15 kt)", "Upper-Tropospheric Outflow Divergence", "Ocean Heat Content Reservoir (> 60 kJ/cm²)"].map(f => (
            <div key={f} className="mb-2 flex items-center justify-between rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-2">
              <span className="text-[12px] text-[#475569]">{f}</span>
              <span className="cg-badge-amber text-[9px]">Awaiting attribution</span>
            </div>
          ))}
        </div>
        <div className="cg-card p-5">
          <div className="mb-3 text-sm font-bold text-[#B91C1C]">⬇ Opposing Factors (Weakening)</div>
          {["Mid-Level Dry Air Inflow (700 hPa)", "Approaching Coastal Land Friction", "Increasing Sea Surface Cooling Wake"].map(f => (
            <div key={f} className="mb-2 flex items-center justify-between rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] px-3 py-2">
              <span className="text-[12px] text-[#475569]">{f}</span>
              <span className="cg-badge-amber text-[9px]">Awaiting attribution</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
