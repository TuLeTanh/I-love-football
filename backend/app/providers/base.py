"""
Interface base cho mọi data provider.
Mục tiêu (theo PRD): sau này đổi từ football-data.org sang API-Football/Sportmonks
chỉ cần viết 1 class mới implement đúng interface này, không phải sửa service/model/frontend.
"""
from abc import ABC, abstractmethod
from typing import Any


class BaseFootballProvider(ABC):
    """Mọi provider phải trả về raw JSON (dict) đúng 3 nhóm dữ liệu: matches, standings, teams.
    Việc convert raw JSON -> format chuẩn DB là việc của Normalizer, KHÔNG phải của Provider.
    """

    @abstractmethod
    def get_matches(self, competition_code: str, **filters: Any) -> dict:
        """Trả về raw response chứa danh sách matches của 1 competition."""
        raise NotImplementedError

    @abstractmethod
    def get_standings(self, competition_code: str, **filters: Any) -> dict:
        """Trả về raw response chứa bảng xếp hạng của 1 competition."""
        raise NotImplementedError

    @abstractmethod
    def get_teams(self, competition_code: str, **filters: Any) -> dict:
        """Trả về raw response chứa danh sách team tham gia 1 competition."""
        raise NotImplementedError
