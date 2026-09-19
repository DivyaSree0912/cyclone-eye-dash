import { AlertTriangle, Compass, Radio, ShieldAlert, Waves, Wind } from "lucide-react";

export function LiveMonitoringView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-alert">
            Operational Disaster Risk Stream
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Live Coastal Monitoring & Early Warning
          </h2>
        </div>
        <div className="flex items-center gap-2 border border-alert/40 bg-alert/10 px-3 py-1.5 text-xs text-alert font-bold">
          <ShieldAlert className="h-4 w-4" />
          <span>IMD BULLETIN #18 · CODE RED</span>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Coastal Sector Warning Matrix */}
        <div className="border border-border bg-panel p-5 lg:col-span-2">
          <div className="mb-4 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Coastal Sector Threat Matrix
            </span>
            <AlertTriangle className="h-4 w-4 text-alert" />
          </div>

          <div className="space-y-3 text-xs">
            <div className="border border-alert/40 bg-alert/8 p-3.5">
              <div className="flex justify-between items-center">
                <span className="font-bold text-alert">WEST BENGAL COAST (Sundarbans / Digha / Sagar Island)</span>
                <span className="rounded bg-alert/20 px-2 py-0.5 text-[9px] font-bold text-alert">IMMINENT LANDFALL</span>
              </div>
              <div className="mt-2 grid grid-cols-3 gap-2 text-[11px]">
                <div><span className="text-muted-foreground">Wind:</span> 155–165 km/h gusting 185</div>
                <div><span className="text-muted-foreground">Storm Surge:</span> 4.0 – 5.5 meters</div>
                <div><span className="text-muted-foreground">Rainfall:</span> Extremely Heavy (&gt;200mm)</div>
              </div>
            </div>

            <div className="border border-alert/40 bg-alert/8 p-3.5">
              <div className="flex justify-between items-center">
                <span className="font-bold text-alert">NORTH ODISHA COAST (Balasore / Bhadrak / Kendrapara)</span>
                <span className="rounded bg-alert/20 px-2 py-0.5 text-[9px] font-bold text-alert">GALE WIND WARNING</span>
              </div>
              <div className="mt-2 grid grid-cols-3 gap-2 text-[11px]">
                <div><span className="text-muted-foreground">Wind:</span> 100–110 km/h gusting 125</div>
                <div><span className="text-muted-foreground">Storm Surge:</span> 2.0 – 3.0 meters</div>
                <div><span className="text-muted-foreground">Rainfall:</span> Heavy to Very Heavy</div>
              </div>
            </div>

            <div className="border border-forecast/40 bg-forecast/8 p-3.5">
              <div className="flex justify-between items-center">
                <span className="font-bold text-forecast">BANGLADESH COAST (Khulna / Barisal / Satkhira)</span>
                <span className="rounded bg-forecast/20 px-2 py-0.5 text-[9px] font-bold text-forecast">SEVERE RISK</span>
              </div>
              <div className="mt-2 grid grid-cols-3 gap-2 text-[11px]">
                <div><span className="text-muted-foreground">Wind:</span> 140–150 km/h gusting 165</div>
                <div><span className="text-muted-foreground">Storm Surge:</span> 3.0 – 4.5 meters</div>
                <div><span className="text-muted-foreground">Rainfall:</span> Inundation Alert</div>
              </div>
            </div>
          </div>
        </div>

        {/* Quadrant Wind Radii Telemetry */}
        <div className="border border-border bg-panel p-5">
          <div className="mb-4 flex items-center justify-between border-b border-border pb-2">
            <span className="font-display font-semibold uppercase tracking-wider text-foreground">
              Wind Radii Geometry
            </span>
            <Wind className="h-4 w-4 text-cyan" />
          </div>

          <div className="space-y-3 text-xs">
            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="flex justify-between text-[10px] text-muted-foreground">
                <span>64 KNOT (HURRICANE FORCE)</span>
                <span className="text-alert font-bold">120 KM RADIUS</span>
              </div>
              <div className="mt-1.5 grid grid-cols-2 gap-1 text-[10px]">
                <div>NE: 130 km · SE: 120 km</div>
                <div>SW: 90 km · NW: 110 km</div>
              </div>
            </div>

            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="flex justify-between text-[10px] text-muted-foreground">
                <span>50 KNOT (STORM FORCE)</span>
                <span className="text-forecast font-bold">180 KM RADIUS</span>
              </div>
              <div className="mt-1.5 grid grid-cols-2 gap-1 text-[10px]">
                <div>NE: 190 km · SE: 175 km</div>
                <div>SW: 140 km · NW: 160 km</div>
              </div>
            </div>

            <div className="border border-border/50 bg-[#060D18] p-3">
              <div className="flex justify-between text-[10px] text-muted-foreground">
                <span>34 KNOT (GALE FORCE)</span>
                <span className="text-cyan font-bold">255 KM RADIUS</span>
              </div>
              <div className="mt-1.5 grid grid-cols-2 gap-1 text-[10px]">
                <div>NE: 270 km · SE: 250 km</div>
                <div>SW: 190 km · NW: 220 km</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
