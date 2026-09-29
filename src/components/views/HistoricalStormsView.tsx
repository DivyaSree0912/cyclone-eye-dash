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
      insat3d: "CALIBRATED (Pipeline Ingested)",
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
    <div className="flex-1 overflow-y-auto p-6 font-sans custom-scrollbar bg-[#F5F7FA]">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#2563EB]">
            Historical Cyclonic Records · North Indian Ocean
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#172033]">
            Tropical Cyclone Archive Browser
          </h2>
        </div>
        <div className="rounded-lg border border-[#E2E8F0] bg-white px-3 py-1.5 text-xs text-[#64748B] font-mono shadow-2xs">
          IBTrACS OFFICIAL ARCHIVE
        </div>
      </div>

      {/* Storm Cards Grid */}
      <div className="space-y-4">
        {HISTORICAL_STORMS.map((storm) => (
          <div
            key={storm.id}
            className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs transition-shadow hover:shadow-sm"
          >
            <div className="flex flex-wrap items-start justify-between gap-3 border-b border-[#E2E8F0] pb-3.5">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-lg font-bold text-[#172033] tracking-tight">{storm.name}</span>
                  <span className="rounded-md border border-red-200 bg-red-50 px-2.5 py-0.5 text-[10px] font-bold text-[#DC2626]">
                    {storm.category}
                  </span>
                </div>
                <div className="mt-1 flex items-center gap-4 text-xs text-[#64748B]">
                  <span className="flex items-center gap-1.5 font-mono">
                    <Calendar className="h-3.5 w-3.5 text-[#2563EB]" /> {storm.dates}
                  </span>
                  <span className="flex items-center gap-1.5">
                    <Compass className="h-3.5 w-3.5 text-[#2563EB]" /> {storm.basin}
                  </span>
                </div>
              </div>
              <span className="rounded-md border border-blue-200 bg-blue-50 px-2.5 py-1 text-xs font-semibold text-[#2563EB]">
                {storm.status}
              </span>
            </div>

            <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4 font-mono text-xs">
              <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
                <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Peak Sustained Wind</div>
                <div className="mt-1 text-lg font-bold text-[#DC2626]">
                  {storm.peakWindKmh} km/h <span className="text-xs text-[#64748B] font-normal">({storm.peakWindKnots} kt)</span>
                </div>
              </div>

              <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
                <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Central Pressure</div>
                <div className="mt-1 text-lg font-bold text-[#172033]">
                  {storm.minPressure}
                </div>
              </div>

              <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
                <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Track Observations</div>
                <div className="mt-1 text-lg font-bold text-[#2563EB]">
                  {storm.points} Points <span className="text-xs text-[#64748B] font-normal">(6-hr)</span>
                </div>
              </div>

              <div className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3.5">
                <div className="text-[10px] text-[#64748B] uppercase font-sans font-semibold">Landfall Point</div>
                <div className="mt-1 text-xs font-bold text-[#172033] truncate font-sans">
                  {storm.landfall}
                </div>
              </div>
            </div>

            {/* Data Availability Breakdown */}
            <div className="mt-4 border-t border-[#E2E8F0] pt-3">
              <div className="text-[10px] text-[#64748B] uppercase font-semibold mb-2">
                Multi-Modal Data Pipeline Availability
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs font-mono">
                <div className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] p-2 flex justify-between items-center">
                  <span className="text-[#64748B]">IBTrACS:</span>
                  <span className="text-[#16A34A] font-semibold text-[11px]">{storm.dataAvailability.ibtracs}</span>
                </div>
                <div className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] p-2 flex justify-between items-center">
                  <span className="text-[#64748B]">ERA5:</span>
                  <span className="text-[#16A34A] font-semibold text-[11px]">{storm.dataAvailability.era5}</span>
                </div>
                <div className="rounded-md border border-[#E2E8F0] bg-[#F8FAFC] p-2 flex justify-between items-center">
                  <span className="text-[#64748B]">INSAT-3D:</span>
                  <span className="text-[#2563EB] font-semibold text-[11px]">{storm.dataAvailability.insat3d}</span>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
