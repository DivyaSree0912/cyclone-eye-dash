import { AlertCircle, ArrowDown, Database, Eye, Layers, Lock, Radio, Satellite, ShieldAlert } from "lucide-react";

export function SatelliteAnalysisView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            Earth Observation & Remote Sensing
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Multi-Spectral Satellite Analysis
          </h2>
        </div>
        <div className="flex items-center gap-2 border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs text-amber-400">
          <Lock className="h-4 w-4" />
          <span>DATASET INTEGRATION PENDING (MOSDAC Approval)</span>
        </div>
      </div>

      {/* Dataset Clearance Notice */}
      <div className="mb-6 border-l-2 border-amber-500 bg-[#091624] p-4 text-xs">
        <div className="flex items-center gap-2 font-bold text-amber-400">
          <AlertCircle className="h-4 w-4" />
          <span>INSAT-3D HIGH-RESOLUTION RADIOMETER REPOSITORY STATUS</span>
        </div>
        <p className="mt-2 text-muted-foreground leading-relaxed">
          High-resolution 4-channel satellite imagery from India Meteorological Department (IMD) / MOSDAC
          (ISRO) is currently awaiting official clearance. The computational pipeline, CNN feature encoder,
          and multimodal tensor interfaces have been structured in <code className="text-cyan">ml/models/encoders/satellite_encoder.py</code>.
          No synthetic or fabricated imagery is displayed in this view.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Source Breakdown Matrix */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-4 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Multi-Source Input Streams
            </span>
            <Satellite className="h-4 w-4 text-cyan" />
          </div>

          <div className="space-y-4">
            <div className="border border-border/60 bg-[#060D18] p-3.5">
              <div className="flex items-center justify-between">
                <span className="font-bold text-foreground">INSAT-3D (MOSDAC / ISRO)</span>
                <span className="rounded bg-amber-500/20 px-2 py-0.5 text-[9px] text-amber-400">PENDING APPROVAL</span>
              </div>
              <p className="mt-1 text-[11px] text-muted-foreground">
                Spectral Channels: Thermal IR1 (10.8 µm), Thermal IR2 (12.0 µm), Water Vapor (6.8 µm), Visible (0.65 µm).
              </p>
              <div className="mt-2 font-mono text-[10px] text-cyan">Resolution: 4 km (IR) · 1 km (VIS) · 30-min cadence</div>
            </div>

            <div className="border border-border/60 bg-[#060D18] p-3.5">
              <div className="flex items-center justify-between">
                <span className="font-bold text-foreground">ERA5 Reanalysis (Copernicus / ECMWF)</span>
                <span className="rounded bg-status/20 px-2 py-0.5 text-[9px] text-status">PIPELINE READY</span>
              </div>
              <p className="mt-1 text-[11px] text-muted-foreground">
                Atmospheric & oceanic variables: SST, 200–850 hPa vertical wind shear, low-level vorticity, geopotential.
              </p>
              <div className="mt-2 font-mono text-[10px] text-cyan">Resolution: 0.25° grid · Hourly intervals</div>
            </div>

            <div className="border border-border/60 bg-[#060D18] p-3.5">
              <div className="flex items-center justify-between">
                <span className="font-bold text-foreground">IBTrACS (NOAA / NCEI)</span>
                <span className="rounded bg-status/20 px-2 py-0.5 text-[9px] text-status">PIPELINE READY</span>
              </div>
              <p className="mt-1 text-[11px] text-muted-foreground">
                Official historical best-track trajectories, storm positions (lat, lon), and sustained wind measurements.
              </p>
              <div className="mt-2 font-mono text-[10px] text-cyan">Observed Cadence: 6-hourly best-track intervals</div>
            </div>
          </div>
        </div>

        {/* Intended Visual Processing Pipeline */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-4 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Intended Satellite Processing Flow
            </span>
            <Layers className="h-4 w-4 text-cyan" />
          </div>

          <div className="flex flex-col items-center space-y-2 py-2">
            <div className="w-full border border-cyan/40 bg-cyan/10 p-3 text-center">
              <div className="text-[10px] text-muted-foreground">INPUT LAYER</div>
              <div className="font-bold text-cyan">Multi-Channel Satellite Patch (C=4, H=64, W=64)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-muted-foreground" />

            <div className="w-full border border-border/80 bg-[#081220] p-3 text-center">
              <div className="text-[10px] text-muted-foreground">STAGE 1: PREPROCESSING</div>
              <div className="font-semibold text-foreground">Storm-Centered Cropping, Calibration & Normalization</div>
            </div>

            <ArrowDown className="h-4 w-4 text-muted-foreground" />

            <div className="w-full border border-border/80 bg-[#081220] p-3 text-center">
              <div className="text-[10px] text-muted-foreground">STAGE 2: SPATIAL ENCODER</div>
              <div className="font-semibold text-foreground">2D CNN Backbone (Conv2D $\to$ BatchNorm $\to$ MaxPool)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-muted-foreground" />

            <div className="w-full border border-border/80 bg-[#081220] p-3 text-center">
              <div className="text-[10px] text-muted-foreground">STAGE 3: EMBEDDING</div>
              <div className="font-semibold text-foreground">Visual Feature Representation (128-dim Vector)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-muted-foreground" />

            <div className="w-full border border-cyan/40 bg-cyan/10 p-3 text-center">
              <div className="text-[10px] text-muted-foreground">STAGE 4: FUSION LAYER</div>
              <div className="font-bold text-cyan">Joint Cross-Modal Projection with IBTrACS & ERA5</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
