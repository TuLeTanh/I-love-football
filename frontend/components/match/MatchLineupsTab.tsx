"use client";

import type { LineupPlayer, Match, MatchLineups, TeamLineup } from "@/types";
import { useMatchLineups } from "@/hooks/useMatches";

interface Props {
  match: Match;
}

// ─── Pitch constants ──────────────────────────────────────────────────────────
// Toàn bộ dùng pixel tuyệt đối trong viewBox 320 x 480
// KHÔNG dùng % cho cx/cy vì SVG không hỗ trợ

const VW = 320;   // viewBox width
const VH = 480;   // viewBox height
const PAD = 12;   // outer padding
const PITCH_W = VW - PAD * 2;   // 296
const PITCH_H = VH - PAD * 2;   // 456
const HALF_H = PITCH_H / 2;     // 228 — height of each team's half

const R = 14;     // player circle radius

// ─── Formation → pixel positions ─────────────────────────────────────────────

/**
 * Tính tọa độ pixel cho 11 cầu thủ trong một nửa sân.
 *
 * @param formation  e.g. "4-3-3"
 * @param halfYStart pixel Y của đầu nửa sân (PAD hoặc PAD + HALF_H)
 * @param flip       true = goal ở phía dưới (home team)
 */
function formationPositions(
  formation: string,
  halfYStart: number,
  flip: boolean
): Array<{ x: number; y: number }> {
  const lines = formation.split("-").map(Number);
  const positions: Array<{ x: number; y: number }> = [];

  const totalLines = lines.length + 1; // +1 cho GK
  const lineGap = HALF_H / (totalLines + 1);

  // GK — sát cổng
  const gkY = flip
    ? halfYStart + HALF_H - lineGap * 0.6   // home: goal ở dưới
    : halfYStart + lineGap * 0.6;            // away: goal ở trên
  positions.push({ x: PAD + PITCH_W / 2, y: gkY });

  lines.forEach((count, lineIdx) => {
    // lineIdx=0 là hàng gần cổng nhất (DEF), tăng dần ra midfield
    const rowFraction = (lineIdx + 1) / (totalLines); // 0..1 trong nửa sân
    let rowY: number;
    if (flip) {
      // home: GK ở dưới → DEF gần GK → FWD gần midfield (đỉnh nửa sân)
      rowY = halfYStart + HALF_H - lineGap * (lineIdx + 1.5);
    } else {
      // away: GK ở trên → DEF gần GK → FWD gần midfield (đáy nửa sân)
      rowY = halfYStart + lineGap * (lineIdx + 1.5);
    }

    for (let i = 0; i < count; i++) {
      const x = PAD + (PITCH_W / (count + 1)) * (i + 1);
      positions.push({ x, y: rowY });
    }
  });

  return positions;
}

// ─── SVG Pitch ────────────────────────────────────────────────────────────────

function PlayerDot({
  x, y, player, isHome, onClick,
}: {
  x: number;
  y: number;
  player: LineupPlayer;
  isHome: boolean;
  onClick: (name: string) => void;
}) {
  const lastName = player.name.split(" ").at(-1) ?? player.name;

  return (
    <g
      onClick={() => onClick(player.name)}
      style={{ cursor: "pointer" }}
    >
      {/* Shadow */}
      <circle cx={x} cy={y + 1} r={R} fill="rgba(0,0,0,0.35)" />
      {/* Fill */}
      <circle
        cx={x}
        cy={y}
        r={R}
        fill={isHome ? "#16A34A" : "#1D232E"}
        stroke={isHome ? "#3DDC84" : "#4B5563"}
        strokeWidth="1.5"
      />
      {/* Shirt number */}
      <text
        x={x}
        y={y}
        textAnchor="middle"
        dominantBaseline="central"
        fontSize="9"
        fontWeight="700"
        fill="white"
        fontFamily="system-ui, sans-serif"
      >
        {player.number}
      </text>
      {/* Name below dot */}
      <text
        x={x}
        y={y + R + 8}
        textAnchor="middle"
        dominantBaseline="central"
        fontSize="8"
        fill="rgba(255,255,255,0.75)"
        fontFamily="system-ui, sans-serif"
      >
        {lastName.length > 9 ? lastName.slice(0, 9) + "…" : lastName}
      </text>
    </g>
  );
}

