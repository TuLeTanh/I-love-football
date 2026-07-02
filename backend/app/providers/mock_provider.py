"""
Mock Provider - sinh data giả cho Match Events, Stats, Lineups.

Thiết kế:
  - Deterministic: seed = match.id → cùng match luôn ra cùng data
  - Realistic: events phù hợp với score thực (bao nhiêu goal thì bấy nhiêu goal event)
  - Gắn tên đội thật từ DB (home_team, away_team)
  - Cầu thủ: ưu tiên dùng squad thật (world_cup_2026_all_squads.json qua squads_loader) —
    số áo, tên, link_to_player đều là thật. Nếu không tìm thấy đội trong data thật
    (vd match ngoài WC 2026, hoặc tên đội chưa map được), fallback về tên random như cũ
    để không crash.
  - Coach: KHÔNG có trong data thật → vẫn dùng random name, đánh dấu rõ là mock.
  - Không cần API key, không cần DB write

Dùng qua MatchDetailService, không dùng trực tiếp.
"""
import random
from typing import Optional

from app.providers import squads_loader

# ──────────────────────────────────────────────────────────────────────────────
# Player name pools theo region/style
# ──────────────────────────────────────────────────────────────────────────────

_GENERIC_FIRST = [
    "Mateo", "Lucas", "Carlos", "Diego", "Marco", "Rafael", "Luca", "Kai",
    "Noah", "Leon", "Felix", "Sven", "Ivan", "Omar", "Ahmed", "Yusuf",
    "Hiroshi", "Kenji", "Min", "Ji", "Andres", "Pedro", "Bruno", "Thiago",
    "Pierre", "Antoine", "Kylian", "Theo", "Adrien", "Ousmane", "Riyad",
    "Sadio", "Karim", "Hakim", "Sofyan", "Ben", "Harry", "Jack", "Marcus",
    "Phil", "Bukayo", "Jude", "Trent", "Jordan", "Mason", "Declan",
]

_GENERIC_LAST = [
    "Silva", "Santos", "Costa", "Ferreira", "Oliveira", "Rodrigues",
    "Müller", "Schmidt", "Weber", "Wagner", "Koch", "Fischer",
    "Dupont", "Martin", "Bernard", "Thomas", "Petit", "Girard",
    "García", "Martínez", "López", "Sánchez", "González", "Pérez",
    "Smith", "Jones", "Williams", "Brown", "Taylor", "Davies",
    "Traoré", "Diallo", "Coulibaly", "Konaté", "Touré", "Camara",
    "Kim", "Lee", "Park", "Choi", "Jung", "Yoon",
    "Al-Hassan", "Al-Rashid", "Khalid", "Mansour", "Nasser",
    "Rossi", "Ferrari", "Esposito", "Romano", "Conti", "Greco",
]

_FORMATIONS = ["4-3-3", "4-4-2", "4-2-3-1", "3-5-2", "4-5-1", "3-4-3", "5-3-2"]


def _rng(match_id: int, salt: int = 0) -> random.Random:
    """Tạo Random instance với seed xác định."""
    return random.Random(match_id * 1000 + salt)


def _random_name(rng: random.Random) -> str:
    first = rng.choice(_GENERIC_FIRST)
    last = rng.choice(_GENERIC_LAST)
    return f"{first} {last}"


def _random_formation(rng: random.Random) -> str:
    return rng.choice(_FORMATIONS)


def _parse_formation(formation: str) -> list[int]:
    """'4-3-3' → [4, 3, 3]"""
    try:
        return [int(x) for x in formation.split("-")]
    except Exception:
        return [4, 3, 3]


# ──────────────────────────────────────────────────────────────────────────────
# Lineup generation
# ──────────────────────────────────────────────────────────────────────────────

