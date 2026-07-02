"""
Cron đơn giản dùng APScheduler (chưa cần realtime, Milestone 1 chỉ cần polling theo phút).
Sẽ được nâng cấp ở Milestone 4 (polling 15-30s cho live match) và Milestone 6 (WebSocket).
"""
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings
from app.core.database import SessionLocal
from app.providers.football_data_org import FootballDataOrgProvider
from app.services.sync_service import SyncService

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone="UTC")


def sync_job(job_name: str, sync_method_name: str):
    """Tạo 1 DB session riêng cho mỗi lần job chạy, lặp qua tất cả competition đã config."""
    db = SessionLocal()
    provider = FootballDataOrgProvider()
    service = SyncService(db, provider)

    for code in settings.competitions:
        try:
            getattr(service, sync_method_name)(code)
            logger.info("[cron:%s] synced %s OK", job_name, code)
        except Exception:  # noqa: BLE001
            logger.exception("[cron:%s] failed to sync %s", job_name, code)

    db.close()


def sync_fixtures_job():
    sync_job("fixtures", "sync_matches")


def sync_standings_job():
    sync_job("standings", "sync_standings")


def sync_teams_job():
    sync_job("teams", "sync_teams")


def start_scheduler():
    """Gọi từ main.py lúc startup. Idempotent: gọi 2 lần không add job trùng vì check running."""
    if scheduler.running:
        return

    scheduler.add_job(
        sync_fixtures_job,
        "interval",
        minutes=settings.FIXTURES_SYNC_INTERVAL_MINUTES,
        id="sync_fixtures",
        # next_run_time=None giúp không chạy ngay khi add (initial_seed đã chạy lúc startup)
        next_run_time=None,
    )
    scheduler.add_job(
        sync_standings_job,
        "interval",
        minutes=settings.STANDINGS_SYNC_INTERVAL_MINUTES,
        id="sync_standings",
        next_run_time=None,
    )
    scheduler.add_job(
        sync_teams_job,
        "interval",
        minutes=settings.TEAMS_SYNC_INTERVAL_MINUTES,
        id="sync_teams",
        next_run_time=None,
    )
    scheduler.start()
    logger.info("Scheduler started: fixtures every %sm, standings every %sm, teams every %sm",
                settings.FIXTURES_SYNC_INTERVAL_MINUTES,
                settings.STANDINGS_SYNC_INTERVAL_MINUTES,
                settings.TEAMS_SYNC_INTERVAL_MINUTES)


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")
