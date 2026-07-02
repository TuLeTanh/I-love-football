"""
Model Tournament - đại diện cho 1 giải đấu / 1 mùa giải (World Cup, Premier League...).
"""
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Tournament(Base):
    __tablename__ = "tournaments"
    __table_args__ = (UniqueConstraint("provider_code", name="uq_tournament_provider_code"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Mã của competition bên provider (football-data.org dùng code: "WC", "PL", "CL"...)
    provider_code: Mapped[str] = mapped_column(String(20), index=True)

    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[str] = mapped_column(String(30), default="LEAGUE")  # LEAGUE | TOURNAMENT (mock_v2)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    season: Mapped[str | None] = mapped_column(String(20), nullable=True)
    logo: Mapped[str | None] = mapped_column(String(500), nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    teams = relationship("Team", back_populates="tournament", cascade="all, delete-orphan")
    matches = relationship("Match", back_populates="tournament", cascade="all, delete-orphan")
    standings = relationship("Standing", back_populates="tournament", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Tournament {self.provider_code} {self.name}>"
