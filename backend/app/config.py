"""
Cấu hình tập trung cho toàn app.
Đọc từ biến môi trường / file .env (xem .env.example).
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/football_hub"

    # football-data.org provider
    FOOTBALL_DATA_API_KEY: str = ""
    FOOTBALL_DATA_BASE_URL: str = "https://api.football-data.org/v4"

    # Danh sách competition code sẽ đồng bộ, phân tách bởi dấu phẩy. Ví dụ: "WC,PL,CL"
    DEFAULT_COMPETITIONS: str = "WC"

    # Cron interval (phút)
    FIXTURES_SYNC_INTERVAL_MINUTES: int = 5
    STANDINGS_SYNC_INTERVAL_MINUTES: int = 5
    TEAMS_SYNC_INTERVAL_MINUTES: int = 60

    APP_ENV: str = "development"

    @property
    def competitions(self) -> List[str]:
        return [c.strip() for c in self.DEFAULT_COMPETITIONS.split(",") if c.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

# Mapping competition code (football-data.org) -> metadata hiển thị.
# Sau này thêm Premier League / Champions League / Euro chỉ cần thêm dòng ở đây (Milestone 6).
COMPETITION_CONFIG = {
    "WC": {"name": "FIFA World Cup", "type": "TOURNAMENT", "slug": "world-cup"},
    "PL": {"name": "Premier League", "type": "LEAGUE", "slug": "premier-league"},
    "CL": {"name": "UEFA Champions League", "type": "TOURNAMENT", "slug": "champions-league"},
    "EC": {"name": "European Championship", "type": "TOURNAMENT", "slug": "euro"},
}
