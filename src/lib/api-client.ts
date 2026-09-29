/**
 * Client service for communicating with the FastAPI backend.
 * Handles network errors, model readiness (HTTP 503), and response normalization.
 */

import type {
  ApiResult,
  HealthResponse,
  LiveDataResponse,
  ModelNotReadyErrorDetail,
  PredictionRequest,
  PredictionResponse,
} from "./api-types";

/**
 * Resolves the backend base URL.
 * Defaults to http://localhost:8000 unless overridden via VITE_API_BASE_URL.
 */
export function getApiBaseUrl(): string {
  if (typeof import.meta !== "undefined" && import.meta.env) {
    const envUrl = import.meta.env["VITE_API_BASE_URL"];
    if (typeof envUrl === "string" && envUrl.trim() !== "") {
      return envUrl.trim().replace(/\/+$/, "");
    }
  }
  return "http://localhost:8000";
}

/**
 * Generic fetch wrapper returning a normalized ApiResult discriminated union.
 * Never throws exceptions, preventing UI crashes on backend outages.
 */
async function fetchApi<T>(
  endpoint: string,
  options?: RequestInit
): Promise<ApiResult<T>> {
  const baseUrl = getApiBaseUrl();
  const url = `${baseUrl}${endpoint.startsWith("/") ? "" : "/"}${endpoint}`;

  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...options?.headers,
      },
    });

    // Handle 503 Model Not Ready error specifically
    if (response.status === 503) {
      try {
        const errorData = (await response.json()) as { detail?: ModelNotReadyErrorDetail | string };
        const detail: ModelNotReadyErrorDetail =
          typeof errorData?.detail === "object" && errorData.detail !== null
            ? (errorData.detail as ModelNotReadyErrorDetail)
            : {
                detail: String(errorData?.detail || "Model checkpoint is not loaded."),
                model_loaded: false,
                expected_checkpoint_path: "./checkpoints/best/model.pt",
              };

        return {
          status: "model_not_loaded",
          error: detail,
        };
      } catch {
        return {
          status: "model_not_loaded",
          error: {
            detail: "Model weights not loaded on backend (HTTP 503).",
            model_loaded: false,
            expected_checkpoint_path: "./checkpoints/best/model.pt",
          },
        };
      }
    }

    // Handle other non-2xx HTTP responses
    if (!response.ok) {
      let data: unknown;
      try {
        data = await response.json();
      } catch {
        data = await response.text();
      }
      return {
        status: "error",
        error: {
          status: response.status,
          message: `HTTP ${response.status}: ${response.statusText}`,
          data,
        },
      };
    }

    // Parse valid JSON response
    const data = (await response.json()) as T;
    return {
      status: "success",
      data,
    };
  } catch (err: unknown) {
    // Catch network / CORS / connection refused errors cleanly
    const message =
      err instanceof Error ? err.message : "Failed to connect to backend service.";
    return {
      status: "unavailable",
      error: { message },
    };
  }
}

/**
 * Check backend service operational status and model readiness.
 */
export async function checkBackendHealth(): Promise<ApiResult<HealthResponse>> {
  return fetchApi<HealthResponse>("/health", { method: "GET" });
}

/**
 * Request cyclone prediction from the backend PyTorch inference service.
 * Will return { status: 'model_not_loaded' } when no weights are available on backend.
 */
export async function requestCyclonePrediction(
  request: PredictionRequest
): Promise<ApiResult<PredictionResponse>> {
  return fetchApi<PredictionResponse>("/api/predict", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

/**
 * Fetch latest live cyclone bulletin and NRT environmental NWP data.
 * Endpoint: GET /api/live/latest
 */
export async function fetchLiveLatest(): Promise<ApiResult<LiveDataResponse>> {
  return fetchApi<LiveDataResponse>("/api/live/latest", { method: "GET" });
}
