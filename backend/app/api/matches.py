"""
Endpoints:
  GET /matches/live?tournament_id=
  GET /matches/upcoming?tournament_id=
  GET /matches/finished?tournament_id=
  GET /match/{id}
  GET /match/{id}/events     ← Milestone 3 (mock)
  GET /match/{id}/stats      ← Milestone 3 (mock)
  GET /match/{id}/lineups    ← Milestone 3 (mock)
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import (
    MatchEventOut,
    MatchLineupsOut,
    MatchOut,
    MatchStatsOut,
)
from app.services.match_detail_service import MatchDetailService
from app.services.query_service import QueryService

router = APIRouter(tags=["matches"])


# ──────────────────────────────────────────────────────────────────────────────
# Existing endpoints (Milestone 1/2)
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/matches/live", response_model=list[MatchOut])
def list_live_matches(tournament_id: int | None = Query(default=None), db: Session = Depends(get_db)):
    return QueryService(db).list_matches_live(tournament_id)


@router.get("/matches/upcoming", response_model=list[MatchOut])
def list_upcoming_matches(tournament_id: int | None = Query(default=None), db: Session = Depends(get_db)):
    return QueryService(db).list_matches_upcoming(tournament_id)


@router.get("/matches/finished", response_model=list[MatchOut])
def list_finished_matches(tournament_id: int | None = Query(default=None), db: Session = Depends(get_db)):
    return QueryService(db).list_matches_finished(tournament_id)


@router.get("/match/{match_id}", response_model=MatchOut)
def get_match(match_id: int, db: Session = Depends(get_db)):
    match = QueryService(db).get_match(match_id)
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    return match


# ──────────────────────────────────────────────────────────────────────────────
# Milestone 3: Match detail sub-resources
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/match/{match_id}/events", response_model=list[MatchEventOut])
def get_match_events(match_id: int, db: Session = Depends(get_db)):
    """Timeline events (goals, cards, subs) — mock deterministc data."""
    service = MatchDetailService(db)
    events = service.get_events(match_id)
    if events is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return events


@router.get("/match/{match_id}/stats", response_model=MatchStatsOut | None)
def get_match_stats(match_id: int, db: Session = Depends(get_db)):
    """Match statistics — mock deterministc data. Returns null for SCHEDULED matches."""
    service = MatchDetailService(db)
    stats = service.get_stats(match_id)
    if stats is None and not QueryService(db).get_match(match_id):
        raise HTTPException(status_code=404, detail="Match not found")
    return stats


@router.get("/match/{match_id}/lineups", response_model=MatchLineupsOut)
def get_match_lineups(match_id: int, db: Session = Depends(get_db)):
    """Lineups (formation, starting 11, bench, coach) — mock deterministc data."""
    service = MatchDetailService(db)
    lineups = service.get_lineups(match_id)
    if lineups is None:
        raise HTTPException(status_code=404, detail="Match not found")
    return lineups
