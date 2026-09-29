import { useState } from "react";
import {
  Activity,
  ChevronDown,
  ChevronUp,
  CloudRain,
  Cpu,
  Navigation,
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
    <div className="relative z-20 flex flex-col border-t border-[#E2E8F0] bg-white font-sans transition-all duration-300 shadow-sm">
      {/* Drawer Control Header Bar */}
      <div className="flex h-11 shrink-0 items-center justify-between border-b border-[#E2E8F0] bg-white px-4 text-xs">
        <div className="flex items-center gap-2">
          <Activity className="h-4 w-4 text-[#2563EB]" />
          <span className="font-semibold uppercase tracking-wider text-[#172033]">
            Meteorological &amp; Model Analytics
          </span>
        </div>

        {/* Tab Navigation Buttons */}
        <div className="flex items-center gap-1 overflow-x-auto text-[11px] font-medium">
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
                className={`flex items-center gap-1.5 px-3 py-1.5 transition-colors ${
                  isActive && isExpanded
                    ? "border-b-2 border-[#2563EB] font-semibold text-[#2563EB]"
                    : "text-[#64748B] hover:text-[#172033]"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">{tab.label}</span>
              </button>
            );
          })}

          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="ml-3 flex items-center gap-1 rounded-md border border-[#E2E8F0] bg-[#F8FAFC] px-2.5 py-1 text-xs text-[#64748B] hover:bg-[#F1F5F9] hover:text-[#172033] transition-colors"
            title={isExpanded ? "Collapse Analytics" : "Expand Analytics"}
          >
            {isExpanded ? (
              <>
                <span>Hide</span>
                <ChevronDown className="h-3.5 w-3.5" />
              </>
            ) : (
              <>
                <span>Expand</span>
                <ChevronUp className="h-3.5 w-3.5" />
              </>
            )}
          </button>
        </div>
      </div>

      {/* Expanded Chart Body */}
      {isExpanded && (
        <div className="h-64 p-4 overflow-hidden bg-[#F8FAFC]">
          {activeTab === "intensity" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-xs text-[#64748B]">
                <span>Maximum Sustained Wind Speed (km/h) &amp; Central Pressure (hPa) Progression</span>
                <span className="text-[#2563EB] font-semibold font-mono text-[11px]">
                  STORM INTENSITY PROFILE (HISTORICAL DATA)
                </span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={INTENSITY_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <defs>
                      <linearGradient id="windGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#DC2626" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#DC2626" stopOpacity={0.0} />
                      </linearGradient>
                      <linearGradient id="pressGrad" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#2563EB" stopOpacity={0.15} />
                        <stop offset="95%" stopColor="#2563EB" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="time" stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} domain={[40, 300]} />
                    <Tooltip contentStyle={{ backgroundColor: "#FFFFFF", borderColor: "#E2E8F0", borderRadius: "8px", fontSize: "11px", color: "#172033", boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} />
                    <Area type="monotone" dataKey="windKmh" name="Wind (km/h)" stroke="#DC2626" strokeWidth={2} fill="url(#windGrad)" />
                    <Line type="monotone" dataKey="pressure" name="Pressure (hPa)" stroke="#2563EB" strokeWidth={1.5} dot={false} />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "sst" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-xs text-[#64748B]">
                <span>ERA5 Sea Surface Temperature (°C) along storm trajectory (28°C Threshold)</span>
                <span className="text-[#D97706] font-semibold font-mono text-[11px]">OCEAN THERMAL CONTENT</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={SST_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="step" stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} domain={[27, 32]} />
                    <Tooltip contentStyle={{ backgroundColor: "#FFFFFF", borderColor: "#E2E8F0", borderRadius: "8px", fontSize: "11px", color: "#172033", boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} />
                    <Line type="monotone" dataKey="sst" name="SST (°C)" stroke="#D97706" strokeWidth={2} dot={{ r: 3 }} />
                    <Line type="step" dataKey="threshold" name="Threshold (28°C)" stroke="#DC2626" strokeDasharray="4 4" strokeWidth={1} dot={false} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "atmosphere" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-xs text-[#64748B]">
                <span>ERA5 200–850 hPa Vertical Wind Shear (m/s) &amp; 500 hPa Relative Humidity (%)</span>
                <span className="text-[#2563EB] font-semibold font-mono text-[11px]">STEERING &amp; FORCING</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={ATMOSPHERE_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="step" stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <Tooltip contentStyle={{ backgroundColor: "#FFFFFF", borderColor: "#E2E8F0", borderRadius: "8px", fontSize: "11px", color: "#172033", boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} />
                    <Bar dataKey="shear" name="Wind Shear (m/s)" fill="#2563EB" radius={[3, 3, 0, 0]} />
                    <Bar dataKey="rh500" name="Relative Humidity (%)" fill="#16A34A" radius={[3, 3, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "telemetry" && (
            <div className="flex h-full flex-col">
              <div className="flex items-center justify-between text-xs text-[#64748B]">
                <span>Baseline Neural Network (233 params) Training &amp; Validation Loss</span>
                <span className="text-[#16A34A] font-semibold font-mono text-[11px]">OPTIMIZER: ADAM · MSE LOSS</span>
              </div>
              <div className="mt-2 h-52 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={TELEMETRY_DATA} margin={{ top: 5, right: 20, left: -10, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis dataKey="epoch" stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <YAxis stroke="#64748B" tick={{ fontSize: 10, fill: "#64748B" }} />
                    <Tooltip contentStyle={{ backgroundColor: "#FFFFFF", borderColor: "#E2E8F0", borderRadius: "8px", fontSize: "11px", color: "#172033", boxShadow: "0 4px 6px -1px rgb(0 0 0 / 0.1)" }} />
                    <Line type="monotone" dataKey="trainLoss" name="Train MSE" stroke="#2563EB" strokeWidth={2} />
                    <Line type="monotone" dataKey="valLoss" name="Val MSE" stroke="#D97706" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {activeTab === "track" && (
            <div className="flex h-full flex-col overflow-y-auto">
              <div className="flex items-center justify-between text-xs text-[#64748B] mb-2">
                <span>Multi-Horizon Reference Waypoints (Historical Demo)</span>
                <span className="text-[#2563EB] font-semibold font-mono text-[11px]">
                  DEMO / HISTORICAL VISUALIZATION
                </span>
              </div>
              <div className="overflow-x-auto rounded-lg border border-[#E2E8F0] bg-white">
                <table className="w-full text-left text-xs font-mono">
                  <thead className="bg-[#F8FAFC] text-[#64748B] text-[10px] uppercase border-b border-[#E2E8F0]">
                    <tr>
                      <th className="p-2.5">Horizon</th>
                      <th className="p-2.5">Reference Position</th>
                      <th className="p-2.5">Wind Speed</th>
                      <th className="p-2.5">Pressure</th>
                      <th className="p-2.5">Status</th>
                      <th className="p-2.5">Region</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E2E8F0]">
                    <tr className="hover:bg-slate-50">
                      <td className="p-2.5 text-[#2563EB] font-bold">+24 HOURS</td>
                      <td className="p-2.5">18.20°N, 87.40°E</td>
                      <td className="p-2.5 text-[#DC2626] font-semibold">195 km/h</td>
                      <td className="p-2.5">940 hPa</td>
                      <td className="p-2.5 text-[#2563EB] font-semibold">HISTORICAL DEMO</td>
                      <td className="p-2.5 text-[#64748B]">North Bay of Bengal</td>
                    </tr>
                    <tr className="hover:bg-slate-50">
                      <td className="p-2.5 text-[#2563EB] font-bold">+48 HOURS</td>
                      <td className="p-2.5">21.80°N, 88.30°E</td>
                      <td className="p-2.5 text-[#DC2626] font-semibold">157 km/h</td>
                      <td className="p-2.5">965 hPa</td>
                      <td className="p-2.5 text-[#2563EB] font-semibold">HISTORICAL DEMO</td>
                      <td className="p-2.5 text-[#64748B]">Sundarbans / West Bengal Landfall</td>
                    </tr>
                    <tr className="hover:bg-slate-50">
                      <td className="p-2.5 text-[#2563EB] font-bold">+72 HOURS</td>
                      <td className="p-2.5">25.10°N, 89.60°E</td>
                      <td className="p-2.5 text-[#2563EB] font-semibold">83 km/h</td>
                      <td className="p-2.5">988 hPa</td>
                      <td className="p-2.5 text-[#2563EB] font-semibold">HISTORICAL DEMO</td>
                      <td className="p-2.5 text-[#64748B]">Inland Dissipation (Bangladesh)</td>
                    </tr>
                  </tbody>
                </table>
              </div>
              <div className="mt-2 text-[10px] text-[#64748B]">
                <span className="text-amber-800 font-bold">SCIENTIFIC NOTE: </span>
                Current baseline predicts intensity from storm position; future track forecasting is not yet enabled.
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
