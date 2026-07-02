"""
Unit test cho normalizer football-data.org — pure function nên test không cần DB/network.
Run: pytest tests/
"""
from app.normalizers.football_data_org import (
    normalize_match,
    normalize_standings_response,
    normalize_team,
)


def test_normalize_team_basic():
    raw = {"id": 1, "name": "Brazil", "shortName": "Brazil", "tla": "BRA",
           "crest": "bra.svg", "area": {"name": "Brazil"}}
    result = normalize_team(raw)
    assert result["provider_team_id"] == 1
    assert result["name"] == "Brazil"
    assert result["country"] == "Brazil"


def test_normalize_match_maps_status_and_score():
    raw = {
        "id": 100, "utcDate": "2026-07-01T15:00:00Z", "status": "IN_PLAY", "minute": 65,
        "venue": "Maracana", "matchday": 1, "stage": "GROUP_STAGE", "group": "Group A",
        "referees": [{"name": "John Doe"}],
        "homeTeam": {"id": 2}, "awayTeam": {"id": 1},
        "score": {"winner": None, "fullTime": {"home": 2, "away": 1}, "halfTime": {"home": 1, "away": 0}},
    }
    result = normalize_match(raw)
    assert result["status"] == "LIVE"  # IN_PLAY -> LIVE
    assert result["score_home"] == 2
    assert result["score_away"] == 1
    assert result["referee"] == "John Doe"
    assert result["kickoff"].year == 2026


def test_normalize_standings_response_filters_total_only():
    raw = {
        "standings": [
            {"stage": "GROUP_STAGE", "type": "TOTAL", "group": "Group A", "table": [
                {"position": 1, "team": {"id": 2}, "playedGames": 1, "points": 3},
            ]},
            {"stage": "GROUP_STAGE", "type": "HOME", "group": "Group A", "table": [
                {"position": 1, "team": {"id": 2}, "playedGames": 1, "points": 3},
            ]},
        ]
    }
    rows = normalize_standings_response(raw)
    assert len(rows) == 1  # bỏ qua block HOME, chỉ giữ TOTAL
    assert rows[0]["points"] == 3