def _generate_squad_fallback(rng: random.Random) -> list[dict]:
    """Fallback cũ: 18 cầu thủ tên random, dùng khi không tìm thấy đội trong data thật."""
    names = [_random_name(rng) for _ in range(18)]
    positions = ["GK"] + ["DEF"] * 4 + ["MID"] * 3 + ["FWD"] * 3
    squad = []
    for i, (name, pos) in enumerate(zip(names, positions)):
        squad.append({
            "number": i + 1,
            "name": name,
            "position": pos,
            "link_to_player": None,
            "is_starter": i < 11,
        })
    bench_positions = ["GK", "DEF", "DEF", "MID", "MID", "FWD", "FWD"]
    for i, name in enumerate(names[11:], start=11):
        squad.append({
            "number": i + 12,
            "name": name,
            "position": bench_positions[i - 11] if i - 11 < len(bench_positions) else "MID",
            "link_to_player": None,
            "is_starter": False,
        })
    return squad


def _pick_n(rng: random.Random, pool: list[dict], n: int, used_numbers: set[int],
            fallback_pools: list[list[dict]]) -> list[dict]:
    """Chọn n cầu thủ chưa dùng từ pool; nếu thiếu thì mượn từ fallback_pools."""
    avail = [p for p in pool if p["number"] not in used_numbers]
    rng.shuffle(avail)
    chosen = avail[:n]
    used_numbers.update(p["number"] for p in chosen)

    if len(chosen) < n:
        extra_pool = [p for fp in fallback_pools for p in fp if p["number"] not in used_numbers]
        rng.shuffle(extra_pool)
        need = n - len(chosen)
        extra = extra_pool[:need]
        chosen += extra
        used_numbers.update(p["number"] for p in extra)

    return chosen


def generate_squad(rng: random.Random, team_name: str, formation: str = "4-3-3") -> list[dict]:
    """
    Sinh 18-player squad (11 starters + 7 dự bị) từ data thật (squads_loader) khi có,
    fallback về tên random khi không tìm thấy đội.

    Thứ tự starters trả về PHẢI là: GK, rồi DEF, rồi MID (gộp mọi hàng giữa), rồi FWD —
    vì frontend (MatchLineupsTab) tiêu thụ mảng này tuần tự theo formation, không dựa
    vào field "position" để định vị trên sân.
    """
    real_squad = squads_loader.get_squad(team_name)
    if real_squad is None:
        return _generate_squad_fallback(rng)

    lines = _parse_formation(formation)  # vd "4-3-3" -> [4, 3, 3]
    n_def = lines[0]
    n_fwd = lines[-1]
    n_mid = sum(lines[1:-1]) if len(lines) > 2 else (lines[1] if len(lines) == 2 else 0)

    pools = {"GK": [], "DEF": [], "MID": [], "FWD": []}
    for p in real_squad:
        pools[p["position"]].append(p)

    used: set[int] = set()

    gk_candidates = list(pools["GK"]) or list(real_squad)
    rng.shuffle(gk_candidates)
    gk = gk_candidates[0]
    used.add(gk["number"])

    defs = _pick_n(rng, pools["DEF"], n_def, used, [pools["MID"], pools["FWD"]])
    fwds = _pick_n(rng, pools["FWD"], n_fwd, used, [pools["MID"], pools["DEF"]])
    mids = _pick_n(rng, pools["MID"], n_mid, used, [pools["DEF"], pools["FWD"]])

    starters = [gk, *defs, *mids, *fwds]

    bench_candidates = [p for p in real_squad if p["number"] not in used]
    rng.shuffle(bench_candidates)
    bench = bench_candidates[:7]

    squad = [{**p, "is_starter": True} for p in starters]
    squad += [{**p, "is_starter": False} for p in bench]
    return squad


