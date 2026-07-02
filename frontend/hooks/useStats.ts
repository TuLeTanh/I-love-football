"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

// Milestone 5: leaderboard tổng hợp từ mock events, chỉ đổi khi có trận FINISHED mới
// -> không cần poll nhanh, khớp STATS_CACHE_TTL_MINUTES (15p) ở backend.
export function useTournamentStats(tournamentId: number) {
  return useQuery({
    queryKey: ["tournament-stats", tournamentId],
    queryFn: () => api.getStats(tournamentId),
    staleTime: 5 * 60_000,
  });
}
