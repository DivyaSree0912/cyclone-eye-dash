/**
 * React hook for inspecting backend health and model readiness status.
 * Safe for SSR and resilient to backend offline states.
 */

import { useQuery } from "@tanstack/react-query";
import { checkBackendHealth } from "@/lib/api-client";
import type { ApiResult, HealthResponse } from "@/lib/api-types";

export function useBackendHealth() {
  return useQuery<ApiResult<HealthResponse>>({
    queryKey: ["backend-health"],
    queryFn: () => checkBackendHealth(),
    refetchInterval: 30000, // 30s poll
    staleTime: 10000,
    retry: false,
  });
}
