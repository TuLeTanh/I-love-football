"use client";

import clsx from "clsx";
import type { StandingGroup } from "@/types";

export default function GroupTabs({
  groups,
  active,
  onChange,
}: {
  groups: StandingGroup[];
  active: number;
  onChange: (index: number) => void;
}) {
  if (groups.length <= 1) return null;

  return (
    <div className="mb-4 flex flex-wrap gap-1.5">
      {groups.map((g, i) => (
        <button
          key={`${g.stage}-${g.group}-${i}`}
          onClick={() => onChange(i)}
          className={clsx(
            "rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-colors",
            i === active
              ? "bg-pitch-500 text-bg"
              : "bg-bg-surface text-ink-muted hover:bg-bg-hover hover:text-ink",
          )}
        >
          {g.group || g.stage || "Table"}
        </button>
      ))}
    </div>
  );
}
