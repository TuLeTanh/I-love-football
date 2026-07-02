"""
Load real World Cup 2026 squad data (world_cup_2026_all_squads.json) và cung cấp
lookup theo tên đội trả về từ football-data.org.

Đặt file world_cup_2026_all_squads.json vào app/data/wc_squads.json
(hoặc sửa _SQUADS_PATH bên dưới).

Vấn đề cốt lõi: tên đội football-data.org trả về (match.homeTeam.name) không phải
lúc nào cũng khớp 100% với key trong JSON (JSON lấy theo tên tiếng Anh thông dụng
kiểu Wikipedia). Ví dụ đã biết trước:
  - "IR Iran"        (football-data.org) -> "Iran"          (JSON)
  - "Korea Republic"  (football-data.org) -> "South Korea"   (JSON)
  - "Côte d'Ivoire"   (football-data.org) -> "Ivory Coast"   (JSON)
  - "USA"             (football-data.org) -> "United States" (JSON)
  - "Congo DR"         (football-data.org) -> "DR Congo"      (JSON)
  - "Czechia"          (football-data.org) -> "Czech Republic"(JSON)

QUAN TRỌNG: danh sách alias trên là suy đoán dựa theo convention thường thấy của
football-data.org, CHƯA được verify với response WC 2026 thật. Sau khi có access
thật tới /competitions/WC/teams, chạy check_team_name_coverage() bên dưới để tìm
tên nào chưa map được rồi bổ sung vào _ALIASES.
"""
import json
import unicodedata
from functools import lru_cache
from pathlib import Path

_SQUADS_PATH = Path(__file__).resolve().parent.parent / "data" / "wc_squads.json"

_ALIASES: dict[str, str] = {
    "ir iran": "iran",
    "korea republic": "south korea",
    "cote d ivoire": "ivory coast",
    "usa": "united states",
    "congo dr": "dr congo",
    "czechia": "czech republic",
    "bosnia-herzegovina": "bosnia and herzegovina",
    "cape verde islands": "cape verde",
}

_POSITION_MAP = {"GK": "GK", "DF": "DEF", "MF": "MID", "FWD": "FWD"}


def _norm(name: str) -> str:
    """Bỏ dấu, lowercase, trim — để so sánh tên đội không nhạy dấu/case."""
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return " ".join(name.lower().split())


@lru_cache
def _load_raw() -> dict[str, list[dict]]:
    with open(_SQUADS_PATH, encoding="utf-8") as f:
        return json.load(f)


@lru_cache
def _load_normalized() -> dict[str, list[dict]]:
    return {_norm(k): v for k, v in _load_raw().items()}


def get_squad(team_name: str) -> list[dict] | None:
    """
    Trả về list 26 cầu thủ thật của đội, mỗi cầu thủ:
      {"number": int, "name": str, "position": "GK"|"DEF"|"MID"|"FWD", "link_to_player": str}
    None nếu không tìm thấy đội (không nằm trong WC 2026, ví dụ giao hữu/vòng loại khác).
    """
    squads = _load_normalized()
    key = _norm(team_name)
    key = _ALIASES.get(key, key)
    raw = squads.get(key)
    if raw is None:
        return None
    return [
        {
            "number": p["number"],
            "name": p["name"],
            "position": _POSITION_MAP.get(p["position"], "MID"),
            "link_to_player": p.get("link_to_player"),
        }
        for p in raw
    ]


def search_players(query: str, limit: int = 8) -> list[dict]:
    """
    Milestone 5: search cầu thủ theo tên (substring, không phân biệt hoa/thường/dấu)
    trên toàn bộ data thật World Cup 2026, không giới hạn theo tournament — dùng cho
    ô search global ở Header.
    Trả về [{name, team, position}], team là tên hiển thị trong wc_squads.json (tiếng Anh).
    """
    key = _norm(query)
    if not key:
        return []

    results: list[dict] = []
    for team_name, raw_players in _load_raw().items():
        for p in raw_players:
            if key in _norm(p["name"]):
                results.append({
                    "name": p["name"],
                    "team": team_name,
                    "position": _POSITION_MAP.get(p["position"], "MID"),
                })
                if len(results) >= limit:
                    return results
    return results


def check_team_name_coverage(team_names: list[str]) -> list[str]:
    """
    Chạy thử với list tên đội thật lấy từ football-data.org
    (vd từ /competitions/WC/teams) để tìm tên chưa map được vào JSON.
    Trả về list tên KHÔNG match được — cần bổ sung vào _ALIASES.
    """
    return [name for name in team_names if get_squad(name) is None]
