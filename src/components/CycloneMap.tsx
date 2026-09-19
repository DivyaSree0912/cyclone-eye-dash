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

type CycloneMapProps = {
  showSst: boolean;
  showPredictedTrack: boolean;
};

const observedTrack: [number, number][] = [
  [10.2, 86.3],
  [12.1, 86.2],
  [14.0, 86.3],
  [15.8, 86.6],
  [17.4, 86.9],
  [19.1, 87.1],
];

const predictedTrack: [number, number][] = [
  [19.1, 87.1],
  [20.5, 87.5],
  [21.8, 88.0],
  [22.8, 88.4],
  [23.7, 88.7],
];

const forecastLabels = ["+12 HR", "+24 HR", "+48 HR", "+72 HR"];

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

export default function CycloneMap({ showSst, showPredictedTrack }: CycloneMapProps) {
  return (
    <div className="relative h-full w-full overflow-hidden bg-map">
      <MapContainer
        center={[15.5, 85.2]}
        zoom={5}
        minZoom={4}
        maxZoom={9}
        zoomControl={false}
        attributionControl={false}
        className="h-full w-full"
      >
        <MapReady />
        <TileLayer
          url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
          subdomains="abcd"
          maxZoom={20}
        />
        <Circle
          center={[19.1, 87.1]}
          radius={255000}
          pathOptions={{ color: "var(--alert)", weight: 1, fillColor: "var(--alert)", fillOpacity: 0.07 }}
          interactive={false}
        />
        <Circle
          center={[19.1, 87.1]}
          radius={125000}
          pathOptions={{ color: "var(--alert)", weight: 1, dashArray: "4 5", fillOpacity: 0 }}
          interactive={false}
        />
        <Polyline
          positions={observedTrack}
          pathOptions={{ color: "var(--cyan)", weight: 2, opacity: 0.9 }}
        />
        {observedTrack.slice(0, -1).map((position, index) => (
          <CircleMarker
            key={`${position[0]}-${position[1]}`}
            center={position}
            radius={index + 2}
            pathOptions={{ color: "var(--cyan)", fillColor: "var(--cyan)", fillOpacity: 1, weight: 1 }}
          />
        ))}
        <Marker position={[19.1, 87.1]} icon={cycloneIcon}>
          <Tooltip permanent direction="right" offset={[24, 0]} className="cyclone-tooltip">
            <strong>AMPHAN</strong>
            <span>VSCS · 115 KT</span>
          </Tooltip>
        </Marker>
        {showPredictedTrack && (
          <>
            <Polyline
              positions={predictedTrack}
              pathOptions={{ color: "var(--alert)", weight: 2.5, dashArray: "8 8", opacity: 0.95 }}
            />
            {predictedTrack.slice(1).map((position, index) => (
              <CircleMarker
                key={`${position[0]}-${position[1]}`}
                center={position}
                radius={5}
                pathOptions={{ color: "var(--alert)", fillColor: "var(--map)", fillOpacity: 1, weight: 2 }}
              >
                <Tooltip permanent direction="right" offset={[7, 0]} className="forecast-tooltip">
                  {forecastLabels[index]}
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
        IMD DOPPLER COMPOSITE · 02:30 UTC
      </div>
      <div className="pointer-events-none absolute bottom-4 left-4 z-[500] font-mono text-[9px] text-muted-foreground">
        <div className="mb-1 flex items-center gap-2"><span className="h-px w-8 bg-cyan" /> OBSERVED TRACK</div>
        <div className="flex items-center gap-2"><span className="w-8 border-t border-dashed border-alert" /> AI FORECAST</div>
      </div>
      <div className="pointer-events-none absolute bottom-4 right-4 z-[500] border border-map-line bg-map-panel/90 px-2 py-1 font-mono text-[9px] text-muted-foreground">
        1000 KM
      </div>
    </div>
  );
}