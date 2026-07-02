"""
MatchDetailService - trả về data đầy đủ cho 1 trận (events, stats, lineups).

Kiến trúc "hybrid":
  - Data thật từ DB: match cơ bản (score, status, teams...)
  - Data mock (deterministic): events, stats, lineups sinh từ mock_provider
  - Sau này khi có API trả phí, thay mock bằng real provider ở đây, frontend không đổi.
"""
from sqlalchemy.orm import Session

from app.models import Match
from app.services.query_service import QueryService
from app.providers import mock_provider


class MatchDetailService:
    def __init__(self, db: Session):
        self.db = db
        self.qs = QueryService(db)

    def _get_match_or_none(self, match_id: int) -> Match | None:
        return self.qs.get_match(match_id)

    def get_lineups(self, match_id: int) -> dict | None:
        match = self._get_match_or_none(match_id)
        if not match:
            return None

        home_name = match.home_team.name if match.home_team else "Home Team"
        away_name = match.away_team.name if match.away_team else "Away Team"

        return mock_provider.generate_lineups(
            match_id=match.id,
            home_team_name=home_name,
            away_team_name=away_name,
            home_score=match.score_home,
            away_score=match.score_away,
        )

    def get_stats(self, match_id: int) -> dict | None:
        match = self._get_match_or_none(match_id)
        if not match:
            return None

        return mock_provider.generate_stats(
            match_id=match.id,
            home_score=match.score_home,
            away_score=match.score_away,
            status=match.status,
        )

    def get_events(self, match_id: int) -> list[dict] | None:
        match = self._get_match_or_none(match_id)
        if not match:
            return None

        home_name = match.home_team.name if match.home_team else "Home Team"
        away_name = match.away_team.name if match.away_team else "Away Team"

        # Generate lineups first để lấy tên cầu thủ (đảm bảo consistent với tab Lineups)
        lineups = mock_provider.generate_lineups(
            match_id=match.id,
            home_team_name=home_name,
            away_team_name=away_name,
            home_score=match.score_home,
            away_score=match.score_away,
        )

        return mock_provider.generate_events(
            match_id=match.id,
            home_team_name=home_name,
            away_team_name=away_name,
            home_score=match.score_home,
            away_score=match.score_away,
            status=match.status,
            minute=match.minute,
            home_squad=lineups["home"]["players"],
            away_squad=lineups["away"]["players"],
        )
