"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

/**
 * Live match poll mỗi 15s để mô phỏng cảm giác realtime (đúng interval đã chốt trong
 * Backend PRD / Roadmap Milestone 4: polling 15-30s). Upcoming/Finished không cần poll nhanh.
 */
export function useLiveMatches(tournamentId: number) {
  return useQuery({
    queryKey: ["matches", "live", tournamentId],
    queryFn: () => api.listLiveMatches(tournamentId),
    refetchInterval: 15_000,
  });
}

export function useUpcomingMatches(tournamentId: number) {
  return useQuery({
    queryKey: ["matches", "upcoming", tournamentId],
    queryFn: () => api.listUpcomingMatches(tournamentId),
    refetchInterval: 60_000,
  });
}

export function useFinishedMatches(tournamentId: number) {
  return useQuery({
    queryKey: ["matches", "finished", tournamentId],
    queryFn: () => api.listFinishedMatches(tournamentId),
    refetchInterval: 120_000,
  });
}

export function useMatchDetail(matchId: number) {
  return useQuery({
    queryKey: ["match", matchId],
    queryFn: () => api.getMatch(matchId),
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "LIVE" || status === "HALFTIME" ? 15_000 : false;
    },
  });
}

// ─── Milestone 3: Match Detail sub-resources ──────────────────────────────────

export function useMatchEvents(matchId: number, status: string) {
  return useQuery({
    queryKey: ["match-events", matchId],
    queryFn: () => api.getMatchEvents(matchId),
    // Poll live matches
    refetchInterval: status === "LIVE" || status === "HALFTIME" ? 15_000 : false,
  });
}

export function useMatchStats(matchId: number) {
  return useQuery({
    queryKey: ["match-stats", matchId],
    queryFn: () => api.getMatchStats(matchId),
    staleTime: 60_000,
  });
}

export function useMatchLineups(matchId: number) {
  return useQuery({
    queryKey: ["match-lineups", matchId],
    queryFn: () => api.getMatchLineups(matchId),
    staleTime: 5 * 60_000, // lineups thay đổi rất ít
  });
}

// ─── Milestone 4: Knockout bracket ────────────────────────────────────────────

export function useKnockout(tournamentId: number) {
  return useQuery({
    queryKey: ["knockout", tournamentId],
    queryFn: () => api.getKnockout(tournamentId),
    // Bracket thật hiếm khi đổi ngay lập tức (mỗi vòng cách nhau nhiều ngày), 5 phút là đủ mượt
    // mà không tốn request - khớp Redis TTL standings trong Backend PRD.
    refetchInterval: 5 * 60_000,
  });
}
