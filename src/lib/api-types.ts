/**
 * TypeScript API contracts matching backend schemas
 * for CycloGen — Intelligent Tropical Cyclone Analytics & Forecasting.
 */

// ============================================================================
// 1. Existing Health & Prediction Endpoint Types (backend/schemas/prediction.py)
// ============================================================================

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  timestamp_utc: string;
  model_loaded: boolean;
  environment: string;
}

export interface CycloneObservationInput {
  latitude: number;
  longitude: number;
  timestamp?: string;
  wind_knots?: number;
  environmental_features?: Record<string, number>;
  satellite_features?: Record<string, unknown>;
}

export interface PredictionRequest {
  storm_id?: string;
  current_observation: CycloneObservationInput;
  track_history?: CycloneObservationInput[];
  forecast_lead_hours?: number[];
}

export interface ForecastPoint {
  lead_time_hours: number;
  predicted_latitude?: number;
  predicted_longitude?: number;
  predicted_wind_knots: number;
  confidence_score?: number;
}

export interface PredictionResponse {
  storm_id?: string;
  model_version: string;
  prediction_timestamp_utc: string;
  forecast: ForecastPoint[];
  metadata?: Record<string, unknown>;
}

export interface ModelNotReadyErrorDetail {
  detail: string;
  model_loaded: false;
  expected_checkpoint_path: string;
}

// ============================================================================
// 2. Live Data Ingestion Types (backend/schemas/live.py: GET /api/live/latest)
// ============================================================================

export interface CycloneObservationLive {
  name: string | null;
  status: "live" | "degraded" | "error" | string;
  source_timestamp: string | null;
  latitude: number | null;
  longitude: number | null;
  wind_knots: number | null;
  pressure_hpa: number | null;
  bulletin_id: string | null;
  source: string;
  source_url: string | null;
  error_detail: string | null;
}

export interface EnvironmentDataLive {
  status: "live" | "degraded" | "unavailable" | "disabled" | string;
  gfs_run_utc: string | null;
  sample_lat: number | null;
  sample_lon: number | null;
  u10: number | null;
  v10: number | null;
  t2m: number | null;
  d2m: number | null;
  msl: number | null;
  sst: number | null;
  source: string;
  unavailable_fields: string[];
  error_detail: string | null;
}

export type LiveDataStatus =
  | "live"
  | "no_active_cyclone"
  | "degraded"
  | "stale"
  | "disabled"
  | "error";

export interface LiveDataResponse {
  status: LiveDataStatus;
  retrieved_at: string;
  cache_ttl_seconds: number;
  cyclone: CycloneObservationLive | null;
  environment: EnvironmentDataLive | null;
}

// ============================================================================
// 3. Unified Architecture for Future Multimodal Model (Part 17 Contract)
// ============================================================================

export interface FutureCurrentState {
  latitude: number;
  longitude: number;
  wind_knots: number;
  pressure: number | null;
  movement_speed: number | null;
  movement_direction: string | null;
}

export interface FutureForecastPoint {
  lead_hours: number;
  latitude: number;
  longitude: number;
  wind_knots: number;
  pressure: number | null;
  uncertainty?: {
    wind_p10?: number;
    wind_p90?: number;
    track_radius_km?: number;
  };
}

export interface FutureRapidIntensification {
  probability: number | null;
  confidence: number | null;
}

export interface EvolutionFingerprintData {
  motion: {
    latitude: number;
    longitude: number;
    translation_speed_kmh: number | null;
    direction_degrees: number | null;
    direction_compass: string | null;
    track_curvature_deg_per_100km: number | null;
    acceleration_kmh2: number | null;
  };
  intensity: {
    current_wind_knots: number;
    change_6h_knots: number | null;
    change_12h_knots: number | null;
    change_24h_knots: number | null;
    pressure_tendency_hpa_per_3h: number | null;
  };
  environment: {
    sst_celsius: number | null;
    vertical_wind_shear_mps: number | null;
    relative_humidity_500hpa_pct: number | null;
    vorticity_850hpa_1e5s: number | null;
    divergence_200hpa_1e5s: number | null;
    mslp_hpa: number | null;
  };
  satellite: {
    cloud_top_temperature_k: number | null;
    inner_core_organization_score: number | null;
    eye_signature_detected: boolean | null;
    symmetry_index: number | null;
    spiral_band_coherence: number | null;
    convective_organization: string | null;
  };
}

export interface ForecastDriverFactors {
  supporting_factors: Array<{
    feature: string;
    description: string;
    impact_weight: number | null;
    status: "active" | "awaiting_attribution";
  }>;
  opposing_factors: Array<{
    feature: string;
    description: string;
    impact_weight: number | null;
    status: "active" | "awaiting_attribution";
  }>;
}

export interface DataQualityReport {
  ibtracs: "AVAILABLE" | "PARTIAL" | "UNAVAILABLE" | "STALE";
  nwp: "AVAILABLE" | "PARTIAL" | "UNAVAILABLE" | "STALE";
  satellite: "AVAILABLE" | "PARTIAL" | "UNAVAILABLE" | "STALE";
  track_points_count: number;
  last_timestamp: string;
  missing_modalities: string[];
}

export interface FutureMultimodalModelResponse {
  storm_id: string;
  timestamp: string;
  current_state: FutureCurrentState;
  forecasts: FutureForecastPoint[];
  rapid_intensification: FutureRapidIntensification;
  evolution_fingerprint: EvolutionFingerprintData;
  explainability: ForecastDriverFactors;
  data_quality: DataQualityReport;
}

// ============================================================================
// 4. API Result Wrapper
// ============================================================================

export type ApiResult<T> =
  | {
      status: "success";
      data: T;
    }
  | {
      status: "model_not_loaded";
      error: ModelNotReadyErrorDetail;
    }
  | {
      status: "unavailable";
      error: { message: string };
    }
  | {
      status: "error";
      error: { status?: number; message: string; data?: unknown };
    };
