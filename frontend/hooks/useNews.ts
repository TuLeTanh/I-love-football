"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

// Milestone 5: news không cần realtime, khớp cache RSS 30 phút ở backend (NewsService).
export function useNews(tournamentId: number) {
  return useQuery({
    queryKey: ["news", tournamentId],
    queryFn: () => api.getNews(tournamentId),
    staleTime: 5 * 60_000,
    refetchInterval: 10 * 60_000,
  });
}