def generate_lineups(match_id: int, home_team_name: str, away_team_name: str,
                     home_score: Optional[int], away_score: Optional[int]) -> dict:
    """Generate lineups cho cả 2 đội."""
    rng_home = _rng(match_id, salt=1)
    rng_away = _rng(match_id, salt=2)

    home_formation = _random_formation(rng_home)
    away_formation = _random_formation(rng_away)

    # Coach: world_cup_2026_all_squads.json không có HLV -> vẫn mock tạm.
    # TODO tech-debt: thay bằng nguồn dữ liệu HLV thật nếu có.
    home_coach = _random_name(rng_home)
    away_coach = _random_name(rng_away)

    home_squad = generate_squad(rng_home, home_team_name, home_formation)
    away_squad = generate_squad(rng_away, away_team_name, away_formation)

    return {
        "home": {
            "team_name": home_team_name,
            "formation": home_formation,
            "coach": home_coach,
            "players": home_squad,
        },
        "away": {
            "team_name": away_team_name,
            "formation": away_formation,
            "coach": away_coach,
            "players": away_squad,
        },
    }


# ──────────────────────────────────────────────────────────────────────────────
# Stats generation
# ──────────────────────────────────────────────────────────────────────────────

def generate_stats(match_id: int, home_score: Optional[int], away_score: Optional[int],
                   status: str) -> Optional[dict]:
    """Generate match stats. Returns None cho SCHEDULED matches."""
    if status == "SCHEDULED":
        return None

    rng = _rng(match_id, salt=3)

    # Possession: nếu team thắng thường có possession cao hơn, nhưng không cứng nhắc
    h_score = home_score or 0
    a_score = away_score or 0
    total_goals = h_score + a_score

    base_poss = rng.randint(42, 68)
    h_poss = base_poss
    a_poss = 100 - h_poss

    # Shots: proportional to goals + random
    h_shots = max(h_score * 3 + rng.randint(2, 8), rng.randint(4, 15))
    a_shots = max(a_score * 3 + rng.randint(2, 8), rng.randint(4, 15))
    h_shots_on = max(h_score + rng.randint(1, 4), 1)
    a_shots_on = max(a_score + rng.randint(1, 4), 1)

    h_corners = rng.randint(2, 10)
    a_corners = rng.randint(2, 10)
    h_fouls = rng.randint(8, 20)
    a_fouls = rng.randint(8, 20)
    h_yellow = rng.randint(0, 4)
    a_yellow = rng.randint(0, 4)
    h_red = rng.randint(0, 1) if rng.random() < 0.15 else 0
    a_red = rng.randint(0, 1) if rng.random() < 0.15 else 0
    h_offside = rng.randint(0, 5)
    a_offside = rng.randint(0, 5)

    # xG proportional to shots on target
    h_xg = round(h_shots_on * rng.uniform(0.18, 0.32), 2)
    a_xg = round(a_shots_on * rng.uniform(0.18, 0.32), 2)

    return {
        "possession_home": h_poss,
        "possession_away": a_poss,
        "shots_home": h_shots,
        "shots_away": a_shots,
        "shots_on_target_home": h_shots_on,
        "shots_on_target_away": a_shots_on,
        "corners_home": h_corners,
        "corners_away": a_corners,
        "fouls_home": h_fouls,
        "fouls_away": a_fouls,
        "yellow_cards_home": h_yellow,
        "yellow_cards_away": a_yellow,
        "red_cards_home": h_red,
        "red_cards_away": a_red,
        "offsides_home": h_offside,
        "offsides_away": a_offside,
        "xg_home": h_xg,
        "xg_away": a_xg,
    }


# ──────────────────────────────────────────────────────────────────────────────
# Events (Timeline) generation
# ──────────────────────────────────────────────────────────────────────────────

def _random_minutes(rng: random.Random, n: int, max_min: int) -> list[int]:
    """Chọn n phút ngẫu nhiên trong khoảng [1, max_min], không trùng."""
    pool = list(range(1, max_min + 1))
    if n >= len(pool):
        return sorted(pool[:n])
    return sorted(rng.sample(pool, n))


