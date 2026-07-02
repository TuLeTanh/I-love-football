"""
KnockoutService - Milestone 4.

Kiến trúc giống MatchDetailService (hybrid thật/mock):
  - Nếu DB đã có match với stage thuộc vòng loại trực tiếp (LAST_16, QUARTER_FINALS...) ->
    dùng data THẬT, ghép thành cây theo thứ tự KNOCKOUT_STAGE_ORDER.
  - Nếu chưa (giải còn đang đá vòng bảng) -> generate 1 bracket MOCK/dự đoán dựa trên số bảng
    hiện có ở Standings, đánh dấu is_projected=True để frontend biết đây là dự đoán, không phải
    fixture thật.

Lưu ý quan trọng (ghi rõ để không hiểu nhầm là logic bốc thăm chính thức):
  Cách ghép cặp "Winner Group A vs Runner-up Group B" ở đây là ghép TUẦN TỰ đơn giản
  (group[i] winner vs group[i+1] runner-up), KHÔNG phải sơ đồ bốc thăm chính thức của FIFA/UEFA
  (vốn có quy tắc phức tạp và thường chỉ công bố gần ngày thi đấu). Mục đích chỉ là cho người
  dùng hình dung trước cấu trúc bracket sẽ trông như thế nào.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Match, Standing, Tournament
from app.services.query_service import QueryService

# Thứ tự các vòng knockout, khớp với giá trị "stage" mà football-data.org trả về.
KNOCKOUT_STAGE_ORDER = [
    "LAST_32",
    "LAST_16",
    "QUARTER_FINALS",
    "SEMI_FINALS",
    "THIRD_PLACE",
    "FINAL",
]

STAGE_LABELS = {
    "LAST_32": "Round of 32",
    "LAST_16": "Round of 16",
    "QUARTER_FINALS": "Quarter-Finals",
    "SEMI_FINALS": "Semi-Finals",
    "THIRD_PLACE": "3rd Place Play-off",
    "FINAL": "Final",
}

# Vòng "chính" của cây nhị phân (không tính THIRD_PLACE, vì đó là trận phụ song song với FINAL,
# không phải node cha/con trong cây thắng-thua).
_BINARY_STAGES = [s for s in KNOCKOUT_STAGE_ORDER if s != "THIRD_PLACE"]


class KnockoutService:
    def __init__(self, db: Session):
        self.db = db
        self.qs = QueryService(db)

    def get_bracket(self, tournament_id: int) -> dict | None:
        tournament = self.qs.get_tournament(tournament_id)
        if tournament is None:
            return None

        real_rounds = self._build_real_rounds(tournament_id)
        if real_rounds:
            return {"tournament_id": tournament_id, "is_projected": False, "rounds": real_rounds}

        mock_rounds = self._build_mock_rounds(tournament)
        return {"tournament_id": tournament_id, "is_projected": True, "rounds": mock_rounds}

    # ------------------------------------------------------------------ #
    # Real bracket (data thật từ DB)
    # ------------------------------------------------------------------ #
    def _build_real_rounds(self, tournament_id: int) -> list[dict]:
        stmt = (
            select(Match)
            .options(joinedload(Match.home_team), joinedload(Match.away_team))
            .where(Match.tournament_id == tournament_id, Match.stage.in_(KNOCKOUT_STAGE_ORDER))
        )
        matches = list(self.db.scalars(stmt))
        if not matches:
            return []

        by_stage: dict[str, list[Match]] = {}
        for m in matches:
            by_stage.setdefault(m.stage, []).append(m)

        rounds: list[dict] = []
        for stage in KNOCKOUT_STAGE_ORDER:
            stage_matches = by_stage.get(stage)
            if not stage_matches:
                continue
            # Sort theo kickoff làm heuristic cho thứ tự trái->phải của bracket (provider thường
            # trả matches của 1 stage theo đúng thứ tự lịch thi đấu, khá khớp với thứ tự bracket).
            stage_matches.sort(key=lambda m: m.kickoff)
            rounds.append({"stage": stage, "label": STAGE_LABELS[stage], "matches": stage_matches, "slots": []})

        return rounds

    # ------------------------------------------------------------------ #
    # Mock bracket (dự đoán, dựa trên standings groups hiện có)
    # ------------------------------------------------------------------ #
    def _build_mock_rounds(self, tournament: Tournament) -> list[dict]:
        stmt = select(Standing.group).where(
            Standing.tournament_id == tournament.id, Standing.group.is_not(None)
        ).distinct()
        groups = sorted({g for g in self.db.scalars(stmt) if g})

        if len(groups) < 2:
            # Chưa đủ data (giải chưa có standings theo bảng) -> không đủ cơ sở để mock gì cả.
            return []

        # Ghép tuần tự: group[0] vs group[1], group[2] vs group[3]...
        # Nếu số bảng lẻ, bảng cuối cùng được ghép vòng lại với bảng đầu.
        first_round_slots: list[tuple[str, str]] = []
        for i in range(0, len(groups), 2):
            a = groups[i]
            b = groups[i + 1] if i + 1 < len(groups) else groups[0]
            if a == b:
                continue
            first_round_slots.append((f"Winner {a}", f"Runner-up {b}"))
            first_round_slots.append((f"Winner {b}", f"Runner-up {a}"))

        if not first_round_slots:
            return []

        stage_sequence = _stage_sequence_for_first_round(len(first_round_slots))

        rounds: list[dict] = []
        # Vòng đầu: label thật (Winner Group A / Runner-up Group B...)
        first_stage = stage_sequence[0]
        rounds.append({
            "stage": first_stage,
            "label": STAGE_LABELS[first_stage],
            "matches": [],
            "slots": [{"home_label": h, "away_label": a} for h, a in first_round_slots],
        })

        # Các vòng sau: chưa biết đội nào -> "TBD"
        remaining = len(first_round_slots) // 2
        for stage in stage_sequence[1:]:
            rounds.append({
                "stage": stage,
                "label": STAGE_LABELS[stage],
                "matches": [],
                "slots": [{"home_label": "TBD", "away_label": "TBD"} for _ in range(remaining)],
            })
            remaining = max(1, remaining // 2)

        return rounds


def _stage_sequence_for_first_round(first_round_match_count: int) -> list[str]:
    """VD: 8 trận vòng đầu (16 đội) -> ['LAST_16', 'QUARTER_FINALS', 'SEMI_FINALS', 'FINAL']."""
    teams = first_round_match_count * 2
    sizes_to_stage = {32: "LAST_32", 16: "LAST_16", 8: "QUARTER_FINALS", 4: "SEMI_FINALS", 2: "FINAL"}

    sequence: list[str] = []
    while teams >= 2:
        stage = sizes_to_stage.get(teams)
        if stage is None:
            # Số đội không khớp lũy thừa của 2 chuẩn (vd số bảng lẻ) -> vẫn cố map về vòng gần nhất
            # hợp lý thay vì crash.
            stage = "QUARTER_FINALS" if teams > 4 else "SEMI_FINALS"
            if stage in sequence:
                break
        sequence.append(stage)
        teams //= 2

    if not sequence or sequence[-1] != "FINAL":
        sequence.append("FINAL")

    # Loại trùng lặp liên tiếp (phòng edge case số bảng nhỏ/lẻ) mà vẫn giữ thứ tự.
    deduped: list[str] = []
    for s in sequence:
        if not deduped or deduped[-1] != s:
            deduped.append(s)
    return deduped
