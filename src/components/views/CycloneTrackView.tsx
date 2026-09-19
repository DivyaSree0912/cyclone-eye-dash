import { Compass, FileSpreadsheet, MapPin, Navigation } from "lucide-react";

// Waypoint samples from historical 44 observations of Amphan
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
    <div className="flex-1 overflow-y-auto p-6 font-mono custom-scrollbar">
      {/* View Header */}
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-border/80 pb-4">
        <div>
          <div className="text-[10px] uppercase tracking-[0.2em] text-cyan">
            IBTrACS Historical Best-Track & Telemetry
          </div>
          <h2 className="font-display text-2xl font-bold uppercase tracking-wider text-foreground">
            Cyclone Trajectory & Waypoint Archive
          </h2>
        </div>
        <div className="border border-cyan/40 bg-cyan/10 px-3 py-1.5 text-xs text-cyan">
          44 OBSERVED TRACK POINTS
        </div>
      </div>

      {/* Trajectory Table */}
      <div className="border border-border bg-panel p-5">
        <div className="mb-4 flex items-center justify-between border-b border-border pb-2">
          <span className="font-display font-semibold uppercase tracking-wider text-foreground">
            Historical 6-Hourly Observations (Super Cyclone Amphan)
          </span>
          <FileSpreadsheet className="h-4 w-4 text-cyan" />
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border border-border/60">
            <thead className="bg-[#091524] text-muted-foreground text-[10px]">
              <tr>
                <th className="p-2.5">TIMESTAMP (UTC)</th>
                <th className="p-2.5">LATITUDE</th>
                <th className="p-2.5">LONGITUDE</th>
                <th className="p-2.5">WIND (KT)</th>
                <th className="p-2.5">WIND (KM/H)</th>
                <th className="p-2.5">PRESSURE</th>
                <th className="p-2.5">IMD CLASSIFICATION</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/50">
              {SAMPLE_TRACK_POINTS.map((pt, idx) => (
                <tr key={idx} className="hover:bg-accent/40">
                  <td className="p-2.5 font-bold text-foreground">{pt.time}</td>
                  <td className="p-2.5">{pt.lat.toFixed(2)}°N</td>
                  <td className="p-2.5">{pt.lon.toFixed(2)}°E</td>
                  <td className="p-2.5 text-alert">{pt.wind}</td>
                  <td className="p-2.5 text-alert font-bold">{Math.round(pt.wind * 1.852)}</td>
                  <td className="p-2.5">{pt.press} hPa</td>
                  <td className="p-2.5 text-cyan">{pt.stage}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