function FootballPitch({
  homeLineup,
  awayLineup,
  onPlayerClick,
}: {
  homeLineup: TeamLineup;
  awayLineup: TeamLineup;
  onPlayerClick: (name: string) => void;
}) {
  const homeStarters = homeLineup.players.filter((p) => p.is_starter);
  const awayStarters = awayLineup.players.filter((p) => p.is_starter);

  const awayPositions = formationPositions(awayLineup.formation, PAD, false);
  const homePositions = formationPositions(homeLineup.formation, PAD + HALF_H, true);

  // Pitch markings helpers
  const cx = PAD + PITCH_W / 2;
  const topPenY1 = PAD;
  const topPenY2 = PAD + 54;
  const topGoalY2 = PAD + 22;
  const botPenY1 = PAD + PITCH_H - 54;
  const botPenY2 = PAD + PITCH_H;
  const botGoalY1 = PAD + PITCH_H - 22;
  const penBoxW = PITCH_W * 0.55;
  const goalBoxW = PITCH_W * 0.32;
  const midY = PAD + HALF_H;

  return (
    <div className="relative w-full overflow-hidden rounded-xl">
      <svg
        viewBox={`0 0 ${VW} ${VH}`}
        xmlns="http://www.w3.org/2000/svg"
        className="w-full"
        style={{ maxHeight: 520, display: "block" }}
      >
        {/* Pitch background */}
        <defs>
          <pattern id="stripes" x="0" y="0" width="1" height="80" patternUnits="userSpaceOnUse">
            <rect x="0" y="0" width={VW} height="40" fill="#1a3c1a" />
            <rect x="0" y="40" width={VW} height="40" fill="#1e4420" />
          </pattern>
        </defs>
        <rect x="0" y="0" width={VW} height={VH} fill="#152b15" />
        <rect x={PAD} y={PAD} width={PITCH_W} height={PITCH_H} fill="url(#stripes)" />

        {/* Pitch markings */}
        <g stroke="rgba(255,255,255,0.22)" strokeWidth="1" fill="none">
          {/* Outer border */}
          <rect x={PAD} y={PAD} width={PITCH_W} height={PITCH_H} />
          {/* Centre line */}
          <line x1={PAD} y1={midY} x2={PAD + PITCH_W} y2={midY} />
          {/* Centre circle */}
          <circle cx={cx} cy={midY} r={36} />
          <circle cx={cx} cy={midY} r={2} fill="rgba(255,255,255,0.3)" />
          {/* Top penalty area */}
          <rect
            x={cx - penBoxW / 2}
            y={topPenY1}
            width={penBoxW}
            height={54}
          />
          {/* Top goal area */}
          <rect
            x={cx - goalBoxW / 2}
            y={topPenY1}
            width={goalBoxW}
            height={22}
          />
          {/* Bottom penalty area */}
          <rect
            x={cx - penBoxW / 2}
            y={botPenY1}
            width={penBoxW}
            height={54}
          />
          {/* Bottom goal area */}
          <rect
            x={cx - goalBoxW / 2}
            y={botGoalY1}
            width={goalBoxW}
            height={22}
          />
          {/* Penalty spots */}
          <circle cx={cx} cy={PAD + 38} r={2} fill="rgba(255,255,255,0.3)" />
          <circle cx={cx} cy={PAD + PITCH_H - 38} r={2} fill="rgba(255,255,255,0.3)" />
        </g>

        {/* Formation labels */}
        <text
          x={cx}
          y={PAD + 8}
          textAnchor="middle"
          fontSize="9"
          fontWeight="600"
          fill="rgba(255,255,255,0.35)"
          fontFamily="system-ui, sans-serif"
        >
          {awayLineup.formation}
        </text>
        <text
          x={cx}
          y={PAD + PITCH_H - 4}
          textAnchor="middle"
          fontSize="9"
          fontWeight="600"
          fill="rgba(255,255,255,0.35)"
          fontFamily="system-ui, sans-serif"
        >
          {homeLineup.formation}
        </text>

        {/* Team name labels at midfield */}
        <text
          x={PAD + 6}
          y={midY - 6}
          fontSize="8"
          fontWeight="700"
          fill="rgba(61,220,132,0.7)"
          fontFamily="system-ui, sans-serif"
        >
          {awayLineup.team_name.toUpperCase()}
        </text>
        <text
          x={PAD + 6}
          y={midY + 12}
          fontSize="8"
          fontWeight="700"
          fill="rgba(61,220,132,0.7)"
          fontFamily="system-ui, sans-serif"
        >
          {homeLineup.team_name.toUpperCase()}
        </text>

        {/* Away players (top half) */}
        {awayStarters.map((player, i) => {
          if (i >= awayPositions.length) return null;
          return (
            <PlayerDot
              key={`away-${player.number}`}
              x={awayPositions[i].x}
              y={awayPositions[i].y}
              player={player}
              isHome={false}
              onClick={onPlayerClick}
            />
          );
        })}

        {/* Home players (bottom half) */}
        {homeStarters.map((player, i) => {
          if (i >= homePositions.length) return null;
          return (
            <PlayerDot
              key={`home-${player.number}`}
              x={homePositions[i].x}
              y={homePositions[i].y}
              player={player}
              isHome={true}
              onClick={onPlayerClick}
            />
          );
        })}
      </svg>
    </div>
  );
}

