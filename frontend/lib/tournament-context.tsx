"use client";

import { createContext, useContext } from "react";
import type { Tournament } from "@/types";

const TournamentContext = createContext<Tournament | null>(null);

export function TournamentProvider({
  tournament,
  children,
}: {
  tournament: Tournament;
  children: React.ReactNode;
}) {
  return <TournamentContext.Provider value={tournament}>{children}</TournamentContext.Provider>;
}

export function useTournament(): Tournament {
  const ctx = useContext(TournamentContext);
  if (!ctx) {
    throw new Error("useTournament must be used within TournamentProvider");
  }
  return ctx;
}
