"use client";

import { useState } from "react";
import clsx from "clsx";
import type { PlayerStat } from "@/types";

type CategoryKey = "top_scorers" | "top_assists" | "clean_sheets" | "most_cards";

const CATEGORIES: { key: CategoryKey; label: string; valueLabel: string }[] = [
  { key: "top_scorers", label: "Top Scorers", valueLabel: "Goals" },
  { key: "top_assists", label: "Assists", valueLabel: "Assists" },
  { key: "clean_sheets", label: "Clean Sheets", valueLabel: "CS" },
  { key: "most_cards", label: "Cards", valueLabel: "Cards" },
];

function valueFor(row: PlayerStat, key: CategoryKey): number {
  if (key === "top_scorers") return row.goals;
  if (key === "top_assists") return row.assists;
  if (key === "clean_sheets") return row.clean_sheets;
  return row.yellow_cards + row.red_cards;
}

export default function StatsLeaderboard({
  data,
}: {
  data: Record<CategoryKey, PlayerStat[]>;
}) {
  const [active, setActive] = useState<CategoryKey>("top_scorers");
  const rows = data[active];
  const category = CATEGORIES.find((c) => c.key === active)!;

  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-1.5">
        {CATEGORIES.map((c) => (
          <button
            key={c.key}
            onClick={() => setActive(c.key)}
            className={clsx(
              "rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-colors",
              c.key === active
                ? "bg-pitch-500 text-bg"
                : "bg-bg-surface text-ink-muted hover:bg-bg-hover hover:text-ink",
            )}
          >
            {c.label}
          </button>
        ))}
      </div>

      {rows.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border px-6 py-16 text-center text-sm text-ink-faint">
          No data yet for this category — check back once more matches finish.
        </p>
      ) : (
        <div className="overflow-hidden rounded-xl border border-border-subtle bg-bg-surface">
          <table className="w-full border-collapse text-sm">
            <thead>
              <tr className="border-b border-border-subtle text-[11px] uppercase tracking-wider text-ink-faint">
                <th className="px-4 py-3 text-left font-semibold">#</th>
                <th className="px-2 py-3 text-left font-semibold">Player</th>
                <th className="hidden px-2 py-3 text-left font-semibold sm:table-cell">Team</th>
                <th className="px-4 py-3 text-right font-semibold">{category.valueLabel}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row, idx) => (
                <tr
                  key={`${row.name}-${row.team}`}
                  className="border-b border-border-subtle/60 last:border-0 transition-colors hover:bg-bg-hover"
                >
                  <td className="px-4 py-2.5 font-display text-base font-semibold tabular-nums text-ink-muted">
                    {idx + 1}
                  </td>
                  <td className="px-2 py-2.5">
                    <span className="font-medium text-ink">{row.name}</span>
                    <span className="ml-2 text-xs text-ink-faint sm:hidden">{row.team}</span>
                  </td>
                  <td className="hidden px-2 py-2.5 text-ink-muted sm:table-cell">{row.team}</td>
                  <td className="px-4 py-2.5 text-right">
                    <span className="font-display text-base font-bold tabular-nums text-ink">
                      {valueFor(row, active)}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
