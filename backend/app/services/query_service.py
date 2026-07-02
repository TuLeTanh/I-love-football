"""
QueryService: tập hợp các hàm query phục vụ REST endpoints (api/).
Tách riêng khỏi SyncService vì đây là read-path, không động vào provider.
"""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Match, MatchStatus, Standing, Tournament


class QueryService:
    def __init__(self, db: Session):
        self.db = db

    # ------------------------------------------------------------------ #
    # Tournament
    # ------------------------------------------------------------------ #
    def list_tournaments(self) -> list[Tournament]:
        return list(self.db.scalars(select(Tournament).order_by(Tournament.name)))

    def get_tournament(self, tournament_id: int) -> Tournament | None:
        return self.db.get(Tournament, tournament_id)

    def get_tournament_by_slug(self, slug: str) -> Tournament | None:
        return self.db.scalar(select(Tournament).where(Tournament.slug == slug))

    # ------------------------------------------------------------------ #
    # Matches
    # ------------------------------------------------------------------ #
    def _match_query(self):
        return select(Match).options(joinedload(Match.home_team), joinedload(Match.away_team))

    def list_matches_live(self, tournament_id: int | None = None) -> list[Match]:
        stmt = self._match_query().where(Match.status.in_([MatchStatus.LIVE, MatchStatus.HALFTIME]))
        if tournament_id:
            stmt = stmt.where(Match.tournament_id == tournament_id)
        stmt = stmt.order_by(Match.kickoff)
        return list(self.db.scalars(stmt))

    def list_matches_upcoming(self, tournament_id: int | None = None) -> list[Match]:
        now = datetime.now(timezone.utc)
        stmt = self._match_query().where(
            Match.status == MatchStatus.SCHEDULED,
            Match.kickoff >= now,
        )
        if tournament_id:
            stmt = stmt.where(Match.tournament_id == tournament_id)
        stmt = stmt.order_by(Match.kickoff)
        return list(self.db.scalars(stmt))

    def list_matches_finished(self, tournament_id: int | None = None) -> list[Match]:
        stmt = self._match_query().where(Match.status == MatchStatus.FINISHED)
        if tournament_id:
            stmt = stmt.where(Match.tournament_id == tournament_id)
        stmt = stmt.order_by(Match.kickoff.desc())
        return list(self.db.scalars(stmt))

    def get_match(self, match_id: int) -> Match | None:
        stmt = self._match_query().where(Match.id == match_id)
        return self.db.scalar(stmt)

    # ------------------------------------------------------------------ #
    # Standings
    # ------------------------------------------------------------------ #
    def list_standings(self, tournament_id: int) -> list[Standing]:
        stmt = (
            select(Standing)
            .options(joinedload(Standing.team))
            .where(Standing.tournament_id == tournament_id)
            .order_by(Standing.group, Standing.position)
        )
        return list(self.db.scalars(stmt))
