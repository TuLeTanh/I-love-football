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

    # Milestone 4: cron live-score polling (giây). Job chạy đều đặn theo interval này nhưng
    # CHỈ thực sự gọi provider khi DB cho thấy có khả năng đang có trận live (xem
    # QueryService.has_matches_needing_live_sync) - tránh phí quota free tier (10 req/phút).
    LIVE_SYNC_INTERVAL_SECONDS: int = 20
    # Cửa sổ (phút) sau kickoff mà 1 trận vẫn "SCHEDULED" trong DB được coi là có thể đã bắt đầu
    # nhưng cron 5 phút chưa kịp cập nhật -> vẫn kích hoạt live-sync để bắt trạng thái LIVE sớm.
    LIVE_SYNC_STALE_WINDOW_MINUTES: int = 180

    # Milestone 5: News (RSS) — mặc định dùng Google News RSS search theo tên giải đấu
    # (không cần API key, không scrape, đúng PRD "Backend sẽ lấy RSS hoặc News API").
    # Muốn thêm feed cố định (BBC Sport, ESPN...) thì điền URL RSS vào đây, phân tách bởi dấu phẩy.
    NEWS_EXTRA_FEEDS: str = ""
    NEWS_CACHE_TTL_MINUTES: int = 30

    # Milestone 5: Stats — cache kết quả tổng hợp (top scorer/assist/...) trong process,
    # tránh phải lặp lại toàn bộ mock events mỗi request. Xem services/stats_service.py.
    STATS_CACHE_TTL_MINUTES: int = 15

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
