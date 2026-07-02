"""
Endpoint:
  GET /knockout/{tournament_id}

Trả về cây bracket knockout. Nếu giải chưa vào vòng loại trực tiếp (chưa có match với stage
LAST_16/QUARTER_FINALS/...), trả về bracket MOCK/dự đoán (is_projected=True) dựa trên số bảng
hiện có ở Standings - xem KnockoutService để biết chi tiết cách ghép cặp.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.common import KnockoutBracketOut
from app.services.knockout_service import KnockoutService

router = APIRouter(tags=["knockout"])


@router.get("/knockout/{tournament_id}", response_model=KnockoutBracketOut)
def get_knockout_bracket(tournament_id: int, db: Session = Depends(get_db)):
    bracket = KnockoutService(db).get_bracket(tournament_id)
    if bracket is None:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return bracket
