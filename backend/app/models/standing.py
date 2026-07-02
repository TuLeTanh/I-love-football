"""
Model Standing - 1 dòng trong bảng xếp hạng của 1 group/stage.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Standing(Base):
    __tablename__ = "standings"
    __table_args__ = (
        UniqueConstraint("tournament_id", "team_id", "stage", "group", name="uq_standing_row"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    tournament_id: Mapped[int] = mapped_column(ForeignKey("tournaments.id", ondelete="CASCADE"), index=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="CASCADE"), index=True)

    stage: Mapped[str | None] = mapped_column(String(50), nullable=True)  # GROUP_STAGE, LEAGUE...
    group: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Group A, null nếu là giải vô địch quốc gia

    position: Mapped[int] = mapped_column(Integer)
    played: Mapped[int] = mapped_column(Integer, default=0)
    won: Mapped[int] = mapped_column(Integer, default=0)
    draw: Mapped[int] = mapped_column(Integer, default=0)
    lost: Mapped[int] = mapped_column(Integer, default=0)
    goals_for: Mapped[int] = mapped_column(Integer, default=0)
    goals_against: Mapped[int] = mapped_column(Integer, default=0)
    goal_difference: Mapped[int] = mapped_column(Integer, default=0)
    points: Mapped[int] = mapped_column(Integer, default=0)
    form: Mapped[str | None] = mapped_column(String(50), nullable=True)  # vd "W,W,D,L,W" -> dùng cho last5

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    tournament = relationship("Tournament", back_populates="standings")
    team = relationship("Team")

    def __repr__(self) -> str:
        return f"<Standing pos={self.position} team_id={self.team_id}>"
