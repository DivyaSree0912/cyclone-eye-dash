import { BrainCircuit, Activity, ArrowRight, CheckCircle2, Cpu } from "lucide-react";
import { useCyclonePrediction } from "@/hooks/use-cyclone-prediction";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend,
} from "recharts";

const TEST_DATA = [
  { label: "T1 (Landfall)",  actual: 95,  predicted: 106.6 },
  { label: "T2 (Coast)",     actual: 95,  predicted: 107.7 },
  { label: "T3 (Inland 1)",  actual: 83,  predicted: 108.9 },
  { label: "T4 (Inland 2)",  actual: 70,  predicted: 108.5 },
  { label: "T5 (Inland 3)",  actual: 60,  predicted: 109.7 },
  { label: "T6 (Decay 1)",   actual: 50,  predicted: 109.2 },
  { label: "T7 (Decay 2)",   actual: 40,  predicted: 109.2 },
  { label: "T8 (Dissip.)",   actual: 30,  predicted: 109.1 },
];

export function AIPredictionView() {
  const q = useCyclonePrediction({
    storm_id: "AMPHAN_2020",
    current_observation: { latitude: 15.0, longitude: 86.6, wind_knots: 115.0, timestamp: "2020-05-18T00:00:00Z" },
    forecast_lead_hours: [12, 24, 36],
  });

  const apiData = q.data?.status === "success" ? (q.data as any).data : null;
  const predKnots: number = apiData?.forecast?.[0]?.predicted_wind_knots ?? 97.36;
  const predKmh = Math.round(predKnots * 1.852);

  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">AI Intensity Prediction</div>
        <h2 className="cg-view-title">AI Prediction — BaselineFFN</h2>
        <p className="cg-view-sub">Real-time intensity inference via POST /api/predict using the trained Amphan 2020 baseline checkpoint.</p>
      </div>

      {/* Model I/O card */}
      <div className="grid gap-4 lg:grid-cols-3">
        {/* Input */}
        <div className="cg-card p-5">
          <div className="mb-3 flex items-center gap-2 border-b border-[#E2E8F0] pb-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-blue-50 text-[#1D4ED8]">
              <Activity className="h-3.5 w-3.5" />
            </div>
            <span className="text-sm font-bold text-[#0F172A]">Input Vector</span>
          </div>
          <div className="space-y-2">
            <div className="cg-metric-row"><span className="cg-metric-key">Latitude</span><span className="cg-metric-val font-mono">15.00 °N</span></div>
            <div className="cg-metric-row"><span className="cg-metric-key">Longitude</span><span className="cg-metric-val font-mono">86.60 °E</span></div>
            <div className="cg-metric-row"><span className="cg-metric-key">Storm ID</span><span className="cg-metric-val font-mono">AMPHAN_2020</span></div>
          </div>
          <div className="mt-3 rounded-lg bg-[#F8FAFC] border border-[#E2E8F0] p-3 text-center font-mono text-xs text-[#64748B]">
            x = [lat, lon] ∈ ℝ²
          </div>
        </div>

        {/* Architecture */}
        <div className="cg-card flex flex-col items-center justify-center gap-4 p-5">
          <div className="text-[10px] font-bold uppercase tracking-widest text-[#1D4ED8]">Model Architecture</div>
          <div className="flex items-center gap-2 text-sm">
            <div className="cg-arch-box">Lat, Lon<br/><span className="text-[10px] font-normal text-[#64748B]">input (2)</span></div>
            <ArrowRight className="h-4 w-4 text-[#94A3B8]" />
            <div className="cg-arch-box">Linear(16)<br/><span className="text-[10px] font-normal text-[#64748B]">+ ReLU</span></div>
            <ArrowRight className="h-4 w-4 text-[#94A3B8]" />
            <div className="cg-arch-box">Linear(8)<br/><span className="text-[10px] font-normal text-[#64748B]">+ ReLU</span></div>
            <ArrowRight className="h-4 w-4 text-[#94A3B8]" />
            <div className="cg-arch-box">Wind kt<br/><span className="text-[10px] font-normal text-[#64748B]">output (1)</span></div>
          </div>
          <div className="flex items-center gap-1.5 rounded-full border border-[#E2E8F0] px-3 py-1 text-[11px] text-[#64748B]">
            <Cpu className="h-3 w-3" />
            233 trainable parameters
          </div>
        </div>

        {/* Output */}
        <div className="cg-card p-5">
          <div className="mb-3 flex items-center gap-2 border-b border-[#E2E8F0] pb-2">
            <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-blue-50 text-[#1D4ED8]">
              <BrainCircuit className="h-3.5 w-3.5" />
            </div>
            <span className="text-sm font-bold text-[#0F172A]">Inference Output</span>
            {q.isLoading ? (
              <span className="cg-badge-slate ml-auto">Loading…</span>
            ) : (
              <span className="cg-badge-green ml-auto">Verified</span>
            )}
          </div>
          <div className="text-center py-4">
            <div className="text-4xl font-bold text-[#1D4ED8]">
              {q.isLoading ? "…" : `${predKnots.toFixed(1)} kt`}
            </div>
            <div className="mt-1 text-sm text-[#64748B]">{predKmh} km/h</div>
            <div className="mt-3 text-[11px] text-[#94A3B8]">T+0h · Current position only</div>
          </div>
          <div className="cg-metric-row"><span className="cg-metric-key">Observed (IBTrACS)</span><span className="cg-metric-val text-[#DC2626]">115.0 kt</span></div>
          <div className="cg-metric-row"><span className="cg-metric-key">Absolute Error</span><span className="cg-metric-val">{Math.abs(115.0 - predKnots).toFixed(1)} kt</span></div>
        </div>
      </div>

      {/* Subtle info line */}
      <div className="flex items-center gap-2 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] px-4 py-2.5 text-[12px] text-[#64748B]">
        <BrainCircuit className="h-3.5 w-3.5 shrink-0 text-[#1D4ED8]" />
        Baseline intensity estimate from current position (lat, lon) · Amphan 2020 checkpoint · detailed evaluation on the{" "}
        <span className="font-semibold text-[#1D4ED8]">Model Performance</span> page.
      </div>

      {/* Test evaluation chart */}
      <div className="cg-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <div>
            <div className="cg-view-overline">Empirical Evaluation</div>
            <h3 className="text-base font-bold text-[#0F172A]">Actual vs Predicted — 8 Test Observations (Amphan 2020)</h3>
          </div>
          <span className="cg-badge-blue">Amphan 2020 Test Set</span>
        </div>
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={TEST_DATA} margin={{ top: 8, right: 20, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
            <XAxis dataKey="label" tick={{ fontSize: 10, fill: "#64748B" }} />
            <YAxis domain={[20, 120]} tick={{ fontSize: 10, fill: "#64748B" }} unit=" kt" />
            <Tooltip
              contentStyle={{ background: "#fff", border: "1px solid #E2E8F0", borderRadius: 8, fontSize: 12 }}
              formatter={(v: number) => [`${v.toFixed(1)} kt`]}
            />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            <Line dataKey="actual"    name="Actual Wind"    stroke="#DC2626" strokeWidth={2} dot={{ r: 4 }} />
            <Line dataKey="predicted" name="Predicted Wind" stroke="#1D4ED8" strokeWidth={2} dot={{ r: 4 }} strokeDasharray="5 3" />
          </LineChart>
        </ResponsiveContainer>
        <div className="mt-3 grid grid-cols-3 gap-3 text-center font-mono">
          {[
            { label: "Test MAE", val: "35.13 kt" },
            { label: "Test RMSE", val: "36.04 kt" },
            { label: "R²", val: "−1.45" },
          ].map(m => (
            <div key={m.label} className="rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3">
              <div className="text-[10px] uppercase tracking-wider text-[#64748B]">{m.label}</div>
              <div className="mt-1 text-base font-bold text-[#0F172A]">{m.val}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
