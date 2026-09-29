import { useState } from "react";
import { History, Info, MapPin, Wind } from "lucide-react";

const ANALOGS = [
  {
    id: "fani_2019",
    name: "Cyclone Fani",
    year: 2019,
    basin: "Bay of Bengal (NIO)",
    peakWind: 115,
    minPressure: 932,
    landfall: "Puri, Odisha, India",
    overview: "Formed in low latitudes, tracked NNE across central BoB with rapid intensification over warm SST pool.",
  },
  {
    id: "phailin_2013",
    name: "Cyclone Phailin",
    year: 2013,
    basin: "Bay of Bengal (NIO)",
    peakWind: 140,
    minPressure: 918,
    landfall: "Gopalpur, Odisha, India",
    overview: "Rapidly intensified in central BoB with expansive CDO cloud shield > 500 km and dual outflow channels.",
  },
  {
    id: "sidr_2007",
    name: "Cyclone Sidr",
    year: 2007,
    basin: "Bay of Bengal (NIO)",
    peakWind: 140,
    minPressure: 944,
    landfall: "Bagerhat, Bangladesh",
    overview: "Near-identical meridional track northward into Sundarbans with extreme catastrophic storm surge.",
  },
  {
    id: "hudhud_2014",
    name: "Cyclone Hudhud",
    year: 2014,
    basin: "Bay of Bengal (NIO)",
    peakWind: 115,
    minPressure: 950,
    landfall: "Visakhapatnam, India",
    overview: "Made landfall near Visakhapatnam at ESCS intensity, producing significant wind and storm surge damage.",
  },
];

export function HistoricalAnalogsView() {
  const [selected, setSelected] = useState<string | null>(null);

  return (
    <div className="flex-1 overflow-y-auto custom-scrollbar bg-[#F0F4F8] p-6 space-y-6">
      {/* Header */}
      <div className="border-b border-[#E2E8F0] bg-white -mx-6 -mt-6 px-6 py-5 mb-6">
        <div className="cg-view-overline">Historical Analogs</div>
        <h2 className="cg-view-title">North Indian Ocean Benchmark Cases</h2>
        <p className="cg-view-sub">NIO benchmark storms for analog matching via Evolution Fingerprint similarity.</p>
      </div>

      {/* Info */}
      <div className="cg-info-notice">
        <div className="flex items-start gap-2">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-[#1D4ED8]" />
          <div className="text-sm text-[#1E40AF]">
            Similarity percentages, DTW distances, and trajectory matches are <strong>not displayed</strong> because they require the trained Evolution Fingerprint engine. The storms listed below are verified benchmark cases from IBTrACS.
          </div>
        </div>
      </div>

      {/* Analog cards */}
      <div className="grid gap-4 sm:grid-cols-2">
        {ANALOGS.map(a => (
          <div
            key={a.id}
            className={`cg-card cursor-pointer p-5 transition-shadow hover:shadow-md ${selected === a.id ? "ring-2 ring-[#1D4ED8]" : ""}`}
            onClick={() => setSelected(s => s === a.id ? null : a.id)}
          >
            <div className="mb-3 flex items-start justify-between">
              <div>
                <div className="text-base font-bold text-[#0F172A]">{a.name}</div>
                <div className="text-[11px] font-semibold uppercase tracking-wider text-[#1D4ED8]">{a.year}</div>
              </div>
              <span className="cg-badge-amber text-[9px]">Awaiting Fingerprint</span>
            </div>

            <div className="space-y-1.5 text-[12px]">
              <div className="flex items-center gap-1.5 text-[#64748B]">
                <Wind className="h-3 w-3 text-[#1D4ED8]" />
                Peak: <strong className="text-[#0F172A] ml-1">{a.peakWind} kt</strong>
                <span className="ml-2">Min MSLP: <strong className="text-[#0F172A]">{a.minPressure} hPa</strong></span>
              </div>
              <div className="flex items-center gap-1.5 text-[#64748B]">
                <MapPin className="h-3 w-3 text-[#1D4ED8]" />
                {a.landfall}
              </div>
            </div>

            {selected === a.id && (
              <div className="mt-3 border-t border-[#E2E8F0] pt-3 text-[12px] text-[#64748B] leading-relaxed">
                {a.overview}
              </div>
            )}

            <div className="mt-3 rounded-lg border border-dashed border-[#CBD5E1] bg-[#F8FAFC] py-2 text-center text-[11px] text-[#94A3B8]">
              Awaiting Evolution Fingerprint matching
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
