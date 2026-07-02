"""
Endpoint tiện ích để trigger sync data tay (chủ yếu dùng khi dev/test, không phải REST API
chính thức trong PRD). Cron thật sẽ chạy tự động qua app/jobs/scheduler.py.

  POST /sync/{competition_code}
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_provider
from app.core.database import get_db
from app.providers.football_data_org import FootballDataOrgProvider
from app.services.sync_service import SyncService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["sync"])


@router.post("/sync/{competition_code}")
def trigger_sync(
    competition_code: str,
    db: Session = Depends(get_db),
    provider: FootballDataOrgProvider = Depends(get_provider),
):
    """Sync teams -> matches -> standings cho 1 competition (vd: WC, PL, CL)."""
    service = SyncService(db, provider)
    try:
        tournament = service.sync_all(competition_code.upper())
    except Exception as exc:  # noqa: BLE001
        logger.exception("Sync failed for %s", competition_code)
        raise HTTPException(status_code=502, detail=f"Sync failed: {exc}") from exc

    return {
        "status": "ok",
        "tournament_id": tournament.id,
        "tournament_name": tournament.name,
        "team_count": len(tournament.teams),
        "match_count": len(tournament.matches),
    }
