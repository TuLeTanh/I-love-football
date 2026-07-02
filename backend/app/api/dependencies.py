"""
Shared dependencies cho các router.
"""
from fastapi import HTTPException

from app.providers.football_data_org import FootballDataOrgProvider

_provider_instance = FootballDataOrgProvider()


def get_provider() -> FootballDataOrgProvider:
    return _provider_instance


def tournament_or_404(query_service, tournament_id: int):
    tournament = query_service.get_tournament(tournament_id)
    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return tournament
