"""
Pydantic schemas dùng để serialize response trả ra cho frontend.
Giữ field name khớp với những gì frontend cần theo PRD (kickoff, score_home/away...).
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_team_id: int
    name: str
    short_name: str | None = None
    tla: str | None = None
    crest: str | None = None
    country: str | None = None


class TournamentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_code: str
    name: str
    type: str
    slug: str
    season: str | None = None
    logo: str | None = None
    country: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class TournamentDetailOut(TournamentOut):
    team_count: int = 0
    match_count: int = 0


class MatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_match_id: int
    tournament_id: int
    home_team: TeamOut | None = None
    away_team: TeamOut | None = None
    kickoff: datetime
    status: str
    minute: int | None = None
    venue: str | None = None
    referee: str | None = None
    attendance: int | None = None
    matchday: int | None = None
    stage: str | None = None
    group: str | None = None
    score_home: int | None = None
    score_away: int | None = None
    halftime_score_home: int | None = None
    halftime_score_away: int | None = None
    winner: str | None = None


class StandingRowOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    team: TeamOut
    stage: str | None = None
    group: str | None = None
    position: int
    played: int
    won: int
    draw: int
    lost: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
    form: str | None = None


class StandingGroupOut(BaseModel):
    """1 nhóm trong bảng xếp hạng (vd Group A) -- frontend dùng để render GroupTabs."""

    group: str | None
    stage: str | None
    rows: list[StandingRowOut]


# ──────────────────────────────────────────────────────────────────────────────
# Milestone 3: Match Detail schemas (events, stats, lineups)
# ──────────────────────────────────────────────────────────────────────────────

class MatchEventOut(BaseModel):
    minute: int
    type: str           # GOAL | YELLOW_CARD | RED_CARD | SUBSTITUTION
    team: str           # "home" | "away"
    player: str
    assist: str | None = None
    detail: str | None = None


class MatchStatsOut(BaseModel):
    possession_home: int
    possession_away: int
    shots_home: int
    shots_away: int
    shots_on_target_home: int
    shots_on_target_away: int
    corners_home: int
    corners_away: int
    fouls_home: int
    fouls_away: int
    yellow_cards_home: int
    yellow_cards_away: int
    red_cards_home: int
    red_cards_away: int
    offsides_home: int
    offsides_away: int
    xg_home: float
    xg_away: float


class LineupPlayerOut(BaseModel):
    number: int
    name: str
    position: str       # GK | DEF | MID | FWD
    is_starter: bool


class TeamLineupOut(BaseModel):
    team_name: str
    formation: str
    coach: str
    players: list[LineupPlayerOut]


class MatchLineupsOut(BaseModel):
    home: TeamLineupOut
    away: TeamLineupOut


# ──────────────────────────────────────────────────────────────────────────────
# Milestone 4: Knockout bracket schemas
# ──────────────────────────────────────────────────────────────────────────────

class KnockoutSlotOut(BaseModel):
    """1 cặp đấu MOCK (chưa có fixture thật) - dùng khi is_projected=True.
    Chỉ có label mô tả (vd 'Winner Group A'), chưa có team/score thật."""

    home_label: str
    away_label: str


class KnockoutRoundOut(BaseModel):
    stage: str          # LAST_16 | QUARTER_FINALS | SEMI_FINALS | THIRD_PLACE | FINAL ...
    label: str           # tên hiển thị, vd "Quarter-Finals"
    matches: list[MatchOut] = []       # data thật, populated khi is_projected=False
    slots: list[KnockoutSlotOut] = []  # data mock, populated khi is_projected=True


class KnockoutBracketOut(BaseModel):
    tournament_id: int
    is_projected: bool  # True = bracket mock/dự đoán vì giải chưa vào knockout thật
    rounds: list[KnockoutRoundOut]


# ──────────────────────────────────────────────────────────────────────────────
# Milestone 5: News (RSS), Stats, Search
# ──────────────────────────────────────────────────────────────────────────────

class NewsItemOut(BaseModel):
    title: str
    thumbnail: str | None = None
    source: str
    url: str
    published: str | None = None  # raw RSS pubDate string, format ở frontend


class PlayerStatOut(BaseModel):
    name: str
    team: str
    goals: int = 0
    assists: int = 0
    yellow_cards: int = 0
    red_cards: int = 0
    clean_sheets: int = 0
    appearances: int = 0


class TournamentStatsOut(BaseModel):
    top_scorers: list[PlayerStatOut]
    top_assists: list[PlayerStatOut]
    clean_sheets: list[PlayerStatOut]
    most_cards: list[PlayerStatOut]
    matches_counted: int


class TeamSearchOut(BaseModel):
    name: str
    short_name: str | None = None
    crest: str | None = None
    tournament_id: int


class PlayerSearchOut(BaseModel):
    name: str
    team: str
    position: str


class SearchResultsOut(BaseModel):
    teams: list[TeamSearchOut]
    players: list[PlayerSearchOut]
