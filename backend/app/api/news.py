"""
Endpoint:
  GET /news/{tournament}

Milestone 5: tin tức qua RSS (không tự viết bài, không scrape — đúng PRD).
Xem app/providers/news_rss.py + app/services/news_service.py để biết nguồn/cache.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import NewsItemOut
from app.services.news_service import NewsService
from app.services.query_service import QueryService

router = APIRouter(tags=["news"])


@router.get("/news/{tournament_id}", response_model=list[NewsItemOut])
def get_news(tournament_id: int, db: Session = Depends(get_db)):
    tournament = QueryService(db).get_tournament(tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return NewsService().get_news(tournament)
