"""
Model Match - 1 trận đấu. Phase 1 chỉ lưu thông tin cơ bản (chưa có Match Event/Stats/Lineup,
các phần đó sẽ làm ở Milestone 3 với mock_provider).
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MatchStatus:
    """Các status chuẩn hoá nội bộ, map từ status của football-data.org."""

    SCHEDULED = "SCHEDULED"
    LIVE = "LIVE"
    HALFTIME = "HALFTIME"
    FINISHED = "FINISHED"
    POSTPONED = "POSTPONED"
    CANCELLED = "CANCELLED"
    SUSPENDED = "SUSPENDED"


class Match(Base):
    __tablename__ = "matches"
    __table_args__ = (UniqueConstraint("provider_match_id", name="uq_match_provider_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    provider_match_id: Mapped[int] = mapped_column(Integer, index=True)

    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    home_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True)
    away_team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="SET NULL"), nullable=True, index=True)

    kickoff: Mapped[datetime] = mapped_column(DateTime, index=True)  # đã convert sang UTC-aware datetime
    status: Mapped[str] = mapped_column(String(20), default=MatchStatus.SCHEDULED, index=True)
    minute: Mapped[int | None] = mapped_column(Integer, nullable=True)

    venue: Mapped[str | None] = mapped_column(String(255), nullable=True)
    referee: Mapped[str | None] = mapped_column(String(255), nullable=True)
    attendance: Mapped[int | None] = mapped_column(Integer, nullable=True)

    matchday: Mapped[int | None] = mapped_column(Integer, nullable=True)
    stage: Mapped[str | None] = mapped_column(String(50), nullable=True)  # GROUP_STAGE, FINAL...
    group: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Group A, Group B...

    score_home: Mapped[int | None] = mapped_column(Integer, nullable=True)
    score_away: Mapped[int | None] = mapped_column(Integer, nullable=True)
    halftime_score_home: Mapped[int | None] = mapped_column(Integer, nullable=True)
    halftime_score_away: Mapped[int | None] = mapped_column(Integer, nullable=True)
    winner: Mapped[str | None] = mapped_column(String(20), nullable=True)  # HOME_TEAM | AWAY_TEAM | DRAW

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    tournament = relationship("Tournament", back_populates="matches")
    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])

    def __repr__(self) -> str:
        return f"<Match {self.home_team_id} vs {self.away_team_id} ({self.status})>"
