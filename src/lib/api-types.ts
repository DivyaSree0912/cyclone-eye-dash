/**
 * TypeScript API contracts matching backend/schemas/prediction.py
 * for Cyclone AI - AI-Powered Tropical Cyclone Intelligence.
 */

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

/**
 * Discriminated union capturing all operational states of the API client.
 */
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
