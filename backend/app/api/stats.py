"""
Endpoint:
  GET /stats/{tournament}

Milestone 5: top scorer / top assist / clean sheet / cards — tổng hợp từ mock Match
Events (deterministic, seed = match.id). Xem app/services/stats_service.py.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import TournamentStatsOut
from app.services.query_service import QueryService
from app.services.stats_service import StatsService

router = APIRouter(tags=["stats"])


@router.get("/stats/{tournament_id}", response_model=TournamentStatsOut)
def get_tournament_stats(tournament_id: int, db: Session = Depends(get_db)):
    tournament = QueryService(db).get_tournament(tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return StatsService(db).get_tournament_stats(tournament_id)
