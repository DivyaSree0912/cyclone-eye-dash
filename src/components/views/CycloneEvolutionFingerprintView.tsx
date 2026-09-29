import { Fingerprint, Info, AlertCircle } from "lucide-react";

const DIMENSIONS = [
  { name: "Motion Dynamics",       icon: "→", domain: "Kinematics",       desc: "Translation speed, bearing, curvature" },
  { name: "Ocean Thermal Enthalpy",icon: "🌊", domain: "Thermodynamics",  desc: "SST, TCHP, ocean heat content" },
  { name: "Core Barometric Deficit",icon:"📉", domain: "Dynamics",        desc: "Pressure deficit vs. ambient" },
  { name: "Eyewall Symmetry",      icon: "🛰", domain: "Satellite",       desc: "INSAT-3D TIR-1 brightness symmetry" },
  { name: "Outflow Divergence",    icon: "↑", domain: "Upper Troposphere", desc: "200 hPa outflow channels" },
  { name: "Shear Resilience",      icon: "↕", domain: "Forcing",         desc: "200–850 hPa vertical shear" },
];

export function CycloneEvolutionFingerprintView() {
  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Evolution Fingerprint</div>
        <h2 className="cg-view-title">Cyclone Evolution Fingerprint</h2>
        <p className="cg-view-sub">
          A proposed multi-dimensional representation of storm evolution across motion, intensity, environment and satellite structure.
        </p>
      </div>

      {/* Description card */}
      <div className="cg-info-notice">
        <div className="flex items-start gap-2">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#1D4ED8]" />
          <div>
            <div className="text-sm font-bold text-[#1E3A8A]">Research Feature — Architecture Blueprint</div>
            <p className="mt-1 text-sm text-[#1E40AF]">
              The Evolution Fingerprint encodes each cyclone observation into a 6-dimensional latent vector capturing distinct aspects of storm state.
              Fingerprints enable analog matching, intensity change detection, and explainability. This feature requires the trained multimodal model.
            </p>
          </div>
        </div>
      </div>

      {/* 6 dimension cards */}
      <div>
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-base font-bold text-[#0F172A]">Six Latent Dimensions</h3>
          <span className="cg-badge-amber">Awaiting multimodal model</span>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {DIMENSIONS.map((d, i) => (
            <div key={i} className="cg-card p-4">
              <div className="mb-3 flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] text-lg">
                  {d.icon}
                </div>
                <div>
                  <div className="text-sm font-bold text-[#0F172A]">{d.name}</div>
                  <div className="text-[10px] font-semibold uppercase tracking-wider text-[#1D4ED8]">{d.domain}</div>
                </div>
              </div>
              <div className="text-[12px] text-[#64748B]">{d.desc}</div>
              <div className="mt-3 rounded-lg border border-dashed border-[#CBD5E1] bg-[#F8FAFC] py-2 text-center text-[11px] text-[#94A3B8]">
                Awaiting multimodal feature extraction
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Planned workflow */}
      <div className="cg-card p-5">
        <div className="mb-4">
          <div className="cg-view-overline">Planned Workflow</div>
          <h3 className="text-base font-bold text-[#0F172A]">Fingerprint Pipeline Architecture</h3>
        </div>
        <div className="flex flex-wrap items-center justify-center gap-2 text-sm">
          {[
            "INSAT-3D IR/WV",
            "ERA5 NWP Fields",
            "IBTrACS Track",
            "→ Multimodal Encoder →",
            "6D Fingerprint Vector",
            "→ Analog Matching",
            "→ Forecast / Explanation",
          ].map((step, i) => (
            step.startsWith("→") ? (
              <span key={i} className="text-[#94A3B8] font-mono text-xs">{step}</span>
            ) : (
              <span key={i} className="cg-arch-box">{step}</span>
            )
          ))}
        </div>
        <div className="mt-4 cg-awaiting" style={{ minHeight: 60 }}>
          <AlertCircle className="h-4 w-4 text-[#94A3B8]" />
          <span className="text-sm text-[#64748B]">Awaiting multimodal model training and connection</span>
        </div>
      </div>
    </div>
  );
}
