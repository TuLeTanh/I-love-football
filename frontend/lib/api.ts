import type {
  KnockoutBracket,
  Match,
  MatchEvent,
  MatchLineups,
  MatchStats,
  NewsItem,
  SearchResults,
  StandingGroup,
  Tournament,
  TournamentDetail,
  TournamentStats,
} from "@/types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
    cache: "no-store",
  });

  if (!res.ok) {
    throw new ApiError(`API ${path} failed with ${res.status}`, res.status);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listTournaments: () => request<Tournament[]>("/tournaments"),
  getTournament: (id: number) => request<TournamentDetail>(`/tournament/${id}`),

  listLiveMatches: (tournamentId?: number) =>
    request<Match[]>(`/matches/live${tournamentId ? `?tournament_id=${tournamentId}` : ""}`),
  listUpcomingMatches: (tournamentId?: number) =>
    request<Match[]>(`/matches/upcoming${tournamentId ? `?tournament_id=${tournamentId}` : ""}`),
  listFinishedMatches: (tournamentId?: number) =>
    request<Match[]>(`/matches/finished${tournamentId ? `?tournament_id=${tournamentId}` : ""}`),
  getMatch: (id: number) => request<Match>(`/match/${id}`),

  getStandings: (tournamentId: number) =>
    request<StandingGroup[]>(`/standing/${tournamentId}`),

  // Milestone 3 - Match Detail sub-resources
  getMatchEvents: (id: number) => request<MatchEvent[]>(`/match/${id}/events`),
  getMatchStats: (id: number) => request<MatchStats | null>(`/match/${id}/stats`),
  getMatchLineups: (id: number) => request<MatchLineups>(`/match/${id}/lineups`),

  // Milestone 4 - Knockout bracket
  getKnockout: (tournamentId: number) => request<KnockoutBracket>(`/knockout/${tournamentId}`),

  // Milestone 5 - News, Stats, Search
  getNews: (tournamentId: number) => request<NewsItem[]>(`/news/${tournamentId}`),
  getStats: (tournamentId: number) => request<TournamentStats>(`/stats/${tournamentId}`),
  search: (q: string) => request<SearchResults>(`/search?q=${encodeURIComponent(q)}`),
};

export { ApiError };
