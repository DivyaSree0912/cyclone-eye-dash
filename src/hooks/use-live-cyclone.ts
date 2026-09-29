/**
 * React hook for fetching latest live IMD/RSMC and NWP environment data.
 * Safe for SSR and handles all response states: live, no_active_cyclone, degraded, stale, disabled.
 */

import { useQuery } from "@tanstack/react-query";
import { fetchLiveLatest } from "@/lib/api-client";
import type { ApiResult, LiveDataResponse } from "@/lib/api-types";

export function useLiveCycloneData() {
  return useQuery<ApiResult<LiveDataResponse>>({
    queryKey: ["live-cyclone-latest"],
    queryFn: () => fetchLiveLatest(),
    refetchInterval: 60000, // 60s poll
    staleTime: 30000,
    retry: 1,
  });
}
