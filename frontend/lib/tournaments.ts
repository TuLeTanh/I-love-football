import { cache } from "react";
import { api } from "@/lib/api";
import type { Tournament } from "@/types";

// cache() dedupe trong cùng 1 request server, tránh gọi /tournaments nhiều lần
// (layout + page đều cần resolve slug -> id).
export const getAllTournaments = cache(async (): Promise<Tournament[]> => {
  try {
    return await api.listTournaments();
  } catch {
    return [];
  }
});

export const getTournamentBySlug = cache(async (slug: string): Promise<Tournament | null> => {
  const tournaments = await getAllTournaments();
  return tournaments.find((t) => t.slug === slug) ?? null;
});
