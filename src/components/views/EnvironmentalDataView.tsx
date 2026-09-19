import { CloudRain, Compass, Database, Layers, ThermometerSun, Wind } from "lucide-react";

export function EnvironmentalDataView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            ECMWF / Copernicus Reanalysis (0.25° Grid)
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            ERA5 Environmental Reanalysis Matrix
          </h2>
        </div>
        <div className="border border-status/40 bg-status/10 px-3 py-1.5 text-xs text-status">
          ERA5 PIPELINE SPECIFICATION READY
        </div>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {/* Metric 1: Sea Surface Temperature */}
        <div className="border border-border bg-panel p-5">
          <div className="flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase text-foreground">Sea Surface Temp</span>
            <ThermometerSun className="h-4 w-4 text-forecast" />
          </div>
          <div className="mt-3 font-display text-3xl font-bold text-foreground">
            30.5°C <span className="text-xs font-mono text-muted-foreground">(303.65 K)</span>
          </div>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            Abnormally warm upper ocean layers in central Bay of Bengal provided immense thermodynamic potential
            energy.
          </p>
          <div className="mt-3 text-[10px] text-status font-semibold">
            STATUS: +2.5°C ABOVE CLIMATOLOGICAL MEAN
          </div>
        </div>

        {/* Metric 2: Vertical Wind Shear */}
        <div className="border border-border bg-panel p-5">
          <div className="flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase text-foreground">Vertical Wind Shear</span>
            <Wind className="h-4 w-4 text-cyan" />
          </div>
          <div className="mt-3 font-display text-3xl font-bold text-foreground">
            7.2 m/s <span className="text-xs font-mono text-muted-foreground">(200–850 hPa)</span>
          </div>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            Low to moderate vertical shear maintained vertical column alignment during the critical rapid
            intensification window.
          </p>
          <div className="mt-3 text-[10px] text-status font-semibold">
            STATUS: HIGHLY FAVORABLE (&lt;10 m/s)
          </div>
        </div>

        {/* Metric 3: Mid-Tropospheric Moisture */}
        <div className="border border-border bg-panel p-5">
          <div className="flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase text-foreground">Relative Humidity (500 hPa)</span>
            <CloudRain className="h-4 w-4 text-cyan" />
          </div>
          <div className="mt-3 font-display text-3xl font-bold text-foreground">
            82% <span className="text-xs font-mono text-muted-foreground">Mid-Level Moist Core</span>
          </div>
          <p className="mt-2 text-[11px] text-muted-foreground leading-relaxed">
            High ambient humidity prevented dry air intrusion into the inner convective core of the system.
          </p>
          <div className="mt-3 text-[10px] text-status font-semibold">
            STATUS: FAVORABLE FOR VORTEX INTEGRITY
          </div>
        </div>
      </div>
    </div>
  );
}
