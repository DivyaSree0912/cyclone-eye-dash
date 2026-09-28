/**
 * React hook for requesting real-time model inference from the FastAPI backend.
 * Calls POST /api/predict via requestCyclonePrediction() in the existing API client.
 */

import { useQuery } from "@tanstack/react-query";
import { requestCyclonePrediction } from "@/lib/api-client";
import type { ApiResult, PredictionRequest, PredictionResponse } from "@/lib/api-types";

export function useCyclonePrediction(customRequest?: PredictionRequest) {
  const requestPayload: PredictionRequest = customRequest ?? {
    storm_id: "AMPHAN_2020",
    current_observation: {
      latitude: 15.0,
      longitude: 86.6,
      wind_knots: 115.0,
      timestamp: "2020-05-18T00:00:00Z",
    },
    forecast_lead_hours: [12, 24, 36],
  };

  return useQuery<ApiResult<PredictionResponse>>({
    queryKey: [
      "cyclone-prediction",
      requestPayload.storm_id,
      requestPayload.current_observation.latitude,
      requestPayload.current_observation.longitude,
    ],
    queryFn: () => requestCyclonePrediction(requestPayload),
    refetchInterval: 60000,
    staleTime: 30000,
    retry: false,
  });
}
