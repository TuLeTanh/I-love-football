"""
Model Team - đội bóng tham gia 1 tournament.
Lưu ý: cùng 1 đội (theo provider_team_id) có thể xuất hiện ở nhiều tournament khác nhau,
nên ta lưu theo cặp (provider_team_id, tournament_id) để đơn giản cho Milestone 1.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("provider_team_id", "tournament_id", name="uq_team_provider_tournament"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # id của team bên provider (football-data.org)
    provider_team_id: Mapped[int] = mapped_column(Integer, index=True)

    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)

    name: Mapped[str] = mapped_column(String(255))
    short_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tla: Mapped[str | None] = mapped_column(String(10), nullable=True)  # 3-letter code, vd FRA
    crest: Mapped[str | None] = mapped_column(String(500), nullable=True)  # logo url
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    tournament = relationship("Tournament", back_populates="teams")

    def __repr__(self) -> str:
        return f"<Team {self.name}>"
