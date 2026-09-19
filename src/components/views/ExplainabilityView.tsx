import { AlertCircle, Eye, HelpCircle, Layers, Sparkles, Zap } from "lucide-react";

export function ExplainabilityView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            Explainable AI (XAI) & Attribution
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Model Interpretability & Saliency
          </h2>
        </div>
        <div className="border border-cyan/40 bg-cyan/10 px-3 py-1.5 text-xs text-cyan">
          XAI MODULE — PLANNED
        </div>
      </div>

      {/* Planned Notice */}
      <div className="mb-6 border-l-2 border-cyan bg-[#091624] p-4 text-xs">
        <div className="flex items-center gap-2 font-bold text-cyan">
          <AlertCircle className="h-4 w-4" />
          <span>SCIENTIFIC TRANSPARENCY & DECISION-SUPPORT ASSURANCE</span>
        </div>
        <p className="mt-2 text-muted-foreground leading-relaxed">
          The Explainability Engine will provide pixel-level gradient attribution (Grad-CAM) over INSAT-3D
          convective clouds and integrated gradient feature importance for ERA5 environmental drivers.
          This interface demonstrates the target XAI architecture pending multimodal model training.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* Grad-CAM Saliency Architecture */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-3 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Satellite Grad-CAM Saliency
            </span>
            <Eye className="h-4 w-4 text-cyan" />
          </div>
          <p className="text-[11px] text-muted-foreground">
            Target: Convolutional feature activations from <code className="text-cyan">SatelliteEncoder.features</code>.
            Generates coarse 2D heatmaps highlighting eye-wall convection and outflow feeder bands.
          </p>
          <div className="mt-4 flex h-48 items-center justify-center border border-dashed border-border/70 bg-[#060D18]">
            <div className="text-center text-muted-foreground">
              <Eye className="mx-auto h-8 w-8 text-cyan/50 mb-2" />
              <div className="text-xs font-semibold text-foreground">GRAD-CAM HEATMAP OVERLAY</div>
              <div className="text-[10px] mt-1 text-cyan">Pending trained CNN weights (Phase 9)</div>
            </div>
          </div>
        </div>

        {/* Environmental Feature Contribution */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-3 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Environmental Attribution (SHAP / IG)
            </span>
            <Zap className="h-4 w-4 text-cyan" />
          </div>
          <p className="text-[11px] text-muted-foreground">
            Measures relative contribution of atmospheric factors towards rapid intensification or decay.
          </p>

          {/* Conceptual Feature Bar Display */}
          <div className="mt-4 space-y-3">
            {[
              { name: "Sea Surface Temperature (>30°C)", weight: "Positive Force (+38%)", color: "bg-alert" },
              { name: "Low Vertical Wind Shear (<10 m/s)", weight: "Favorable (+29%)", color: "bg-cyan" },
              { name: "Mid-Tropospheric Moisture (500 hPa)", weight: "Moist Core (+18%)", color: "bg-status" },
              { name: "Upper Tropospheric Outflow", weight: "Divergence (+15%)", color: "bg-forecast" },
            ].map((f) => (
              <div key={f.name} className="border border-border/50 bg-[#060D18] p-2.5">
                <div className="flex justify-between text-[11px]">
                  <span className="font-semibold text-foreground">{f.name}</span>
                  <span className="text-muted-foreground">{f.weight}</span>
                </div>
                <div className="mt-1.5 h-1.5 w-full bg-muted overflow-hidden">
                  <div className={`h-full ${f.color} w-3/4`} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