// ─── Bench list ───────────────────────────────────────────────────────────────

function BenchList({
  lineup,
  onPlayerClick,
}: {
  lineup: TeamLineup;
  onPlayerClick: (name: string) => void;
}) {
  const bench = lineup.players.filter((p) => !p.is_starter);
  return (
    <div className="rounded-xl border border-border-subtle bg-bg-surface p-4">
      <p className="mb-3 text-[11px] font-bold uppercase tracking-wider text-ink-faint">
        {lineup.team_name} — Bench
      </p>
      <div className="space-y-1">
        {bench.map((p) => (
          <button
            key={p.number}
            onClick={() => onPlayerClick(p.name)}
            className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-left text-sm transition-colors hover:bg-bg-hover"
          >
            <span className="w-5 text-center text-[11px] font-semibold tabular-nums text-ink-faint">
              {p.number}
            </span>
            <span className="min-w-0 flex-1 truncate font-medium text-ink">{p.name}</span>
            <span className="shrink-0 rounded bg-bg-hover px-1.5 py-0.5 text-[10px] font-semibold uppercase text-ink-faint">
              {p.position}
            </span>
          </button>
        ))}
      </div>
      <div className="mt-3 border-t border-border-subtle pt-3">
        <div className="flex items-center gap-2 text-sm">
          <span className="text-xs">🎯</span>
          <span className="font-medium text-ink">{lineup.coach}</span>
          <span className="text-[11px] text-ink-faint">— Coach</span>
        </div>
      </div>
    </div>
  );
}

// ─── Main ─────────────────────────────────────────────────────────────────────

function openGoogleSearch(playerName: string) {
  window.open(
    `https://www.google.com/search?q=${encodeURIComponent(playerName)}`,
    "_blank",
    "noopener,noreferrer",
  );
}

export default function MatchLineupsTab({ match }: Props) {
  const { data: lineups, isLoading, isError } = useMatchLineups(match.id);

  if (isLoading) {
    return (
      <div className="space-y-3">
        <div className="h-96 animate-pulse rounded-xl bg-bg-surface" />
        <div className="h-40 animate-pulse rounded-xl bg-bg-surface" />
      </div>
    );
  }

  if (isError || !lineups) {
    return (
      <p className="text-center text-sm text-ink-faint">Could not load lineups.</p>
    );
  }

  return (
    <div className="space-y-4">
      {/* Team header strip */}
      <div className="flex items-center justify-between rounded-xl border border-border-subtle bg-bg-surface px-4 py-2.5">
        <span className="font-display text-sm font-semibold text-pitch-400">
          {lineups.home.team_name}
        </span>
        <span className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
          vs
        </span>
        <span className="font-display text-sm font-semibold text-ink">
          {lineups.away.team_name}
        </span>
      </div>

      {/* Pitch */}
      <FootballPitch
        homeLineup={lineups.home}
        awayLineup={lineups.away}
        onPlayerClick={openGoogleSearch}
      />

      <p className="text-center text-[11px] text-ink-faint">
        Tap a player to search on Google
      </p>

      {/* Bench lists */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        <BenchList lineup={lineups.home} onPlayerClick={openGoogleSearch} />
        <BenchList lineup={lineups.away} onPlayerClick={openGoogleSearch} />
      </div>
    </div>
  );
}