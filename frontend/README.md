# Football Hub — Frontend (Milestone 2)

NextJS 15 + React 19 + TypeScript + Tailwind, bind trực tiếp vào backend FastAPI (Milestone 1).

## Đã làm trong Milestone 2

- Layout: Header (logo + search/switcher giải đấu), Tournament Banner, Navigation (tự ẩn **Knockout**
  nếu `tournament.type !== "TOURNAMENT"`), Footer.
- **Overview**: 3 section Live / Upcoming / Finished, gọi `/matches/live|upcoming|finished`, poll 15s
  cho Live (cảm giác realtime trước khi có WebSocket ở Milestone 4).
- **Standings**: GroupTabs + StandingsTable (giống SofaScore), gọi `/standing/{tournament_id}`.
- **Match Detail**: header tỉ số + tab Overview (venue/referee/attendance) đã wire data thật.
  3 tab Lineups/Stats/Timeline là placeholder "Coming soon" vì backend chưa có (Milestone 3).
- Trang **Knockout / Stats / Media**: placeholder "Coming soon" — đúng kế hoạch (Milestone 4-5).
- Dark mode mặc định, accent xanh lá sân cỏ (`pitch`), font Barlow Condensed cho heading/số liệu.
- Responsive: 375 / 768 / 1024 / 1440.

## Chạy demo

1. Đảm bảo backend Milestone 1 đang chạy (mặc định `http://localhost:8000`), đã có ít nhất 1
   tournament đã sync (vd `POST /sync/WC`).
2. Cài dependency:

```bash
npm install
```

3. Sửa `.env.local` nếu backend không chạy ở `localhost:8000`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Chạy dev server:

```bash
npm run dev
```

Mở `http://localhost:3000` → chọn tournament → Overview / Standings.

> Lần build đầu tiên `next/font/google` cần tải Inter + Barlow Condensed từ Google Fonts, nên máy
> chạy cần có mạng (chỉ lần đầu, sau đó cache local).

## Cấu trúc

Đúng theo sơ đồ thư mục đã chốt: `app/[tournament]/...`, `components/{layout,match,standings,knockout,media,ui}`,
`lib/api.ts` (REST client khớp 100% `app/schemas/common.py` bên backend), `hooks/` (Tanstack Query),
`types/index.ts` (TS type generate tay từ Pydantic schema).

## Note quan trọng

- Backend chưa có endpoint resolve tournament theo `slug`, nên `lib/tournaments.ts` tự fetch
  `/tournaments` rồi tìm theo `slug` (cache theo request bằng `react.cache`). Khi nào backend thêm
  `GET /tournament/by-slug/{slug}` thì sửa 1 chỗ này là đủ.
- Search ở Header hiện tại chỉ filter theo tên tournament (chưa có endpoint search team/player —
  đúng theo roadmap, sẽ làm ở Milestone 5).
