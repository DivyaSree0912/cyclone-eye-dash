import { useEffect } from "react";
import L from "leaflet";
import {
  Circle,
  CircleMarker,
  MapContainer,
  Marker,
  Polyline,
  TileLayer,
  Tooltip,
  useMap,
} from "react-leaflet";

type ForecastPoint = {
  lat: number;
  lon: number;
  wind: number;
  time: string;
};

type CycloneMapProps = {
  center: [number, number];
  showSst: boolean;
  showPredictedTrack: boolean;
  historicalTrack: [number, number][];
  forecastTrack: ForecastPoint[];
  systemName: string;
  windKnots: number;
};

const cycloneIcon = L.divIcon({
  className: "cyclone-marker-shell",
  html: '<div class="cyclone-marker"><span></span><i></i></div>',
  iconSize: [44, 44],
  iconAnchor: [22, 22],
});

function MapReady() {
  const map = useMap();
  useEffect(() => {
    window.setTimeout(() => map.invalidateSize(), 0);
  }, [map]);
  return null;
}

export default function CycloneMap({
  center,
  showSst,
  showPredictedTrack,
  historicalTrack,
  forecastTrack,
  systemName,
  windKnots,
}: CycloneMapProps) {
  const forecastPath: [number, number][] = [center, ...forecastTrack.map((p) => [p.lat, p.lon] as [number, number])];

  return (
    <div className="relative h-full w-full overflow-hidden bg-[#F1F5F9]">
      <MapContainer
        center={center}
        zoom={5}
        minZoom={4}
        maxZoom={9}
        zoomControl={false}
        attributionControl={false}
        className="h-full w-full"
      >
        <MapReady />
        <TileLayer
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
          maxZoom={19}
        />
        <Circle
          center={center}
          radius={255000}
          pathOptions={{ color: "#DC2626", weight: 1.5, fillColor: "#DC2626", fillOpacity: 0.04 }}
          interactive={false}
        />
        <Circle
          center={center}
          radius={125000}
          pathOptions={{ color: "#DC2626", weight: 1, dashArray: "4 5", fillOpacity: 0 }}
          interactive={false}
        />
        <Polyline
          positions={historicalTrack}
          pathOptions={{ color: "#DC2626", weight: 2.5, opacity: 0.95 }}
        />
        {historicalTrack.map((position, index) => (
          <CircleMarker
            key={`hist-${position[0]}-${position[1]}`}
            center={position}
            radius={index + 3}
            pathOptions={{ color: "#DC2626", fillColor: "#DC2626", fillOpacity: 1, weight: 1 }}
          />
        ))}
        <Marker position={center} icon={cycloneIcon}>
          <Tooltip permanent direction="right" offset={[20, 0]} className="cyclone-tooltip">
            <strong>{systemName.toUpperCase()}</strong>
            <span>{windKnots} KT (OBSERVED)</span>
          </Tooltip>
        </Marker>
        {showPredictedTrack && (
          <>
            <Polyline
              positions={forecastPath}
              pathOptions={{ color: "#2563EB", weight: 2.5, dashArray: "6 6", opacity: 0.95 }}
            />
            {forecastTrack.map((point) => (
              <CircleMarker
                key={`fcst-${point.lat}-${point.lon}`}
                center={[point.lat, point.lon]}
                radius={5}
                pathOptions={{ color: "#2563EB", fillColor: "#FFFFFF", fillOpacity: 1, weight: 2 }}
              >
                <Tooltip permanent direction="right" offset={[8, 0]} className="forecast-tooltip">
                  {point.time.toUpperCase()} (DEMO)
                </Tooltip>
              </CircleMarker>
            ))}
          </>
        )}
      </MapContainer>

      {/* SST Thermal Overlay */}
      <div className={`sst-overlay ${showSst ? "sst-overlay-visible" : ""}`} aria-hidden />

      {/* Top Left Status Badge */}
      <div className="pointer-events-none absolute left-4 top-4 z-[500] rounded-lg border border-[#E2E8F0] bg-white/95 px-3 py-2 font-mono text-[11px] text-[#172033] shadow-sm backdrop-blur-xs">
        <span className="mr-2 inline-block h-2 w-2 rounded-full bg-[#16A34A]" />
        GEOSPATIAL TELEMETRY FEED · ACTIVE
      </div>

      {/* Bottom Left Legend */}
      <div className="pointer-events-none absolute bottom-4 left-4 z-[500] rounded-lg border border-[#E2E8F0] bg-white/95 p-2.5 font-mono text-[10px] text-[#172033] shadow-sm backdrop-blur-xs">
        <div className="mb-1.5 flex items-center gap-2">
          <span className="h-0.5 w-6 bg-[#DC2626]" />
          <span className="font-semibold text-[#DC2626]">OBSERVED TRACK</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="w-6 border-t-2 border-dashed border-[#2563EB]" />
          <span className="font-semibold text-[#2563EB]">DEMO / HISTORICAL TRACK</span>
        </div>
      </div>

      {/* Bottom Right Scale */}
      <div className="pointer-events-none absolute bottom-4 right-4 z-[500] rounded-md border border-[#E2E8F0] bg-white/95 px-2.5 py-1 font-mono text-[10px] text-[#64748B] shadow-xs">
        SCALE: 1000 KM
      </div>
    </div>
  );
}
