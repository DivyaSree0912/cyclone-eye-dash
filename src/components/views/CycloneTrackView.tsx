import { Compass, FileSpreadsheet, MapPin, Navigation } from "lucide-react";

// Waypoint samples from historical observations of Amphan
const SAMPLE_TRACK_POINTS = [
  { time: "16-00z", lat: 10.4, lon: 86.6, wind: 30, press: 1000, stage: "Depression" },
  { time: "16-12z", lat: 10.9, lon: 86.3, wind: 40, press: 994, stage: "Deep Depression" },
  { time: "17-00z", lat: 11.4, lon: 86.0, wind: 55, press: 988, stage: "Cyclonic Storm" },
  { time: "17-12z", lat: 12.5, lon: 86.4, wind: 80, press: 970, stage: "Very Severe Cyclonic Storm" },
  { time: "18-00z", lat: 13.4, lon: 86.2, wind: 115, press: 940, stage: "Extremely Severe Cyclonic Storm" },
  { time: "18-06z", lat: 13.8, lon: 86.3, wind: 140, press: 920, stage: "Super Cyclonic Storm" },
  { time: "18-18z", lat: 14.5, lon: 86.4, wind: 135, press: 924, stage: "Super Cyclonic Storm" },
  { time: "19-06z", lat: 15.6, lon: 86.7, wind: 120, press: 935, stage: "Extremely Severe Cyclonic Storm" },
  { time: "19-18z", lat: 17.7, lon: 87.1, wind: 105, press: 948, stage: "Extremely Severe Cyclonic Storm" },
  { time: "20-06z", lat: 20.8, lon: 88.0, wind: 90, press: 960, stage: "Very Severe Cyclonic Storm" },
  { time: "20-12z", lat: 21.7, lon: 88.3, wind: 85, press: 965, stage: "Landfall (Sundarbans)" },
];

export function CycloneTrackView() {
  return (
    <div className="flex-1 overflow-y-auto p-6 font-sans custom-scrollbar bg-[#F5F7FA]">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[#E2E8F0] pb-4">
        <div>
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#2563EB]">
            IBTrACS Historical Best-Track &amp; Telemetry
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-[#172033]">
            Cyclone Trajectory &amp; Waypoint Archive
          </h2>
        </div>
        <div className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-1.5 text-xs text-[#2563EB] font-semibold font-mono">
          44 OBSERVED TRACK POINTS
        </div>
      </div>

      {/* Trajectory Table */}
      <div className="rounded-xl border border-[#E2E8F0] bg-white p-5 shadow-xs">
        <div className="mb-4 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
          <span className="text-sm font-bold uppercase tracking-wider text-[#172033]">
            Track Observations (Selected Storm)
          </span>
          <FileSpreadsheet className="h-4 w-4 text-[#2563EB]" />
        </div>

        <div className="overflow-x-auto rounded-lg border border-[#E2E8F0]">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-[#F8FAFC] text-[#64748B] text-[10px] uppercase border-b border-[#E2E8F0]">
              <tr>
                <th className="p-2.5">Timestamp (UTC)</th>
                <th className="p-2.5">Latitude</th>
                <th className="p-2.5">Longitude</th>
                <th className="p-2.5">Wind (kt)</th>
                <th className="p-2.5">Wind (km/h)</th>
                <th className="p-2.5">Pressure</th>
                <th className="p-2.5">IMD Classification</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {SAMPLE_TRACK_POINTS.map((pt, idx) => (
                <tr key={idx} className="hover:bg-slate-50 transition-colors">
                  <td className="p-2.5 font-bold text-[#172033]">{pt.time}</td>
                  <td className="p-2.5 text-[#172033]">{pt.lat.toFixed(2)}°N</td>
                  <td className="p-2.5 text-[#172033]">{pt.lon.toFixed(2)}°E</td>
                  <td className="p-2.5 text-[#DC2626] font-semibold">{pt.wind}</td>
                  <td className="p-2.5 text-[#DC2626] font-bold">{Math.round(pt.wind * 1.852)}</td>
                  <td className="p-2.5 text-[#172033]">{pt.press} hPa</td>
                  <td className="p-2.5 text-[#2563EB] font-medium">{pt.stage}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
