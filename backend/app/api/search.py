"""
Endpoint:
  GET /search?q=

Milestone 5: search đội (DB, mọi tournament) + cầu thủ (data thật WC 2026 qua
squads_loader). Không có player profile trong PRD -> frontend click cầu thủ mở Google
Search tab mới, giống hành vi ở Match Detail / Lineups (đúng yêu cầu gốc).
Đây là search GLOBAL (không giới hạn theo 1 tournament) vì SearchBar nằm ở Header,
hiển thị trên mọi trang.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Team
from app.providers import squads_loader
from app.schemas.common import PlayerSearchOut, SearchResultsOut, TeamSearchOut

router = APIRouter(tags=["search"])

_MIN_QUERY_LEN = 2
_MAX_RESULTS = 8


@router.get("/search", response_model=SearchResultsOut)
def search(q: str = Query(default=""), db: Session = Depends(get_db)):
    query = q.strip()
    if len(query) < _MIN_QUERY_LEN:
        return SearchResultsOut(teams=[], players=[])

    team_rows = db.scalars(
        select(Team).where(Team.name.ilike(f"%{query}%")).limit(_MAX_RESULTS * 2)
    ).all()

    seen_names: set[str] = set()
    teams: list[TeamSearchOut] = []
    for t in team_rows:
        if t.name in seen_names:  # 1 đội có thể lặp qua nhiều tournament trong DB
            continue
        seen_names.add(t.name)
        teams.append(TeamSearchOut(
            name=t.name, short_name=t.short_name, crest=t.crest, tournament_id=t.tournament_id,
        ))
        if len(teams) >= _MAX_RESULTS:
            break

    players = [
        PlayerSearchOut(**p) for p in squads_loader.search_players(query, limit=_MAX_RESULTS)
    ]

    return SearchResultsOut(teams=teams, players=players)