def generate_events(match_id: int, home_team_name: str, away_team_name: str,
                    home_score: Optional[int], away_score: Optional[int],
                    status: str, minute: Optional[int],
                    home_squad: list[dict], away_squad: list[dict]) -> list[dict]:
    """Generate timeline events. Trả về list sắp xếp theo phút tăng dần."""
    if status == "SCHEDULED":
        return []

    rng = _rng(match_id, salt=4)
    events = []

    # Max minute dựa vào status
    if status == "FINISHED":
        max_min = 95
    elif status in ("LIVE", "HALFTIME"):
        max_min = max(minute or 45, 1)
    else:
        max_min = 90

    h_score = home_score or 0
    a_score = away_score or 0

    # Starters cho mỗi đội
    home_starters = [p for p in home_squad if p["is_starter"]]
    away_starters = [p for p in away_squad if p["is_starter"]]
    home_bench = [p for p in home_squad if not p["is_starter"]]
    away_bench = [p for p in away_squad if not p["is_starter"]]

    # Goals - home
    home_goal_mins = _random_minutes(rng, h_score, max_min)
    for m in home_goal_mins:
        scorer = rng.choice(home_starters)
        assist = rng.choice([p for p in home_starters if p != scorer]) if rng.random() < 0.7 else None
        events.append({
            "minute": m,
            "type": "GOAL",
            "team": "home",
            "player": scorer["name"],
            "assist": assist["name"] if assist else None,
            "detail": "Normal Goal",
        })

    # Goals - away
    away_goal_mins = _random_minutes(rng, a_score, max_min)
    for m in away_goal_mins:
        scorer = rng.choice(away_starters)
        assist = rng.choice([p for p in away_starters if p != scorer]) if rng.random() < 0.7 else None
        events.append({
            "minute": m,
            "type": "GOAL",
            "team": "away",
            "player": scorer["name"],
            "assist": assist["name"] if assist else None,
            "detail": "Normal Goal",
        })

    # Yellow cards
    n_home_yellow = rng.randint(0, 3)
    n_away_yellow = rng.randint(0, 3)
    for m in _random_minutes(rng, n_home_yellow, max_min):
        player = rng.choice(home_starters)
        events.append({"minute": m, "type": "YELLOW_CARD", "team": "home",
                        "player": player["name"], "assist": None, "detail": "Foul"})
    for m in _random_minutes(rng, n_away_yellow, max_min):
        player = rng.choice(away_starters)
        events.append({"minute": m, "type": "YELLOW_CARD", "team": "away",
                        "player": player["name"], "assist": None, "detail": "Foul"})

    # Red card (rare)
    if rng.random() < 0.12 and max_min > 30:
        m = rng.randint(30, max_min)
        team = rng.choice(["home", "away"])
        starters = home_starters if team == "home" else away_starters
        player = rng.choice(starters)
        events.append({"minute": m, "type": "RED_CARD", "team": team,
                        "player": player["name"], "assist": None, "detail": "Violent Conduct"})

    # Substitutions - typically in second half
    sub_start = min(46, max_min)
    if max_min > sub_start:
        for team, starters, bench in [("home", home_starters, home_bench),
                                       ("away", away_starters, away_bench)]:
            n_subs = rng.randint(2, 3) if max_min > 60 else rng.randint(0, 1)
            sub_mins = _random_minutes(rng, n_subs, max_min) if n_subs > 0 else []
            used_on = []
            used_off = []
            for m in sub_mins:
                if m < sub_start:
                    continue
                # player on từ bench, player off từ starters
                avail_bench = [p for p in bench if p not in used_on]
                avail_starters = [p for p in starters if p not in used_off]
                if not avail_bench or not avail_starters:
                    break
                p_on = rng.choice(avail_bench)
                p_off = rng.choice(avail_starters)
                used_on.append(p_on)
                used_off.append(p_off)
                events.append({
                    "minute": m,
                    "type": "SUBSTITUTION",
                    "team": team,
                    "player": p_on["name"],   # player vào
                    "assist": p_off["name"],  # player ra (dùng field assist để tái sử dụng)
                    "detail": "Tactical",
                })

    events.sort(key=lambda e: e["minute"])
    return events
