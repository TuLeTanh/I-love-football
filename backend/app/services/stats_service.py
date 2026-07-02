"""
StatsService - Milestone 5.
Top scorer / top assist / clean sheet / cards cho 1 tournament.

Kiến trúc: TÁI SỬ DỤNG mock_provider (đã build ở Milestone 3) thay vì thêm bảng
Player/MatchEvent thật xuống DB. generate_lineups()/generate_events() là DETERMINISTIC
(seed = match.id) nên lặp lại qua toàn bộ trận FINISHED và tổng hợp lại luôn ra cùng
1 kết quả — không cần persist gì thêm ở giai đoạn mock này.

Khi nâng cấp lên provider trả phí có player-stats thật (API-Football...), chỉ cần thay
nguồn dữ liệu bên trong hàm này; endpoint /stats/{tournament} và frontend giữ nguyên.
"""
import time

from app.config import settings
from app.providers import mock_provider
from app.services.query_service import QueryService

_cache: dict[int, tuple[float, dict]] = {}


class StatsService:
    def __init__(self, db):
        self.db = db
        self.qs = QueryService(db)

    def get_tournament_stats(self, tournament_id: int, top_n: int = 10) -> dict:
        cached = _cache.get(tournament_id)
        ttl_seconds = settings.STATS_CACHE_TTL_MINUTES * 60
        if cached and (time.time() - cached[0]) < ttl_seconds:
            return cached[1]

        matches = self.qs.list_matches_finished(tournament_id)
        players: dict[tuple[str, str], dict] = {}  # (player_name, team_name) -> aggregate row

        def bump(name: str, team: str, **deltas: int) -> None:
            row = players.setdefault(
                (name, team),
                {"name": name, "team": team, "goals": 0, "assists": 0, "yellow_cards": 0,
                 "red_cards": 0, "clean_sheets": 0, "appearances": 0},
            )
            for key, value in deltas.items():
                row[key] += value

        for match in matches:
            if not match.home_team or not match.away_team:
                continue

            lineups = mock_provider.generate_lineups(
                match_id=match.id,
                home_team_name=match.home_team.name,
                away_team_name=match.away_team.name,
                home_score=match.score_home,
                away_score=match.score_away,
            )
            events = mock_provider.generate_events(
                match_id=match.id,
                home_team_name=match.home_team.name,
                away_team_name=match.away_team.name,
                home_score=match.score_home,
                away_score=match.score_away,
                status=match.status,
                minute=match.minute,
                home_squad=lineups["home"]["players"],
                away_squad=lineups["away"]["players"],
            )

            home_clean = (match.score_away or 0) == 0
            away_clean = (match.score_home or 0) == 0

            for side, team_name, is_clean in (
                ("home", match.home_team.name, home_clean),
                ("away", match.away_team.name, away_clean),
            ):
                for p in lineups[side]["players"]:
                    if not p["is_starter"]:
                        continue
                    bump(p["name"], team_name, appearances=1, clean_sheets=1 if is_clean else 0)

            for ev in events:
                team_name = match.home_team.name if ev["team"] == "home" else match.away_team.name
                if ev["type"] == "GOAL":
                    bump(ev["player"], team_name, goals=1)
                    if ev["assist"]:
                        bump(ev["assist"], team_name, assists=1)
                elif ev["type"] == "YELLOW_CARD":
                    bump(ev["player"], team_name, yellow_cards=1)
                elif ev["type"] == "RED_CARD":
                    bump(ev["player"], team_name, red_cards=1)

        rows = list(players.values())
        result = {
            "top_scorers": sorted((r for r in rows if r["goals"] > 0), key=lambda r: -r["goals"])[:top_n],
            "top_assists": sorted((r for r in rows if r["assists"] > 0), key=lambda r: -r["assists"])[:top_n],
            "clean_sheets": sorted(
                (r for r in rows if r["clean_sheets"] > 0), key=lambda r: -r["clean_sheets"]
            )[:top_n],
            "most_cards": sorted(
                (r for r in rows if (r["yellow_cards"] + r["red_cards"]) > 0),
                key=lambda r: -(r["yellow_cards"] + r["red_cards"]),
            )[:top_n],
            "matches_counted": len(matches),
        }
        _cache[tournament_id] = (time.time(), result)
        return result
