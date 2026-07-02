"""
Provider gọi football-data.org v4.
Đã test đúng 3 endpoint:
  GET /v4/competitions/{code}/matches
  GET /v4/competitions/{code}/standings
  GET /v4/competitions/{code}/teams

Docs: https://docs.football-data.org/general/v4/
"""
import logging
from typing import Any

import httpx

from app.config import settings
from app.providers.base import BaseFootballProvider

logger = logging.getLogger(__name__)


class FootballDataOrgProvider(BaseFootballProvider):
    def __init__(self, api_key: str | None = None, base_url: str | None = None, timeout: float = 15.0):
        self.api_key = api_key or settings.FOOTBALL_DATA_API_KEY
        self.base_url = (base_url or settings.FOOTBALL_DATA_BASE_URL).rstrip("/")
        self.timeout = timeout

    def _headers(self) -> dict:
        return {"X-Auth-Token": self.api_key}

    def _get(self, path: str, params: dict | None = None) -> dict:
        url = f"{self.base_url}{path}"
        try:
            resp = httpx.get(url, headers=self._headers(), params=params or {}, timeout=self.timeout)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as exc:
            logger.error("football-data.org HTTP error %s for %s: %s", exc.response.status_code, url, exc.response.text)
            raise
        except httpx.RequestError as exc:
            logger.error("football-data.org request error for %s: %s", url, exc)
            raise

    def get_matches(self, competition_code: str, **filters: Any) -> dict:
        """
        filters hỗ trợ: dateFrom, dateTo, stage, status, matchday, group, season
        Response shape: {"matches": [...], "resultSet": {...}}
        """
        return self._get(f"/competitions/{competition_code}/matches", params=filters)

    def get_standings(self, competition_code: str, **filters: Any) -> dict:
        """
        filters hỗ trợ: matchday, season, date
        Response shape: {"standings": [{"stage", "type", "group", "table": [...]}], "competition": {...}, "season": {...}}
        """
        return self._get(f"/competitions/{competition_code}/standings", params=filters)

    def get_teams(self, competition_code: str, **filters: Any) -> dict:
        """
        filters hỗ trợ: season
        Response shape: {"teams": [...], "competition": {...}, "season": {...}}
        """
        return self._get(f"/competitions/{competition_code}/teams", params=filters)
