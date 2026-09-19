import { Calendar, Compass, Database, FileClock, ShieldAlert, Wind } from "lucide-react";

const HISTORICAL_STORMS = [
  {
    id: "amphan-2020",
    name: "SUPER CYCLONE AMPHAN",
    year: 2020,
    basin: "Bay of Bengal",
    dates: "16 May 2020 – 21 May 2020",
    duration: "126 Hours",
    peakWindKnots: 140,
    peakWindKmh: 260,
    minPressure: "920 hPa",
    category: "Super Cyclonic Storm (IMD)",
    points: 44,
    landfall: "Sundarbans / West Bengal",
    dataAvailability: {
      ibtracs: "AVAILABLE (44 Track Points)",
      era5: "AVAILABLE (NetCDF Spec Ready)",
      insat3d: "PENDING (MOSDAC Clearance)",
    },
    status: "Primary Benchmark Event",
  },
  {
    id: "fani-2019",
    name: "EXTREMELY SEVERE CYCLONE FANI",
    year: 2019,
    basin: "Bay of Bengal",
    dates: "26 Apr 2019 – 04 May 2019",
    duration: "186 Hours",
    peakWindKnots: 115,
    peakWindKmh: 215,
    minPressure: "932 hPa",
    category: "Extremely Severe Cyclonic Storm",
    points: 62,
    landfall: "Puri, Odisha",
    dataAvailability: {
      ibtracs: "CATALOGUED (IBTrACS)",
      era5: "ARCHIVED (Copernicus)",
      insat3d: "CATALOGUED (MOSDAC)",
    },
    status: "Secondary Benchmark Event",
  },
  {
    id: "hudhud-2014",
    name: "VERY SEVERE CYCLONE HUDHUD",
    year: 2014,
    basin: "Bay of Bengal",
    dates: "07 Oct 2014 – 14 Oct 2014",
    duration: "168 Hours",
    peakWindKnots: 100,
    peakWindKmh: 185,
    minPressure: "960 hPa",
    category: "Very Severe Cyclonic Storm",
    points: 54,
    landfall: "Visakhapatnam, Andhra Pradesh",
    dataAvailability: {
      ibtracs: "CATALOGUED (IBTrACS)",
      era5: "ARCHIVED (Copernicus)",
      insat3d: "CATALOGUED (MOSDAC)",
    },
    status: "Historical Reference",
  },
];

export function HistoricalStormsView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            Historical Cyclonic Records · North Indian Ocean
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Tropical Cyclone Archive Browser
          </h2>
        </div>
        <div className="border border-border/80 bg-panel px-3 py-1.5 text-xs text-muted-foreground">
          IBTrACS OFFICIAL ARCHIVE
        </div>
      </div>

      {/* Storm Cards Grid */}
      <div className="space-y-4">
        {HISTORICAL_STORMS.map((storm) => (
          <div key={storm.id} className="border border-border bg-panel p-5 transition-colors hover:border-cyan/50">
            <div className="flex flex-wrap items-start justify-between gap-3 border-b border-border/60 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-display text-lg font-bold text-foreground uppercase">{storm.name}</span>
                  <span className="border border-alert/40 bg-alert/15 px-2 py-0.5 text-[9px] font-bold text-alert">
                    {storm.category}
                  </span>
                </div>
                <div className="mt-1 flex items-center gap-3 text-xs text-muted-foreground">
                  <span className="flex items-center gap-1"><Calendar className="h-3.5 w-3.5 text-cyan" /> {storm.dates}</span>
                  <span className="flex items-center gap-1"><Compass className="h-3.5 w-3.5 text-cyan" /> {storm.basin}</span>
                </div>
              </div>
              <span className="rounded border border-cyan/40 bg-cyan/10 px-2 py-1 text-[10px] text-cyan">
                {storm.status}
              </span>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-4 sm:grid-cols-4 text-xs">
              <div className="border border-border/50 bg-[#060D18] p-3">
                <div className="text-[10px] text-muted-foreground">PEAK SUSTAINED WIND</div>
                <div className="mt-1 font-display text-lg font-bold text-alert">
                  {storm.peakWindKmh} KM/H <span className="text-[10px] text-muted-foreground">({storm.peakWindKnots} KT)</span>
                </div>
              </div>

              <div className="border border-border/50 bg-[#060D18] p-3">
                <div className="text-[10px] text-muted-foreground">CENTRAL PRESSURE</div>
                <div className="mt-1 font-display text-lg font-bold text-foreground">
                  {storm.minPressure}
                </div>
              </div>

              <div className="border border-border/50 bg-[#060D18] p-3">
                <div className="text-[10px] text-muted-foreground">TRACK OBSERVATIONS</div>
                <div className="mt-1 font-display text-lg font-bold text-cyan">
                  {storm.points} Points <span className="text-[10px] text-muted-foreground">(6-hr)</span>
                </div>
              </div>

              <div className="border border-border/50 bg-[#060D18] p-3">
                <div className="text-[10px] text-muted-foreground">LANDFALL POINT</div>
                <div className="mt-1 font-display text-xs font-bold text-foreground truncate">
                  {storm.landfall}
                </div>
              </div>
            </div>

            {/* Data Availability Breakdown */}
            <div className="mt-4 border-t border-border/50 pt-3">
              <div className="text-[10px] text-muted-foreground uppercase mb-2">Multi-Modal Data Pipeline Availability</div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[10px]">
                <div className="border border-border/40 bg-[#081220] p-2 flex justify-between">
                  <span className="text-muted-foreground">IBTrACS:</span>
                  <span className="text-status font-semibold">{storm.dataAvailability.ibtracs}</span>
                </div>
                <div className="border border-border/40 bg-[#081220] p-2 flex justify-between">
                  <span className="text-muted-foreground">ERA5 Reanalysis:</span>
                  <span className="text-status font-semibold">{storm.dataAvailability.era5}</span>
                </div>
                <div className="border border-border/40 bg-[#081220] p-2 flex justify-between">
                  <span className="text-muted-foreground">INSAT-3D Satellite:</span>
                  <span className="text-amber-400 font-semibold">{storm.dataAvailability.insat3d}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
