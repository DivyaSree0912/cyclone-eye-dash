import { AlertCircle, ArrowDown, Database, Eye, Layers, Lock, Radio, Satellite, ShieldAlert } from "lucide-react";

export function SatelliteAnalysisView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-sans custom-scrollbar bg-[#F5F7FA]">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#2563EB]">
            Earth Observation &amp; Remote Sensing
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#172033]">
            Multi-Spectral Satellite Analysis
          </h2>
        </div>
        <div className="flex items-center gap-2 rounded-lg border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs text-[#2563EB] font-semibold font-mono">
          <Satellite className="h-4 w-4" />
          <span>INSAT-3D RADIOMETER ARCHIVE</span>
        </div>
      </div>

      {/* Dataset Notice */}
      <div className="mb-6 rounded-xl border border-blue-200 bg-blue-50/60 p-4 text-xs">
        <div className="flex items-center gap-2 font-bold text-[#1E3A8A]">
          <AlertCircle className="h-4 w-4 text-[#2563EB]" />
          <span>INSAT-3D MULTI-SPECTRAL RADIOMETER ARCHIVE</span>
        </div>
        <p className="mt-2 text-[#475569] leading-relaxed">
          Preprocessed INSAT-3D multi-spectral radiometer imagery (TIR1, TIR2, WV, MIR, VIS) is ingested and calibrated
          through the pipeline. Spatial alignment and feature extraction are structured in <code className="font-mono text-[#2563EB]">ml/data/insat3d_processor.py</code> and <code className="font-mono text-[#2563EB]">ml/models/multimodal_model.py</code>.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        {/* Source Breakdown Matrix */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="mb-4 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-sm font-bold uppercase tracking-wider text-[#172033]">
              Multi-Source Input Streams
            </span>
            <Satellite className="h-4 w-4 text-[#2563EB]" />
          </div>

          <div className="space-y-3.5">
            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
              <div className="flex items-center justify-between">
                <span className="font-bold text-[#172033]">INSAT-3D (ISRO / MOSDAC Archive)</span>
                <span className="rounded-md bg-blue-50 border border-blue-200 px-2 py-0.5 text-[10px] font-semibold text-[#2563EB]">
                  FOUNDATION READY
                </span>
              </div>
              <p className="mt-1.5 text-xs text-[#64748B] leading-relaxed">
                Spectral Channels: Thermal IR1 (10.8 µm), Thermal IR2 (12.0 µm), Water Vapor (6.8 µm), Visible (0.65 µm).
              </p>
              <div className="mt-2 font-mono text-[11px] text-[#2563EB]">Resolution: 4 km (IR) · 1 km (VIS) · 30-min cadence</div>
            </div>

            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
              <div className="flex items-center justify-between">
                <span className="font-bold text-[#172033]">ERA5 Reanalysis (Copernicus / ECMWF)</span>
                <span className="rounded-md bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-[10px] font-semibold text-[#16A34A]">
                  PIPELINE READY
                </span>
              </div>
              <p className="mt-1.5 text-xs text-[#64748B] leading-relaxed">
                Atmospheric &amp; oceanic variables: SST, 200–850 hPa vertical wind shear, low-level vorticity, geopotential.
              </p>
              <div className="mt-2 font-mono text-[11px] text-[#2563EB]">Resolution: 0.25° grid · Hourly intervals</div>
            </div>

            <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
              <div className="flex items-center justify-between">
                <span className="font-bold text-[#172033]">IBTrACS (NOAA / NCEI)</span>
                <span className="rounded-md bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-[10px] font-semibold text-[#16A34A]">
                  PIPELINE READY
                </span>
              </div>
              <p className="mt-1.5 text-xs text-[#64748B] leading-relaxed">
                Official historical best-track trajectories, storm positions (lat, lon), and sustained wind measurements.
              </p>
              <div className="mt-2 font-mono text-[11px] text-[#2563EB]">Observed Cadence: 6-hourly best-track intervals</div>
            </div>
          </div>
        </div>

        {/* Intended Visual Processing Pipeline */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="mb-4 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-sm font-bold uppercase tracking-wider text-[#172033]">
              Intended Satellite Processing Flow
            </span>
            <Layers className="h-4 w-4 text-[#2563EB]" />
          </div>

          <div className="flex flex-col items-center space-y-2.5 py-2 font-mono text-xs">
            <div className="w-full rounded-lg border border-blue-200 bg-blue-50/80 p-3 text-center">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Input Layer</div>
              <div className="font-bold text-[#2563EB] mt-0.5">Multi-Channel Satellite Patch (C=4, H=64, W=64)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-[#64748B]" />

            <div className="w-full rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3 text-center">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Stage 1: Preprocessing</div>
              <div className="font-semibold text-[#172033] mt-0.5">Storm-Centered Cropping, Calibration &amp; Normalization</div>
            </div>

            <ArrowDown className="h-4 w-4 text-[#64748B]" />

            <div className="w-full rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3 text-center">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Stage 2: Spatial Encoder</div>
              <div className="font-semibold text-[#172033] mt-0.5">2D CNN Backbone (Conv2D → BatchNorm → MaxPool)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-[#64748B]" />

            <div className="w-full rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3 text-center">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Stage 3: Embedding</div>
              <div className="font-semibold text-[#172033] mt-0.5">Visual Feature Representation (128-dim Vector)</div>
            </div>

            <ArrowDown className="h-4 w-4 text-[#64748B]" />

            <div className="w-full rounded-lg border border-blue-200 bg-blue-50/80 p-3 text-center">
              <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Stage 4: Fusion Layer</div>
              <div className="font-bold text-[#2563EB] mt-0.5">Joint Cross-Modal Projection with IBTrACS &amp; ERA5</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
