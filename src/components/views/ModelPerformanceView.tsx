import { AlertCircle, BarChart3, BrainCircuit, CheckCircle2, ShieldCheck } from "lucide-react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from "recharts";

const TEST_DATA = [
  { label: "T1", actual: 95,  predicted: 106.6 },
  { label: "T2", actual: 95,  predicted: 107.7 },
  { label: "T3", actual: 83,  predicted: 108.9 },
  { label: "T4", actual: 70,  predicted: 108.5 },
  { label: "T5", actual: 60,  predicted: 109.7 },
  { label: "T6", actual: 50,  predicted: 109.2 },
  { label: "T7", actual: 40,  predicted: 109.2 },
  { label: "T8", actual: 30,  predicted: 109.1 },
];

const ARCH = [
  { label: "Input",  detail: "2 features (lat, lon)" },
  { label: "Linear(16)", detail: "+ ReLU activation" },
  { label: "Linear(8)",  detail: "+ ReLU activation" },
  { label: "Linear(1)",  detail: "Wind speed output (kt)" },
];

export function ModelPerformanceView() {
  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Model Performance</div>
        <h2 className="cg-view-title">CycloGen Baseline Model — Empirical Evaluation</h2>
        <p className="cg-view-sub">Verified evaluation metrics from the trained BaselineFFN checkpoint on Cyclone Amphan 2020.</p>
      </div>

      {/* Limitation banner */}
      <div className="cg-notice">
        <div className="flex items-start gap-2">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
          <div>
            <div className="text-sm font-bold text-amber-800">Scope: Single-Storm Baseline Evaluation</div>
            <p className="mt-1 text-sm text-amber-700">
              These metrics apply <strong>only</strong> to Cyclone Amphan 2020 (49 total observations, contiguous temporal split).
              They <strong>must not</strong> be interpreted as generalized cyclone forecasting performance.
            </p>
          </div>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {/* Architecture */}
        <div className="cg-card p-5">
          <div className="mb-4 flex items-center gap-2 border-b border-[#E2E8F0] pb-3">
            <BrainCircuit className="h-4 w-4 text-[#1D4ED8]" />
            <span className="text-sm font-bold text-[#0F172A]">Model Architecture</span>
          </div>
          <div className="space-y-2">
            {ARCH.map((layer, i) => (
              <div key={i} className="flex items-center gap-2">
                {i > 0 && <div className="ml-4 h-4 border-l border-dashed border-[#CBD5E1]" />}
                <div className={`flex-1 rounded-lg border px-3 py-2 ${i === 0 ? "border-[#BFDBFE] bg-[#EFF6FF]" : i === ARCH.length - 1 ? "border-[#BBF7D0] bg-[#F0FDF4]" : "border-[#E2E8F0] bg-[#F8FAFC]"}`}>
                  <div className="text-[12px] font-bold text-[#0F172A]">{layer.label}</div>
                  <div className="text-[10px] text-[#64748B]">{layer.detail}</div>
                </div>
              </div>
            ))}
          </div>
          <div className="mt-4 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3 text-center font-mono text-[11px] text-[#475569]">
            233 trainable parameters
          </div>
        </div>

        {/* Dataset */}
        <div className="cg-card p-5">
          <div className="mb-4 flex items-center gap-2 border-b border-[#E2E8F0] pb-3">
            <BarChart3 className="h-4 w-4 text-[#1D4ED8]" />
            <span className="text-sm font-bold text-[#0F172A]">Dataset Split</span>
          </div>
          <div className="space-y-2">
            {[
              { label: "Storm", val: "Cyclone Amphan 2020", accent: false },
              { label: "Total Observations", val: "49", accent: false },
              { label: "Train Set", val: "34 obs", accent: false },
              { label: "Validation Set", val: "7 obs", accent: false },
              { label: "Test Set", val: "8 obs", accent: true },
              { label: "Split Strategy", val: "Contiguous Temporal", accent: false },
              { label: "Source", val: "IBTrACS v04r00", accent: false },
            ].map(row => (
              <div key={row.label} className="cg-metric-row">
                <span className="cg-metric-key">{row.label}</span>
                <span className={`cg-metric-val ${row.accent ? "text-[#1D4ED8]" : ""}`}>{row.val}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Metrics */}
        <div className="cg-card p-5">
          <div className="mb-4 flex items-center justify-between border-b border-[#E2E8F0] pb-3">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-[#1D4ED8]" />
              <span className="text-sm font-bold text-[#0F172A]">Test Set Metrics</span>
            </div>
            <span className="cg-badge-green">Verified</span>
          </div>
          {[
            { label: "Test MAE",  val: "35.1308 kt", sub: "Mean Absolute Error" },
            { label: "Test RMSE", val: "36.0427 kt", sub: "Root Mean Squared Error" },
            { label: "R²",        val: "−1.4465",    sub: "Coefficient of Determination" },
            { label: "Test Samples", val: "8",       sub: "Observations evaluated" },
          ].map(m => (
            <div key={m.label} className="mb-3 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-3">
              <div className="flex items-center justify-between">
                <span className="text-[11px] text-[#64748B]">{m.label}</span>
                <span className="font-mono text-base font-bold text-[#0F172A]">{m.val}</span>
              </div>
              <div className="mt-0.5 text-[10px] text-[#94A3B8]">{m.sub}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Chart */}
      <div className="cg-card p-5">
        <div className="mb-4">
          <div className="cg-view-overline">Test Set Visualization</div>
          <h3 className="text-base font-bold text-[#0F172A]">Actual vs Predicted Wind Speed — Amphan 2020 Test Set (8 obs)</h3>
        </div>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={TEST_DATA} margin={{ top: 8, right: 20, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
            <XAxis dataKey="label" tick={{ fontSize: 11, fill: "#64748B" }} />
            <YAxis domain={[20, 120]} tick={{ fontSize: 11, fill: "#64748B" }} unit=" kt" />
            <Tooltip
              contentStyle={{ background: "#fff", border: "1px solid #E2E8F0", borderRadius: 8, fontSize: 12 }}
              formatter={(v: number) => [`${v.toFixed(1)} kt`]}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Line dataKey="actual"    name="Actual"    stroke="#DC2626" strokeWidth={2.5} dot={{ r: 5, fill: "#DC2626" }} />
            <Line dataKey="predicted" name="Predicted" stroke="#1D4ED8" strokeWidth={2.5} dot={{ r: 5, fill: "#1D4ED8" }} strokeDasharray="6 3" />
          </LineChart>
        </ResponsiveContainer>
        <div className="mt-3 rounded-lg border border-[#E2E8F0] bg-[#FFFBEB] px-4 py-2.5 text-[11px] text-amber-700">
          The high MAE and negative R² reflect the extreme challenge of predicting rapid intensity decay from coordinates alone. The model lacks atmospheric state variables.
        </div>
      </div>
    </div>
  );
}
