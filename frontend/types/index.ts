// Khớp 1-1 với app/schemas/common.py bên backend.

export interface Team {
  id: number;
  provider_team_id: number;
  name: string;
  short_name: string | null;
  tla: string | null;
  crest: string | null;
  country: string | null;
}

export interface Tournament {
  id: number;
  provider_code: string;
  name: string;
  type: string; // LEAGUE | TOURNAMENT
  slug: string;
  season: string | null;
  logo: string | null;
  country: string | null;
  start_date: string | null;
  end_date: string | null;
}

export interface TournamentDetail extends Tournament {
  team_count: number;
  match_count: number;
}

export type MatchStatus =
  | "SCHEDULED"
  | "LIVE"
  | "HALFTIME"
  | "FINISHED"
  | "POSTPONED"
  | "CANCELLED"
  | "SUSPENDED";

export interface Match {
  id: number;
  provider_match_id: number;
  tournament_id: number;
  home_team: Team | null;
  away_team: Team | null;
  kickoff: string; // ISO datetime
  status: MatchStatus;
  minute: number | null;
  venue: string | null;
  referee: string | null;
  attendance: number | null;
  matchday: number | null;
  stage: string | null;
  group: string | null;
  score_home: number | null;
  score_away: number | null;
  halftime_score_home: number | null;
  halftime_score_away: number | null;
  winner: string | null;
}

export interface StandingRow {
  id: number;
  team: Team;
  stage: string | null;
  group: string | null;
  position: number;
  played: number;
  won: number;
  draw: number;
  lost: number;
  goals_for: number;
  goals_against: number;
  goal_difference: number;
  points: number;
  form: string | null; // "W,W,D,L,W"
}

export interface StandingGroup {
  group: string | null;
  stage: string | null;
  rows: StandingRow[];
}

// ─── Milestone 3: Match Detail ────────────────────────────────────────────────

export type MatchEventType = "GOAL" | "YELLOW_CARD" | "RED_CARD" | "SUBSTITUTION";

export interface MatchEvent {
  minute: number;
  type: MatchEventType;
  team: "home" | "away";
  player: string;
  assist: string | null;
  detail: string | null;
}

export interface MatchStats {
  possession_home: number;
  possession_away: number;
  shots_home: number;
  shots_away: number;
  shots_on_target_home: number;
  shots_on_target_away: number;
  corners_home: number;
  corners_away: number;
  fouls_home: number;
  fouls_away: number;
  yellow_cards_home: number;
  yellow_cards_away: number;
  red_cards_home: number;
  red_cards_away: number;
  offsides_home: number;
  offsides_away: number;
  xg_home: number;
  xg_away: number;
}

export interface LineupPlayer {
  number: number;
  name: string;
  position: "GK" | "DEF" | "MID" | "FWD";
  is_starter: boolean;
}

export interface TeamLineup {
  team_name: string;
  formation: string;
  coach: string;
  players: LineupPlayer[];
}

export interface MatchLineups {
  home: TeamLineup;
  away: TeamLineup;
}

// ─── Milestone 4: Knockout bracket ─────────────────────────────────────────────

export interface KnockoutSlot {
  home_label: string;
  away_label: string;
}

export interface KnockoutRound {
  stage: string;
  label: string;
  matches: Match[];
  slots: KnockoutSlot[];
}

export interface KnockoutBracket {
  tournament_id: number;
  is_projected: boolean;
  rounds: KnockoutRound[];
}

// ─── Milestone 5: News, Stats, Search ──────────────────────────────────────────

export interface NewsItem {
  title: string;
  thumbnail: string | null;
  source: string;
  url: string;
  published: string | null;
}

export interface PlayerStat {
  name: string;
  team: string;
  goals: number;
  assists: number;
  yellow_cards: number;
  red_cards: number;
  clean_sheets: number;
  appearances: number;
}

export interface TournamentStats {
  top_scorers: PlayerStat[];
  top_assists: PlayerStat[];
  clean_sheets: PlayerStat[];
  most_cards: PlayerStat[];
  matches_counted: number;
}

export interface TeamSearchResult {
  name: string;
  short_name: string | null;
  crest: string | null;
  tournament_id: number;
}

export interface PlayerSearchResult {
  name: string;
  team: string;
  position: string;
}

export interface SearchResults {
  teams: TeamSearchResult[];
  players: PlayerSearchResult[];
}
