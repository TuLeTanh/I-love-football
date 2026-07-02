"""
Cron dùng APScheduler.
Milestone 1: polling theo phút (fixtures/standings/teams).
Milestone 4: thêm job live-score polling 15-30s cho trận đang diễn ra, có gate thông minh để
không phí quota provider (xem sync_live_scores_job). Milestone 6 sẽ cân nhắc chuyển sang WebSocket.
"""
import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import settings
from app.core.database import SessionLocal
from app.providers.football_data_org import FootballDataOrgProvider
from app.services.query_service import QueryService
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


def sync_live_scores_job():
    """Chạy mỗi LIVE_SYNC_INTERVAL_SECONDS giây, nhưng chỉ thực sự gọi provider cho competition
    nào DB cho thấy có khả năng đang có trận diễn ra (has_matches_needing_live_sync).
    Mục đích: polling nhanh (15-30s) như PRD yêu cầu, mà không phá vỡ rate limit free tier
    (~10 request/phút) khi không có trận nào đang đá - phần lớn thời gian trong ngày.
    """
    db = SessionLocal()
    try:
        query_service = QueryService(db)
        provider = FootballDataOrgProvider()
        service = SyncService(db, provider)

        for code in settings.competitions:
            tournament = query_service.get_tournament_by_provider_code(code)
            if tournament is None or not query_service.has_matches_needing_live_sync(tournament.id):
                continue
            try:
                service.sync_live_matches(code)
                logger.info("[cron:live] synced %s OK", code)
            except Exception:  # noqa: BLE001
                logger.exception("[cron:live] failed to sync %s", code)
    finally:
        db.close()


def start_scheduler():
    """Gọi từ main.py lúc startup. Idempotent: gọi 2 lần không add job trùng vì check running."""
    if scheduler.running:
        return

    scheduler.add_job(
        sync_fixtures_job,
        "interval",
        minutes=settings.FIXTURES_SYNC_INTERVAL_MINUTES,
        id="sync_fixtures",
        next_run_time=None,  # chạy theo interval, không chạy ngay khi vừa add (job ban đầu chạy lúc startup riêng)
    )
    scheduler.add_job(
        sync_standings_job,
        "interval",
        minutes=settings.STANDINGS_SYNC_INTERVAL_MINUTES,
        id="sync_standings",
    )
    scheduler.add_job(
        sync_teams_job,
        "interval",
        minutes=settings.TEAMS_SYNC_INTERVAL_MINUTES,
        id="sync_teams",
    )
    scheduler.add_job(
        sync_live_scores_job,
        "interval",
        seconds=settings.LIVE_SYNC_INTERVAL_SECONDS,
        id="sync_live_scores",
        next_run_time=None,
    )
    scheduler.start()
    logger.info(
        "Scheduler started: fixtures every %sm, standings every %sm, teams every %sm, "
        "live-score gate check every %ss",
        settings.FIXTURES_SYNC_INTERVAL_MINUTES,
        settings.STANDINGS_SYNC_INTERVAL_MINUTES,
        settings.TEAMS_SYNC_INTERVAL_MINUTES,
        settings.LIVE_SYNC_INTERVAL_SECONDS,
    )


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler stopped")
