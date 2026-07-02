# Football Hub — Backend (Milestone 1)

Backend FastAPI + PostgreSQL + SQLAlchemy, lấy data thật từ football-data.org, expose REST API
cho frontend (Overview + Standings ở Milestone 2).

## Cấu trúc

```
app/
├── main.py              # FastAPI app, CORS, lifespan (tạo bảng + seed lần đầu + start cron)
├── config.py            # Settings (đọc .env) + COMPETITION_CONFIG (map code -> tên/slug)
├── core/
│   └── database.py      # SQLAlchemy engine, SessionLocal, Base, get_db dependency
├── models/               # Tournament, Team, Match, Standing
├── schemas/               # Pydantic response schemas (common.py)
├── providers/
│   ├── base.py           # Interface chung — đổi sang API-Football/Sportmonks chỉ cần viết class mới
│   └── football_data_org.py
├── normalizers/
│   └── football_data_org.py   # convert raw JSON -> dict khớp model DB (utcDate->kickoff, fullTime->score...)
├── services/
│   ├── sync_service.py   # Gọi provider -> normalize -> upsert DB
│   └── query_service.py  # Query DB phục vụ REST endpoints
├── api/                   # Router: tournaments, matches, standings, knockout, sync, news, stats, search
└── jobs/
    └── scheduler.py       # Cron đơn giản (APScheduler) fetch lại data mỗi vài phút
```

## Setup

```bash
cd backend
python -m venv venv && source venv/bin/activate   # hoặc venv\Scripts\activate trên Windows
pip install -r requirements.txt

cp .env.example .env
# Sửa .env: điền FOOTBALL_DATA_API_KEY (đăng ký free tại https://www.football-data.org/client/register)
# và DATABASE_URL nếu DB không chạy ở localhost:5432
```

Tạo database Postgres trống (nếu chưa có):

```bash
createdb football_hub
```

## Chạy

```bash
uvicorn app.main:app --reload
```

Khi start app sẽ:
1. Tự tạo bảng (`Base.metadata.create_all`) nếu chưa có.
2. Nếu đã set `FOOTBALL_DATA_API_KEY`, tự fetch teams → matches → standings cho các competition
   trong `DEFAULT_COMPETITIONS` (mặc định chỉ `WC` — World Cup).
3. Start cron chạy nền (interval cấu hình qua `.env`):
   - fixtures (matches) mỗi `FIXTURES_SYNC_INTERVAL_MINUTES` phút
   - standings mỗi `STANDINGS_SYNC_INTERVAL_MINUTES` phút
   - teams mỗi `TEAMS_SYNC_INTERVAL_MINUTES` phút

Mở docs tự động tại: http://localhost:8000/docs

## Test thử bằng curl/Postman

```bash
# Health check
curl http://localhost:8000/health

# Trigger sync tay (hữu ích nếu API key set sau khi app đã chạy, hoặc muốn thêm giải mới)
curl -X POST http://localhost:8000/sync/WC

# Lấy danh sách giải
curl http://localhost:8000/tournaments

# Lấy chi tiết 1 giải
curl http://localhost:8000/tournament/1

# Các trận đang live / sắp tới / đã kết thúc
curl http://localhost:8000/matches/live
curl http://localhost:8000/matches/upcoming
curl http://localhost:8000/matches/finished

# Chi tiết 1 trận
curl http://localhost:8000/match/1

# Bảng xếp hạng (group theo group/stage, đã sort theo position)
curl http://localhost:8000/standing/1

# Bracket knockout (Milestone 4)
curl http://localhost:8000/knockout/1

# Tin tức qua RSS (Milestone 5) — mặc định Google News RSS theo tên giải, không cần API key
curl http://localhost:8000/news/1

# Top scorer / assist / clean sheet / cards, tổng hợp từ mock events (Milestone 5)
curl http://localhost:8000/stats/1

# Search global: team + player (Milestone 5)
curl "http://localhost:8000/search?q=brazil"
```

## Thêm giải đấu mới (Milestone 6, nhưng đã chuẩn bị sẵn từ M1)

1. Thêm code competition vào `COMPETITION_CONFIG` trong `app/config.py` (vd Premier League code là `PL`).
2. Thêm `PL` vào `DEFAULT_COMPETITIONS` trong `.env` (phân tách bằng dấu phẩy, vd `WC,PL`).
3. Restart app hoặc gọi `POST /sync/PL` — Normalizer đã generic, không cần sửa model/endpoint/frontend.

## Lưu ý kỹ thuật

- **Upsert, không tạo trùng**: mỗi lần sync sẽ match theo `provider_*_id` (id bên football-data.org),
  nếu đã tồn tại thì update, chưa có thì insert. Có thể gọi sync nhiều lần an toàn (idempotent).
- **Thứ tự sync quan trọng**: phải sync teams trước matches/standings, vì matches/standings cần
  resolve `home_team_id`/`away_team_id`/`team_id` từ `provider_team_id`. `sync_all()` đã tự xử lý
  đúng thứ tự này.
- **Free tier football-data.org giới hạn**: standings là phần data khớp tốt nhất với free tier
  (đúng như note trong roadmap), nên nếu free tier không trả đủ data cho matches/teams ở 1 số giải,
  Standings vẫn nên chạy ổn — phù hợp để làm Milestone 2 trước.
- **Status mapping**: football-data.org dùng `SCHEDULED/TIMED/IN_PLAY/PAUSED/FINISHED/POSTPONED/
  SUSPENDED/CANCELLED/AWARDED`, normalizer đã map về status nội bộ gọn hơn
  (`SCHEDULED/LIVE/HALFTIME/FINISHED/POSTPONED/CANCELLED/SUSPENDED`) — khớp đúng enum Status trong PRD
  frontend (LIVE/HT/FT/Tomorrow/Cancelled).
- Nếu sau này đổi provider (API-Football/Sportmonks), chỉ cần viết class mới implement
  `BaseFootballProvider` + normalizer riêng — `SyncService`, models, và REST endpoints giữ nguyên.

## Việc chưa làm (còn lại cho Milestone 6)

- Redis cache thật cho News/Stats (hiện đang cache in-process, TTL cấu hình qua `NEWS_CACHE_TTL_MINUTES`
  / `STATS_CACHE_TTL_MINUTES` trong `.env` — xem TODO trong `services/news_service.py` và `stats_service.py`).
- WebSocket realtime (Socket.io) — hiện đang polling.
- Player/MatchEvent thật xuống DB khi có ngân sách đổi provider trả phí (API-Football...) — hiện
  Stats (Milestone 5) tổng hợp từ mock events deterministic, không cần bảng riêng ở giai đoạn mock.
- Alembic migration scripts thật (hiện dùng `create_all` cho nhanh ở giai đoạn dev).
