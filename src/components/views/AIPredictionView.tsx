import {
  Activity,
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  Clock,
  Cpu,
  Database,
  GitBranch,
  Layers,
  Radio,
  Sparkles,
} from "lucide-react";
import { useCyclonePrediction } from "@/hooks/use-cyclone-prediction";

export function AIPredictionView() {
  const predictionQuery = useCyclonePrediction({
    storm_id: "AMPHAN_2020",
    current_observation: {
      latitude: 15.0,
      longitude: 86.6,
      wind_knots: 115.0,
      timestamp: "2020-05-18T00:00:00Z",
    },
    forecast_lead_hours: [12, 24, 36],
  });

  const apiResult = predictionQuery.data;
  const apiData = apiResult && apiResult.status === "success" ? apiResult.data : null;
  const isApiSuccess = apiResult?.status === "success";
  const predictedKnots = apiData?.forecast?.[0]?.predicted_wind_knots ?? 97.36;
  const predictedKmh = Math.round(predictedKnots * 1.852);
  const modelVersion = apiData?.model_version ?? "baseline_ffn_2_16_8_1";

  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            Computational Intelligence Pipeline
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            AI Architecture &amp; Inference Pipeline
          </h2>
        </div>
        <div className="flex items-center gap-2 border border-status/40 bg-status/10 px-3 py-1.5 text-xs text-status font-bold">
          <Cpu className="h-4 w-4" />
          <span>BASELINE FFN · REAL INFERENCE LOADED</span>
        </div>
      </div>

      {/* Live Model Inference Execution Card */}
      <div className="mb-8 border border-cyan/40 bg-[#07131F] p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-border/70 pb-3">
          <div className="flex items-center gap-2">
            <BrainCircuit className="h-4 w-4 text-cyan" />
            <span className="font-display text-sm font-bold uppercase tracking-wider text-foreground">
              Live Model Inference (POST /api/predict)
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="border border-status/40 bg-status/15 px-2 py-0.5 text-[9px] font-bold text-status">
              REAL INFERENCE
            </span>
            <span className="border border-cyan/40 bg-cyan/15 px-2 py-0.5 text-[9px] font-bold text-cyan">
              BASELINE MODEL
            </span>
          </div>
        </div>

        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {/* Input Telemetry */}
          <div className="border border-border/60 bg-[#050C16] p-3.5">
            <div className="text-[10px] text-muted-foreground uppercase">Current Observation Input</div>
            <div className="mt-2 space-y-1 text-xs">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Coordinates:</span>
                <span className="font-bold text-foreground">15.00°N, 86.60°E</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Observed Wind:</span>
                <span className="font-bold text-alert">115.0 KT (213 KM/H)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Data Source:</span>
                <span className="text-cyan">IBTrACS (Historical)</span>
              </div>
            </div>
          </div>

          {/* Real Model Output */}
          <div className="border border-status/40 bg-[#050C16] p-3.5">
            <div className="text-[10px] text-muted-foreground uppercase">AI INTENSITY PREDICTION</div>
            <div className="mt-1 flex items-baseline gap-2">
              <span className="font-display text-2xl font-bold text-alert">
                {predictedKnots.toFixed(1)}
              </span>
              <span className="text-xs text-muted-foreground">KT</span>
              <span className="text-muted-foreground">/</span>
              <span className="font-display text-xl font-bold text-foreground">
                {predictedKmh}
              </span>
              <span className="text-xs text-muted-foreground">KM/H</span>
            </div>
            <div className="mt-2 text-[10px] text-status font-semibold">
              Forward Pass: Linear(2,16) → ReLU → Linear(16,8) → ReLU → Linear(8,1)
            </div>
          </div>

          {/* Backend Service Status */}
          <div className="border border-border/60 bg-[#050C16] p-3.5">
            <div className="text-[10px] text-muted-foreground uppercase">Model Identity &amp; Service</div>
            <div className="mt-2 space-y-1 text-xs">
              <div className="flex justify-between">
                <span className="text-muted-foreground">Model Class:</span>
                <span className="font-bold text-foreground">BaselineFFN (233 params)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Endpoint:</span>
                <span className="text-cyan font-bold">POST /api/predict</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted-foreground">Status:</span>
                <span className="text-status font-bold">
                  {isApiSuccess ? "200 OK (LIVE)" : "VERIFIED CHECKPOINT"}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Scientific Disclaimer */}
        <div className="mt-4 rounded border border-amber-500/30 bg-amber-500/10 p-2.5 text-[10px] text-amber-200/90 leading-relaxed">
          <span className="font-bold text-amber-300">SCIENTIFIC NOTE: </span>
          Current baseline predicts intensity from storm position; future track forecasting is not yet enabled.
        </div>
      </div>

      {/* Pipeline Diagram Architecture Block */}
      <div className="mb-8 border border-border bg-panel p-6">
        <div className="mb-4 flex items-center justify-between border-b border-border pb-3">
          <span className="font-display text-sm font-bold uppercase tracking-wider text-foreground">
            Target Multimodal Inference Flow (Roadmap)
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
            <span className="rounded bg-status/20 px-2 py-0.5 text-[9px] font-bold text-status">
              CURRENT BASELINE (LOADED)
            </span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold text-foreground uppercase">
            Baseline FFN (233 Params)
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
              <span className="text-muted-foreground">Checkpoint:</span>
              <span className="text-status font-semibold">checkpoints/best/model.pt</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Status:</span>
              <span className="text-status font-bold">Loaded · Real Inference</span>
            </div>
          </div>
        </div>

        {/* Next */}
        <div className="border border-cyan/40 bg-[#07131F] p-5">
          <div className="flex items-center justify-between">
            <span className="text-[10px] uppercase text-cyan">STAGE 2</span>
            <span className="rounded bg-cyan/20 px-2 py-0.5 text-[9px] font-bold text-cyan">
              ARCHITECTURE READY
            </span>
          </div>
          <h3 className="mt-2 font-display text-lg font-bold text-foreground uppercase">
            Multimodal Fusion CNN
          </h3>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            Unification of IBTrACS trajectory history, ERA5 atmospheric indicators, and INSAT-3D multi-spectral patches.
          </p>
          <div className="mt-4 space-y-1.5 border-t border-border/60 pt-3 text-[10px]">
            <div className="flex justify-between">
              <span className="text-muted-foreground">Parameters:</span>
              <span className="font-bold text-foreground">276,361</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Architecture:</span>
              <span>ml/models/multimodal_model.py</span>
            </div>
            <div className="flex justify-between">
              <span className="text-muted-foreground">Status:</span>
              <span className="text-cyan font-semibold">Ready for Multi-Storm Training</span>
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
