import { CloudRain, Compass, Database, Layers, ThermometerSun, Wind } from "lucide-react";

export function EnvironmentalDataView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-sans custom-scrollbar bg-[#F5F7FA]">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#2563EB]">
            ECMWF / Copernicus Reanalysis (0.25° Grid)
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#172033]">
            ERA5 Environmental Reanalysis Matrix
          </h2>
        </div>
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs text-[#16A34A] font-semibold font-mono">
          ERA5 PIPELINE SPECIFICATION READY
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {/* Metric 1: Sea Surface Temperature */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-xs font-bold uppercase tracking-wider text-[#172033]">Sea Surface Temp</span>
            <ThermometerSun className="h-4 w-4 text-[#D97706]" />
          </div>
          <div className="mt-3.5 text-3xl font-bold text-[#172033] font-mono">
            30.5°C <span className="text-xs text-[#64748B] font-normal">(303.65 K)</span>
          </div>
          <p className="mt-2 text-xs text-[#64748B] leading-relaxed">
            Abnormally warm upper ocean layers in central Bay of Bengal provided immense thermodynamic potential energy.
          </p>
          <div className="mt-3.5 rounded-md bg-amber-50 border border-amber-200 p-2 text-[10px] text-[#D97706] font-semibold font-mono">
            STATUS: +2.5°C ABOVE CLIMATOLOGICAL MEAN
          </div>
        </div>

        {/* Metric 2: Vertical Wind Shear */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-xs font-bold uppercase tracking-wider text-[#172033]">Vertical Wind Shear</span>
            <Wind className="h-4 w-4 text-[#2563EB]" />
          </div>
          <div className="mt-3.5 text-3xl font-bold text-[#172033] font-mono">
            7.2 m/s <span className="text-xs text-[#64748B] font-normal">(200–850 hPa)</span>
          </div>
          <p className="mt-2 text-xs text-[#64748B] leading-relaxed">
            Low to moderate vertical shear maintained vertical column alignment during the critical rapid intensification window.
          </p>
          <div className="mt-3.5 rounded-md bg-emerald-50 border border-emerald-200 p-2 text-[10px] text-[#16A34A] font-semibold font-mono">
            STATUS: HIGHLY FAVORABLE (&lt;10 m/s)
          </div>
        </div>

        {/* Metric 3: Mid-Tropospheric Moisture */}
        <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
          <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <span className="text-xs font-bold uppercase tracking-wider text-[#172033]">Relative Humidity (500 hPa)</span>
            <CloudRain className="h-4 w-4 text-[#2563EB]" />
          </div>
          <div className="mt-3.5 text-3xl font-bold text-[#172033] font-mono">
            82% <span className="text-xs text-[#64748B] font-normal">Mid-Level Moist Core</span>
          </div>
          <p className="mt-2 text-xs text-[#64748B] leading-relaxed">
            High ambient humidity prevented dry air intrusion into the inner convective core of the system.
          </p>
          <div className="mt-3.5 rounded-md bg-emerald-50 border border-emerald-200 p-2 text-[10px] text-[#16A34A] font-semibold font-mono">
            STATUS: FAVORABLE FOR VORTEX INTEGRITY
          </div>
        </div>
      </div>
    </div>
  );
}
