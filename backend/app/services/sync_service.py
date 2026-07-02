"""
SyncService: chịu trách nhiệm lấy data từ Provider, normalize, rồi upsert vào DB.
Đây là service được Scheduler (jobs/scheduler.py) gọi định kỳ, và cũng có thể gọi tay
qua script/CLI để seed data lần đầu.
"""
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import COMPETITION_CONFIG
from app.models import Match, Standing, Team, Tournament
from app.normalizers.football_data_org import (
    normalize_match,
    normalize_standings_response,
    normalize_team,
    normalize_tournament,
)
from app.providers.base import BaseFootballProvider

logger = logging.getLogger(__name__)


class SyncService:
    def __init__(self, db: Session, provider: BaseFootballProvider):
        self.db = db
        self.provider = provider

    # ------------------------------------------------------------------ #
    # Tournament
    # ------------------------------------------------------------------ #
    def get_or_create_tournament(self, competition_code: str, raw_competition: dict | None = None,
                                  raw_season: dict | None = None) -> Tournament:
        tournament = self.db.scalar(
            select(Tournament).where(Tournament.provider_code == competition_code)
        )
        if tournament:
            return tournament

        meta = COMPETITION_CONFIG.get(competition_code, {})
        data = normalize_tournament(raw_competition or {}, raw_season)
        tournament = Tournament(
            provider_code=competition_code,
            name=data.get("name") or meta.get("name") or competition_code,
            type=data.get("type") or meta.get("type") or "LEAGUE",
            slug=meta.get("slug") or competition_code.lower(),
            season=data.get("season"),
            logo=data.get("logo"),
            start_date=data.get("start_date") or None,
            end_date=data.get("end_date") or None,
        )
        self.db.add(tournament)
        self.db.commit()
        self.db.refresh(tournament)
        logger.info("Created tournament %s (%s)", tournament.name, tournament.provider_code)
        return tournament

    # ------------------------------------------------------------------ #
    # Teams
    # ------------------------------------------------------------------ #
    def sync_teams(self, competition_code: str) -> Tournament:
        raw = self.provider.get_teams(competition_code)
        tournament = self.get_or_create_tournament(
            competition_code,
            raw_competition=raw.get("competition"),
            raw_season=raw.get("season"),
        )

        for raw_team in raw.get("teams", []):
            data = normalize_team(raw_team)
            team = self.db.scalar(
                select(Team).where(
                    Team.provider_team_id == data["provider_team_id"],
                    Team.tournament_id == tournament.id,
                )
            )
            if team:
                for key, value in data.items():
                    setattr(team, key, value)
            else:
                team = Team(tournament_id=tournament.id, **data)
                self.db.add(team)

        self.db.commit()
        logger.info("Synced %d teams for %s", len(raw.get("teams", [])), competition_code)
        return tournament

    def _team_id_by_provider_id(self, tournament_id: int, provider_team_id: int | None) -> int | None:
        if provider_team_id is None:
            return None
        team = self.db.scalar(
            select(Team).where(
                Team.provider_team_id == provider_team_id,
                Team.tournament_id == tournament_id,
            )
        )
        return team.id if team else None

    # ------------------------------------------------------------------ #
    # Matches
    # ------------------------------------------------------------------ #
    def sync_matches(self, competition_code: str, **filters) -> Tournament:
        raw = self.provider.get_matches(competition_code, **filters)
        tournament = self.get_or_create_tournament(
            competition_code,
            # football-data.org trả "competition" ở top-level response, không phải trong từng match
            raw_competition=raw.get("competition"),
            raw_season=raw.get("season"),
        )

        count = 0
        for raw_match in raw.get("matches", []):
            data = normalize_match(raw_match)
            home_provider_id = data.pop("provider_home_team_id")
            away_provider_id = data.pop("provider_away_team_id")

            match = self.db.scalar(
                select(Match).where(Match.provider_match_id == data["provider_match_id"])
            )
            payload = {
                **data,
                "tournament_id": tournament.id,
                "home_team_id": self._team_id_by_provider_id(tournament.id, home_provider_id),
                "away_team_id": self._team_id_by_provider_id(tournament.id, away_provider_id),
            }
            if match:
                for key, value in payload.items():
                    setattr(match, key, value)
            else:
                match = Match(**payload)
                self.db.add(match)
            count += 1

        self.db.commit()
        logger.info("Synced %d matches for %s", count, competition_code)
        return tournament

    # ------------------------------------------------------------------ #
    # Milestone 4: live score sync (cron 15-30s, chỉ gọi khi cần - xem jobs/scheduler.py)
    # ------------------------------------------------------------------ #
    def sync_live_matches(self, competition_code: str) -> Tournament:
        """Đồng bộ nhanh chỉ các trận đang live. football-data.org hỗ trợ filter
        status=LIVE (gộp cả IN_PLAY + PAUSED phía provider), nên tái dùng thẳng sync_matches
        với filter này - không cần đổi normalizer/model.
        """
        return self.sync_matches(competition_code, status="LIVE")

    # ------------------------------------------------------------------ #
    # Standings
    # ------------------------------------------------------------------ #
    def sync_standings(self, competition_code: str) -> Tournament:
        raw = self.provider.get_standings(competition_code)
        tournament = self.get_or_create_tournament(
            competition_code,
            raw_competition=raw.get("competition"),
            raw_season=raw.get("season"),
        )

        rows = normalize_standings_response(raw)
        for row in rows:
            provider_team_id = row.pop("provider_team_id")
            team_id = self._team_id_by_provider_id(tournament.id, provider_team_id)
            if team_id is None:
                # Team chưa có trong DB (vd chưa sync_teams) -> bỏ qua dòng này, sẽ có ở lần sync sau.
                logger.warning(
                    "Skip standing row, team provider_id=%s not found for tournament %s",
                    provider_team_id, competition_code,
                )
                continue

            standing = self.db.scalar(
                select(Standing).where(
                    Standing.tournament_id == tournament.id,
                    Standing.team_id == team_id,
                    Standing.stage == row["stage"],
                    Standing.group == row["group"],
                )
            )
            payload = {**row, "tournament_id": tournament.id, "team_id": team_id}
            if standing:
                for key, value in payload.items():
                    setattr(standing, key, value)
            else:
                standing = Standing(**payload)
                self.db.add(standing)

        self.db.commit()
        logger.info("Synced %d standing rows for %s", len(rows), competition_code)
        return tournament

    # ------------------------------------------------------------------ #
    # Full sync (dùng cho seed lần đầu / cron full)
    # ------------------------------------------------------------------ #
    def sync_all(self, competition_code: str) -> Tournament:
        # Thứ tự quan trọng: teams trước (để có team_id), rồi matches, rồi standings.
        self.sync_teams(competition_code)
        self.sync_matches(competition_code)
        tournament = self.sync_standings(competition_code)
        return tournament
