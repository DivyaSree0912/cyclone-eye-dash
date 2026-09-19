# MoES Cyclone AI Predictor dashboard

## Build
- Replace the blank home page with a dark, operational meteorological dashboard.
- Add an interactive Leaflet map centered on the Bay of Bengal and North Indian Ocean, with an Amphan marker, observed track, forecast track, and storm-radius visualization.
- Add a right-side “Live AI Telemetry” panel containing the requested cyclone, coordinate, wind, and IMD classification data.
- Add working sea-surface-temperature and 72-hour predicted-track toggles below the map.
- Make the layout responsive while preserving a dense government control-room feel.

## Visual direction
- Near-black navy surfaces with cool cyan data accents and red warning states.
- Compact technical typography, thin grid lines, restrained glow, and status indicators.
- Use semantic design tokens for every color and surface.

## Technical details
- Keep the page at `/` and use a client-safe, dynamically loaded Leaflet map for server rendering compatibility.
- Add page-specific metadata and load the selected fonts from the document head.
- Verify compilation, map rendering, toggle behavior, and desktop/mobile layout.
