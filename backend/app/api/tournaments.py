"""
Endpoints:
  GET /tournaments
  GET /tournament/{id}
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import TournamentDetailOut, TournamentOut
from app.services.query_service import QueryService

router = APIRouter(tags=["tournaments"])


@router.get("/tournaments", response_model=list[TournamentOut])
def list_tournaments(db: Session = Depends(get_db)):
    service = QueryService(db)
    return service.list_tournaments()


@router.get("/tournament/{tournament_id}", response_model=TournamentDetailOut)
def get_tournament(tournament_id: int, db: Session = Depends(get_db)):
    service = QueryService(db)
    tournament = service.get_tournament(tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    return TournamentDetailOut(
        **TournamentOut.model_validate(tournament).model_dump(),
        team_count=len(tournament.teams),
        match_count=len(tournament.matches),
    )
