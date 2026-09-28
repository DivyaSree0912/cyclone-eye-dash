import { ArrowRight, BrainCircuit, CheckCircle2, Clock, Cpu, GitBranch, Layers, Sparkles } from "lucide-react";

export function AIPredictionView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 border-b border-border/80 pb-4">
        <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
          Computational Intelligence Pipeline
        </div>
        <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
          AI Architecture & Forecast Pipeline
        </h2>
      </div>

      {/* Pipeline Diagram Architecture Block */}
      <div className="mb-8 border border-border bg-panel p-6">
        <div className="mb-4 flex items-center justify-between border-b border-border pb-3">
          <span className="font-display text-sm font-bold uppercase tracking-wider text-foreground">
            Target Multimodal Inference Flow
          </span>
          <span className="border border-cyan/40 bg-cyan/10 px-2 py-0.5 text-[10px] text-cyan">
            PIPELINE SPECIFICATION
          </span>
        </div>

        <div className="grid gap-3 md:grid-cols-5 text-center">
          <div className="border border-border/70 bg-[#070F1A] p-3">
            <div className="text-[10px] text-muted-foreground">MULTI-SOURCE INPUTS</div>
            <div className="mt-1 font-bold text-foreground">IBTrACS + ERA5 + INSAT-3D</div>
            <div className="mt-2 text-[9px] text-muted-foreground">Track + Weather + Imagery</div>
          </div>

          <div className="hidden md:flex items-center justify-center text-cyan">
            <ArrowRight className="h-5 w-5" />
          </div>

          <div className="border border-cyan/40 bg-cyan/10 p-3">
            <div className="text-[10px] text-muted-foreground">MODALITY FUSION</div>
            <div className="mt-1 font-bold text-cyan">MultimodalFusion</div>
            <div className="mt-2 text-[9px] text-cyan/80">Joint Projection (128-dim)</div>
          </div>

          <div className="hidden md:flex items-center justify-center text-cyan">
            <ArrowRight className="h-5 w-5" />
          </div>

          <div className="border border-forecast/40 bg-forecast/10 p-3">
            <div className="text-[10px] text-muted-foreground">DUAL FORECAST HEADS</div>
            <div className="mt-1 font-bold text-forecast">Track + Intensity</div>
            <div className="mt-2 text-[9px] text-forecast/80">24H / 48H / 72H Trajectories</div>
          </div>
        </div>
      </div>

      {/* Model Progression Stages: Current vs Next vs Planned */}
      <div className="grid gap-6 md:grid-cols-3">
        {/* Current */}
        <div className="border border-status/40 bg-[#07131F] p-5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-status">STAGE 1</span>
            <span className="rounded bg-status/20 px-2 py-0.5 text-[9px] font-bold text-status">CURRENT BASELINE</span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold text-foreground uppercase">
            Coordinate Baseline (FFN)
          </h3>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            3-layer Feed-Forward Network strictly mapping coordinates [latitude, longitude] to wind intensity.
          </p>
          <div className="mt-4 space-y-1.5 border-t border-border/60 pt-3 text-[10px]">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Parameters:</span>
              <span className="font-bold text-foreground">233</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Architecture:</span>
              <span>2 → 16 → 8 → 1</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Status:</span>
              <span className="text-status font-semibold">Fully Implemented</span>
            </div>
          </div>
        </div>

        {/* Next */}
        <div className="border border-cyan/40 bg-[#07131F] p-5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-cyan">STAGE 2</span>
            <span className="rounded bg-cyan/20 px-2 py-0.5 text-[9px] font-bold text-cyan">NEXT STAGE</span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold text-foreground uppercase">
            Multimodal Fusion
          </h3>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            Unification of IBTrACS trajectory history, ERA5 atmospheric indicators, and INSAT-3D multi-spectral patches.
          </p>
          <div className="mt-4 space-y-1.5 border-t border-border/60 pt-3 text-[10px]">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Modality Encoders:</span>
              <span className="font-bold text-foreground">MLP + CNN</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Architecture:</span>
              <span>ml/models/multimodal_model.py</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Status:</span>
              <span className="text-cyan font-semibold">Model Architecture Ready</span>
            </div>
          </div>
        </div>

        {/* Planned */}
        <div className="border border-forecast/40 bg-[#07131F] p-5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-forecast">STAGE 3</span>
            <span className="rounded bg-forecast/20 px-2 py-0.5 text-[9px] font-bold text-forecast">PLANNED</span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold text-foreground uppercase">
            Temporal Sequence Model
          </h3>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            Sequence aggregator evaluating ConvLSTM versus Spatio-Temporal Transformer upon satellite dataset inspection.
          </p>
          <div className="mt-4 space-y-1.5 border-t border-border/60 pt-3 text-[10px]">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Backbone:</span>
              <span className="font-bold text-forecast">ConvLSTM / Transformer</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Horizons:</span>
              <span>+24h, +48h, +72h</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Status:</span>
              <span className="text-amber-400 font-semibold">Empirical Selection Pending</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
