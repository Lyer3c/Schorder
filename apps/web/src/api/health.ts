import { queryOptions } from "@tanstack/react-query";

import { apiClient } from "./client";
import type { components } from "./schema";

export type ReadyResponse = components["schemas"]["ReadyResponse"];

export async function fetchReadiness(): Promise<ReadyResponse> {
  const { data, response } = await apiClient.GET("/health/ready");

  if (!response.ok || data === undefined) {
    throw new Error(`Readiness check failed with HTTP ${response.status}`);
  }

  return data;
}

export const readinessQueryOptions = queryOptions({
  queryKey: ["platform", "health", "ready"],
  queryFn: fetchReadiness,
  retry: 1,
  staleTime: 5_000,
  refetchInterval: 15_000,
});
