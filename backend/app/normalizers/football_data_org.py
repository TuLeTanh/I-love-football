"""
Normalizer cho football-data.org.
Nhiệm vụ: convert raw JSON của provider -> dict field-name khớp đúng model SQLAlchemy.
Không động vào DB ở đây, chỉ pure transform function -> dễ unit test.
"""
from datetime import datetime

# Map status của football-data.org -> status chuẩn nội bộ.
# football-data.org dùng: SCHEDULED, TIMED, IN_PLAY, PAUSED, FINISHED, POSTPONED, SUSPENDED, CANCELLED, AWARDED
_STATUS_MAP = {
    "SCHEDULED": "SCHEDULED",
    "TIMED": "SCHEDULED",
    "IN_PLAY": "LIVE",
    "PAUSED": "HALFTIME",
    "FINISHED": "FINISHED",
    "POSTPONED": "POSTPONED",
    "SUSPENDED": "SUSPENDED",
    "CANCELLED": "CANCELLED",
    "AWARDED": "FINISHED",
}


def _parse_utc_date(utc_date: str | None) -> datetime | None:
    """football-data.org trả utcDate dạng '2022-02-27T16:05:00Z'."""
    if not utc_date:
        return None
    # Python's fromisoformat (3.11+) hiểu được hậu tố 'Z' trực tiếp; để an toàn cho version cũ hơn ta tự replace.
    return datetime.fromisoformat(utc_date.replace("Z", "+00:00"))


def normalize_team(raw_team: dict) -> dict:
    """1 item trong raw_teams['teams'] -> dict khớp model Team (chưa có tournament_id)."""
    return {
        "provider_team_id": raw_team["id"],
        "name": raw_team.get("name") or raw_team.get("shortName") or "Unknown",
        "short_name": raw_team.get("shortName"),
        "tla": raw_team.get("tla"),
        "crest": raw_team.get("crest"),
        "country": (raw_team.get("area") or {}).get("name"),
    }


def normalize_match(raw_match: dict) -> dict:
    """1 item trong raw_matches['matches'] -> dict khớp model Match (chưa có tournament_id/team ids đã resolve)."""
    score = raw_match.get("score") or {}
    full_time = score.get("fullTime") or {}
    half_time = score.get("halfTime") or {}

    raw_status = raw_match.get("status", "SCHEDULED")

    return {
        "provider_match_id": raw_match["id"],
        "provider_home_team_id": (raw_match.get("homeTeam") or {}).get("id"),
        "provider_away_team_id": (raw_match.get("awayTeam") or {}).get("id"),
        "kickoff": _parse_utc_date(raw_match.get("utcDate")),
        "status": _STATUS_MAP.get(raw_status, "SCHEDULED"),
        "minute": raw_match.get("minute"),
        "venue": raw_match.get("venue"),
        "referee": _first_referee_name(raw_match.get("referees")),
        "attendance": raw_match.get("attendance"),
        "matchday": raw_match.get("matchday"),
        "stage": raw_match.get("stage"),
        "group": raw_match.get("group"),
        "score_home": full_time.get("home", full_time.get("homeTeam")),
        "score_away": full_time.get("away", full_time.get("awayTeam")),
        "halftime_score_home": half_time.get("home", half_time.get("homeTeam")),
        "halftime_score_away": half_time.get("away", half_time.get("awayTeam")),
        "winner": score.get("winner"),
    }


def _first_referee_name(referees: list | None) -> str | None:
    if not referees:
        return None
    return referees[0].get("name")


def normalize_standing_row(raw_row: dict, stage: str | None, group: str | None) -> dict:
    """1 item trong standings[x]['table'] -> dict khớp model Standing (chưa có tournament_id/team_id đã resolve)."""
    team = raw_row.get("team") or {}
    return {
        "provider_team_id": team.get("id"),
        "stage": stage,
        "group": group,
        "position": raw_row.get("position"),
        "played": raw_row.get("playedGames", 0),
        "won": raw_row.get("won", 0),
        "draw": raw_row.get("draw", 0),
        "lost": raw_row.get("lost", 0),
        "goals_for": raw_row.get("goalsFor", 0),
        "goals_against": raw_row.get("goalsAgainst", 0),
        "goal_difference": raw_row.get("goalDifference", 0),
        "points": raw_row.get("points", 0),
        "form": raw_row.get("form"),
    }


def normalize_standings_response(raw_standings_response: dict) -> list[dict]:
    """raw response /standings -> list các dict đã normalize, mỗi dict là 1 dòng standing.
    1 competition có thể có nhiều block trong 'standings' (vd nhiều group A, B, C... hoặc TOTAL/HOME/AWAY).
    Milestone 1 ta lấy type == 'TOTAL' (bỏ qua HOME/AWAY breakdown để tránh trùng team).
    """
    rows: list[dict] = []
    for block in raw_standings_response.get("standings", []):
        if block.get("type") and block.get("type") != "TOTAL":
            continue
        stage = block.get("stage")
        group = block.get("group")
        for raw_row in block.get("table", []):
            rows.append(normalize_standing_row(raw_row, stage=stage, group=group))
    return rows


def _parse_date(value: str | None):
    if not value:
        return None
    return datetime.fromisoformat(value).date()


def normalize_tournament(raw_competition: dict, season: dict | None = None) -> dict:
    """football-data.org trả 'competition' lồng trong response của matches/standings/teams.
    raw_competition vd: {"id": 2015, "name": "Ligue 1", "code": "FL1", "type": "LEAGUE", "emblem": "..."}
    """
    season = season or {}
    return {
        "name": raw_competition.get("name"),
        "type": raw_competition.get("type", "LEAGUE"),
        "season": season.get("startDate", "")[:4] if season.get("startDate") else None,
        "logo": raw_competition.get("emblem"),
        "start_date": _parse_date(season.get("startDate")),
        "end_date": _parse_date(season.get("endDate")),
    }
