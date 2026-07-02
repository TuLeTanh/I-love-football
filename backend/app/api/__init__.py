"""
Router tổng - gộp tất cả router con lại để main.py include 1 lần.
"""
from fastapi import APIRouter

from app.api import knockout, matches, standings, sync, tournaments

api_router = APIRouter()
api_router.include_router(tournaments.router)
api_router.include_router(matches.router)
api_router.include_router(standings.router)
api_router.include_router(knockout.router)
api_router.include_router(sync.router)
