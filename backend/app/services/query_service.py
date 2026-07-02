"""
QueryService: tập hợp các hàm query phục vụ REST endpoints (api/).
Tách riêng khỏi SyncService vì đây là read-path, không động vào provider.
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.config import settings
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

    def get_tournament_by_provider_code(self, provider_code: str) -> Tournament | None:
        return self.db.scalar(select(Tournament).where(Tournament.provider_code == provider_code))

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

    def has_matches_needing_live_sync(self, tournament_id: int) -> bool:
        """Milestone 4: check RẺ (chỉ query DB, không gọi provider) xem tournament này có khả năng
        đang có trận diễn ra hay không, để cron live-sync quyết định có đáng gọi API hay không.

        True khi có ít nhất 1 trận:
          - đang LIVE/HALFTIME trong DB (chắc chắn cần refresh liên tục), HOẶC
          - đã qua giờ kickoff trong vòng LIVE_SYNC_STALE_WINDOW_MINUTES nhưng DB vẫn ghi SCHEDULED
            (tức là cron 5 phút thường chưa kịp cập nhật status -> cần check ngay).
        """
        now = datetime.now(timezone.utc)
        stale_since = now - timedelta(minutes=settings.LIVE_SYNC_STALE_WINDOW_MINUTES)

        stmt = select(Match.id).where(
            Match.tournament_id == tournament_id,
            (
                Match.status.in_([MatchStatus.LIVE, MatchStatus.HALFTIME])
                | (
                    (Match.status == MatchStatus.SCHEDULED)
                    & (Match.kickoff <= now)
                    & (Match.kickoff >= stale_since)
                )
            ),
        ).limit(1)
        return self.db.scalar(stmt) is not None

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
