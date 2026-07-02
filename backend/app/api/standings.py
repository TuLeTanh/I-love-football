"""
Endpoint:
  GET /standing/{tournament}

`{tournament}` nhận tournament_id (int). Trả về list các group, mỗi group có rows đã sort theo position.
Frontend (GroupTabs + StandingsTable) sẽ map trực tiếp từ response này.
"""
from collections import OrderedDict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import StandingGroupOut, StandingRowOut
from app.services.query_service import QueryService

router = APIRouter(tags=["standings"])


@router.get("/standing/{tournament_id}", response_model=list[StandingGroupOut])
def get_standings(tournament_id: int, db: Session = Depends(get_db)):
    service = QueryService(db)
    tournament = service.get_tournament(tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    rows = service.list_standings(tournament_id)

    grouped: "OrderedDict[tuple, list]" = OrderedDict()
    for row in rows:
        key = (row.stage, row.group)
        grouped.setdefault(key, []).append(row)

    return [
        StandingGroupOut(
            stage=stage,
            group=group,
            rows=[StandingRowOut.model_validate(r) for r in group_rows],
        )
        for (stage, group), group_rows in grouped.items()
    ]
