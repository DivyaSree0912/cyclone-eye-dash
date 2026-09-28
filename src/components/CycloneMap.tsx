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
  iconSize: [52, 52],
  iconAnchor: [26, 26],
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
    <div className="relative h-full w-full overflow-hidden bg-map">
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
          pathOptions={{ color: "var(--alert)", weight: 1, fillColor: "var(--alert)", fillOpacity: 0.07 }}
          interactive={false}
        />
        <Circle
          center={center}
          radius={125000}
          pathOptions={{ color: "var(--alert)", weight: 1, dashArray: "4 5", fillOpacity: 0 }}
          interactive={false}
        />
        <Polyline
          positions={historicalTrack}
          pathOptions={{ color: "var(--alert)", weight: 2.5, opacity: 0.95 }}
        />
        {historicalTrack.map((position, index) => (
          <CircleMarker
            key={`hist-${position[0]}-${position[1]}`}
            center={position}
            radius={index + 3}
            pathOptions={{ color: "var(--alert)", fillColor: "var(--alert)", fillOpacity: 1, weight: 1 }}
          />
        ))}
        <Marker position={center} icon={cycloneIcon}>
          <Tooltip permanent direction="right" offset={[24, 0]} className="cyclone-tooltip">
            <strong>{systemName.toUpperCase()}</strong>
            <span>{windKnots} KT</span>
          </Tooltip>
        </Marker>
        {showPredictedTrack && (
          <>
            <Polyline
              positions={forecastPath}
              pathOptions={{ color: "var(--forecast)", weight: 2.5, dashArray: "8 8", opacity: 0.95 }}
            />
            {forecastTrack.map((point, index) => (
              <CircleMarker
                key={`fcst-${point.lat}-${point.lon}`}
                center={[point.lat, point.lon]}
                radius={5}
                pathOptions={{ color: "var(--forecast)", fillColor: "var(--map)", fillOpacity: 1, weight: 2 }}
              >
                <Tooltip permanent direction="right" offset={[7, 0]} className="forecast-tooltip">
                  {point.time.toUpperCase()} (DEMO)
                </Tooltip>
              </CircleMarker>
            ))}
          </>
        )}
      </MapContainer>

      <div className={`sst-overlay ${showSst ? "sst-overlay-visible" : ""}`} aria-hidden />
      <div className="map-grid" aria-hidden />
      <div className="pointer-events-none absolute left-4 top-4 z-[500] border border-map-line bg-map-panel/90 px-3 py-2 font-mono text-[10px] text-muted-foreground backdrop-blur-sm">
        <span className="mr-2 inline-block h-1.5 w-1.5 bg-status animate-pulse" />
        SATELLITE COMPOSITE · ANALYSIS OVERLAY
      </div>
      <div className="pointer-events-none absolute bottom-4 left-4 z-[500] font-mono text-[9px] text-muted-foreground">
        <div className="mb-1 flex items-center gap-2"><span className="h-px w-8 bg-alert" /> OBSERVED TRACK</div>
        <div className="flex items-center gap-2"><span className="w-8 border-t border-dashed border-forecast" /> DEMO / HISTORICAL VISUALIZATION</div>
      </div>
      <div className="pointer-events-none absolute bottom-4 right-4 z-[500] border border-map-line bg-map-panel/90 px-2 py-1 font-mono text-[9px] text-muted-foreground">
        1000 KM
      </div>
    </div>
  );
}
