import { useState } from "react";
import {
  Activity,
  ChevronDown,
  ChevronUp,
  CloudRain,
  Cpu,
  LineChart as LineChartIcon,
  Navigation,
  Table as TableIcon,
  ThermometerSun,
  Wind,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

type AnalyticsTab = "track" | "intensity" | "sst" | "atmosphere" | "telemetry";

// 1. Intensity Trend data (Amphan historical 6-hourly to forecast)
const INTENSITY_DATA = [
  { time: "16-00z", windKnots: 35, windKmh: 65, pressure: 998, type: "Depression" },
  { time: "16-12z", windKnots: 55, windKmh: 100, pressure: 988, type: "Cyclonic Storm" },
  { time: "17-00z", windKnots: 75, windKmh: 140, pressure: 976, type: "Very Severe" },
  { time: "17-12z", windKnots: 115, windKmh: 215, pressure: 948, type: "Extremely Severe" },
  { time: "18-00z", windKnots: 140, windKmh: 260, pressure: 920, type: "Super Cyclone" },
  { time: "18-12z", windKnots: 130, windKmh: 240, pressure: 928, type: "Super Cyclone" },
  { time: "19-00z", windKnots: 115, windKmh: 213, pressure: 935, type: "Extremely Severe" },
  { time: "19-12z", windKnots: 100, windKmh: 185, pressure: 950, type: "Extremely Severe" },
  { time: "20-00z", windKnots: 85, windKmh: 155, pressure: 965, type: "Very Severe (Fcst)" },
  { time: "20-12z", windKnots: 65, windKmh: 120, pressure: 978, type: "Severe (Fcst)" },
  { time: "21-00z", windKnots: 35, windKmh: 65, pressure: 992, type: "Deep Dep (Fcst)" },
];

// 2. Sea Surface Temperature along track (ERA5 profile)
const SST_DATA = [
  { step: "T-48h", sst: 30.8, ocon: 85, threshold: 28.0 },
  { step: "T-36h", sst: 31.2, ocon: 92, threshold: 28.0 },
  { step: "T-24h", sst: 31.0, ocon: 88, threshold: 28.0 },
  { step: "T-12h", sst: 30.7, ocon: 82, threshold: 28.0 },
  { step: "Current", sst: 30.4, ocon: 78, threshold: 28.0 },
  { step: "+12h", sst: 29.8, ocon: 68, threshold: 28.0 },
  { step: "+24h", sst: 29.2, ocon: 55, threshold: 28.0 },
  { step: "+48h", sst: 28.4, ocon: 38, threshold: 28.0 },
];

// 3. Atmospheric Conditions (ERA5 Vertical Shear & Moisture)
const ATMOSPHERE_DATA = [
  { step: "T-24h", shear: 8.2, rh500: 78, vorticity: 14.2 },
  { step: "T-12h", shear: 6.5, rh500: 82, vorticity: 16.8 },
  { step: "Current", shear: 7.1, rh500: 80, vorticity: 15.4 },
  { step: "+12h", shear: 9.8, rh500: 74, vorticity: 13.1 },
  { step: "+24h", shear: 14.2, rh500: 68, vorticity: 9.8 },
  { step: "+48h", shear: 21.5, rh500: 55, vorticity: 5.2 },
];

// 4. Model Telemetry (Loss progression of baseline FFN)
const TELEMETRY_DATA = [
  { epoch: 10, trainLoss: 0.185, valLoss: 0.198 },
  { epoch: 20, trainLoss: 0.112, valLoss: 0.125 },
  { epoch: 40, trainLoss: 0.068, valLoss: 0.082 },
  { epoch: 60, trainLoss: 0.048, valLoss: 0.062 },
  { epoch: 80, trainLoss: 0.038, valLoss: 0.054 },
  { epoch: 100, trainLoss: 0.032, valLoss: 0.051 },
];

export function BottomAnalyticsDrawer() {
  const [isExpanded, setIsExpanded] = useState(false);
  const [activeTab, setActiveTab] = useState<AnalyticsTab>("intensity");

  return (
    <div className="relative z-20 flex flex-col border-t border-border bg-[#060D18] font-mono transition-all duration-300">
      {/* Drawer Control Header Bar */}
      <div className="flex h-10 shrink-0 items-center justify-between border-b border-border/80 bg-[#081220] px-4 text-xs">
        <div className="flex items-center gap-2">
          <Activity className="h-3.5 w-3.5 text-cyan" />
          <span className="font-display font-semibold uppercase tracking-wider text-foreground">
            Meteorological & Model Analytics
          </span>
        </div>

        {/* Tab Navigation Buttons */}
        <div className="flex items-center gap-1 overflow-x-auto text-[10px]">
          {[
            { id: "track", label: "DEMO WAYPOINTS", icon: Navigation },
            { id: "intensity", label: "INTENSITY TREND", icon: Wind },
            { id: "sst", label: "SST PROFILE", icon: ThermometerSun },
            { id: "atmosphere", label: "ATMOSPHERE", icon: CloudRain },
            { id: "telemetry", label: "MODEL TELEMETRY", icon: Cpu },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id as AnalyticsTab);
                  setIsExpanded(true);
                }}
                className={`flex items-center gap-1.5 px-2.5 py-1 uppercase transition-colors ${
                  isActive && isExpanded
                    ? "border-b border-cyan font-bold text-cyan"
                    : "text-muted-foreground hover:text-foreground"
                }`}
              >
                <Icon className="h-3 w-3" />
                <span className="hidden sm:inline">{tab.label}</span>
              </button>
            );
          })}

          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="ml-3 flex items-center gap-1 border border-border/70 bg-panel px-2 py-0.5 text-muted-foreground hover:bg-accent hover:text-foreground"
            title={isExpanded ? "Collapse Analytics" : "Expand Analytics"}
          >
            {isExpanded ? (
              <>
                <span>HIDE</span>
                <ChevronDown className="h-3.5 w-3.5" />
              </>
            ) : (
              <>
                <span>EXPAND</span>
                <ChevronUp className="h-3.5 w-3.5" />
              </>
            )}
          </button>
        </div>
      </div>

      {/* Expanded Chart Body */}
      {isExpanded && (
        <div className="h-64 p-4 overflow-hidden">
          {activeTab === "intensity" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>Maximum Sustained Wind Speed (km/h) & Central Pressure (hPa) Progression</span>
                <span className="text-cyan font-semibold">STORM INTENSITY PROFILE (HISTORICAL DATA)</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={INTENSITY_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="windGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#EF4444" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#EF4444" stopOpacity={0.0} />
                      </linearGradient>
                      <linearGradient id="pressGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#38BDF8" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#38BDF8" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis dataKey="time" stroke="#64748B" tick={{ fontSize: 9 }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 9 }} domain={[40, 300]} />
                    <Tooltip contentStyle={{ backgroundColor: "#091524", borderColor: "#1E293B", fontSize: "11px" }} />
                    <Area type="monotone" dataKey="windKmh" name="Wind (km/h)" stroke="#EF4444" strokeWidth={2} fill="url(#windGrad)" />
                    <Line type="monotone" dataKey="pressure" name="Pressure (hPa)" stroke="#38BDF8" strokeWidth={1.5} dot={false} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "sst" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>ERA5 Sea Surface Temperature (°C) along storm trajectory (28°C Threshold)</span>
                <span className="text-forecast">OCEAN THERMAL CONTENT</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={SST_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis dataKey="step" stroke="#64748B" tick={{ fontSize: 9 }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 9 }} domain={[27, 32]} />
                    <Tooltip contentStyle={{ backgroundColor: "#091524", borderColor: "#1E293B", fontSize: "11px" }} />
                    <Line type="monotone" dataKey="sst" name="SST (°C)" stroke="#F59E0B" strokeWidth={2.5} dot={{ r: 3 }} />
                    <Line type="step" dataKey="threshold" name="Threshold (28°C)" stroke="#EF4444" strokeDasharray="4 4" strokeWidth={1} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "atmosphere" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>ERA5 200–850 hPa Vertical Wind Shear (m/s) & 500 hPa Relative Humidity (%)</span>
                <span className="text-cyan">STEERING & ENVIRONMENTAL FORCING</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={ATMOSPHERE_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis dataKey="step" stroke="#64748B" tick={{ fontSize: 9 }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 9 }} />
                    <Tooltip contentStyle={{ backgroundColor: "#091524", borderColor: "#1E293B", fontSize: "11px" }} />
                    <Bar dataKey="shear" name="Wind Shear (m/s)" fill="#38BDF8" radius={[2, 2, 0, 0]} />
                    <Bar dataKey="rh500" name="Relative Humidity (%)" fill="#10B981" radius={[2, 2, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "telemetry" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-[11px] text-muted-foreground">
                <span>Baseline Neural Network (233 params) Training & Validation Loss</span>
                <span className="text-status">OPTIMIZER: ADAM · MSE LOSS</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={TELEMETRY_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1E293B" />
                    <XAxis dataKey="epoch" stroke="#64748B" tick={{ fontSize: 9 }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 9 }} />
                    <Tooltip contentStyle={{ backgroundColor: "#091524", borderColor: "#1E293B", fontSize: "11px" }} />
                    <Line type="monotone" dataKey="trainLoss" name="Train MSE" stroke="#38BDF8" strokeWidth={2} />
                    <Line type="monotone" dataKey="valLoss" name="Val MSE" stroke="#F59E0B" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "track" && (
            <div className="flex h-full flex-col overflow-y-auto">
              <div className="flex items-center justify-between text-[11px] text-muted-foreground mb-2">
                <span>Multi-Horizon Reference Waypoints (Historical Demo)</span>
                <span className="text-cyan font-semibold">DEMO / HISTORICAL VISUALIZATION</span>
              </div>
              <table className="w-full text-left text-[11px] border border-border/70">
                <thead className="bg-[#091524] text-muted-foreground text-[10px]">
                  <tr>
                    <th className="p-2">HORIZON</th>
                    <th className="p-2">REFERENCE LAT / LON</th>
                    <th className="p-2">WIND (KM/H)</th>
                    <th className="p-2">PRESSURE</th>
                    <th className="p-2">STATUS</th>
                    <th className="p-2">EXPECTED REGION</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border/50">
                  <tr className="hover:bg-accent/40">
                    <td className="p-2 text-cyan font-bold">+24 HOURS</td>
                    <td className="p-2">18.20°N, 87.40°E</td>
                    <td className="p-2 text-alert">195 km/h</td>
                    <td className="p-2">940 hPa</td>
                    <td className="p-2 text-cyan font-semibold">HISTORICAL DEMO</td>
                    <td className="p-2">North Bay of Bengal</td>
                  </tr>
                  <tr className="hover:bg-accent/40">
                    <td className="p-2 text-cyan font-bold">+48 HOURS</td>
                    <td className="p-2">21.80°N, 88.30°E</td>
                    <td className="p-2 text-alert">157 km/h</td>
                    <td className="p-2">965 hPa</td>
                    <td className="p-2 text-cyan font-semibold">HISTORICAL DEMO</td>
                    <td className="p-2">Sundarbans / West Bengal Landfall</td>
                  </tr>
                  <tr className="hover:bg-accent/40">
                    <td className="p-2 text-cyan font-bold">+72 HOURS</td>
                    <td className="p-2">25.10°N, 89.60°E</td>
                    <td className="p-2 text-forecast">83 km/h</td>
                    <td className="p-2">988 hPa</td>
                    <td className="p-2 text-cyan font-semibold">HISTORICAL DEMO</td>
                    <td className="p-2">Inland Dissipation (Bangladesh)</td>
                  </tr>
                </tbody>
              </table>
              <div className="mt-2 text-[9px] text-muted-foreground">
                <span className="text-amber-300 font-bold">SCIENTIFIC NOTE: </span>
                Current baseline predicts intensity from storm position; future track forecasting is not yet enabled.
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
