import clsx from "clsx";
import type { StandingRow } from "@/types";
import TeamCrest from "@/components/ui/TeamCrest";
import FormPills from "@/components/standings/FormPills";

export default function StandingsTable({ rows }: { rows: StandingRow[] }) {
  return (
    <div className="overflow-hidden rounded-xl border border-border-subtle bg-bg-surface">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[640px] border-collapse text-sm">
          <thead>
            <tr className="border-b border-border-subtle text-[11px] uppercase tracking-wider text-ink-faint">
              <th className="px-4 py-3 text-left font-semibold">#</th>
              <th className="px-2 py-3 text-left font-semibold">Team</th>
              <th className="px-2 py-3 text-center font-semibold" title="Played">P</th>
              <th className="px-2 py-3 text-center font-semibold" title="Won">W</th>
              <th className="px-2 py-3 text-center font-semibold" title="Draw">D</th>
              <th className="px-2 py-3 text-center font-semibold" title="Lost">L</th>
              <th className="hidden px-2 py-3 text-center font-semibold sm:table-cell" title="Goals For">GF</th>
              <th className="hidden px-2 py-3 text-center font-semibold sm:table-cell" title="Goals Against">GA</th>
              <th className="px-2 py-3 text-center font-semibold" title="Goal Difference">GD</th>
              <th className="px-3 py-3 text-center font-semibold">Pts</th>
              <th className="hidden px-4 py-3 text-right font-semibold md:table-cell">Last 5</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, idx) => (
              <tr
                key={row.id}
                className={clsx(
                  "border-b border-border-subtle/60 last:border-0 transition-colors hover:bg-bg-hover",
                )}
              >
                <td className="relative px-4 py-2.5">
                  <span
                    className={clsx(
                      "absolute left-0 top-0 h-full w-0.5",
                      zoneColor(row.position, rows.length, idx),
                    )}
                  />
                  <span className="font-display text-base font-semibold tabular-nums text-ink-muted">
                    {row.position}
                  </span>
                </td>
                <td className="px-2 py-2.5">
                  <div className="flex items-center gap-2.5">
                    <TeamCrest team={row.team} size={22} />
                    <span className="truncate font-medium text-ink">
                      {row.team.short_name || row.team.name}
                    </span>
                  </div>
                </td>
                <td className="px-2 py-2.5 text-center tabular-nums text-ink-muted">{row.played}</td>
                <td className="px-2 py-2.5 text-center tabular-nums text-ink-muted">{row.won}</td>
                <td className="px-2 py-2.5 text-center tabular-nums text-ink-muted">{row.draw}</td>
                <td className="px-2 py-2.5 text-center tabular-nums text-ink-muted">{row.lost}</td>
                <td className="hidden px-2 py-2.5 text-center tabular-nums text-ink-muted sm:table-cell">
                  {row.goals_for}
                </td>
                <td className="hidden px-2 py-2.5 text-center tabular-nums text-ink-muted sm:table-cell">
                  {row.goals_against}
                </td>
                <td className="px-2 py-2.5 text-center tabular-nums text-ink-muted">
                  {row.goal_difference > 0 ? `+${row.goal_difference}` : row.goal_difference}
                </td>
                <td className="px-3 py-2.5 text-center">
                  <span className="font-display text-base font-bold tabular-nums text-ink">{row.points}</span>
                </td>
                <td className="hidden px-4 py-2.5 md:table-cell">
                  <div className="flex justify-end">
                    <FormPills form={row.form} />
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// Vạch màu trái: top group (qualify) = pitch green, đáy (relegation) = đỏ nhạt. Heuristic đơn giản cho demo.
function zoneColor(position: number, total: number, idx: number) {
  if (idx < Math.min(2, total)) return "bg-pitch-500";
  if (position > total - 1 && total > 6) return "bg-live/60";
  return "bg-transparent";
}
