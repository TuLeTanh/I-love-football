"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function useStandings(tournamentId: number) {
  return useQuery({
    queryKey: ["standings", tournamentId],
    queryFn: () => api.getStandings(tournamentId),
    refetchInterval: 5 * 60_000, // khớp Redis TTL standings 5 phút trong Backend PRD
  });
}
