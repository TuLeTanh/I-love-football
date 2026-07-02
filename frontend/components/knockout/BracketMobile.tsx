"use client";

import { useState } from "react";
import clsx from "clsx";
import type { KnockoutRound } from "@/types";
import BracketMatchCard from "@/components/knockout/BracketMatchCard";

export default function BracketMobile({ rounds }: { rounds: KnockoutRound[] }) {
  // Mặc định mở vòng "hiện tại": vòng cuối cùng đã có kết quả thật, nếu chưa có gì thì vòng đầu.
  const defaultIndex = (() => {
    for (let i = rounds.length - 1; i >= 0; i--) {
      if (rounds[i].matches.some((m) => m.status !== "SCHEDULED")) return i;
    }
    return 0;
  })();
  const [active, setActive] = useState(defaultIndex);
  const round = rounds[Math.min(active, rounds.length - 1)];

  if (!round) return null;

  return (
    <div>
      <div className="mb-4 flex flex-wrap gap-1.5">
        {rounds.map((r, i) => (
          <button
            key={r.stage}
            onClick={() => setActive(i)}
            className={clsx(
              "rounded-lg px-3.5 py-1.5 text-sm font-semibold transition-colors",
              i === active
                ? "bg-pitch-500 text-bg"
                : "bg-bg-surface text-ink-muted hover:bg-bg-hover hover:text-ink",
            )}
          >
            {r.label}
          </button>
        ))}
      </div>

      <div className="flex flex-col gap-3">
        {(round.matches.length > 0 ? round.matches : round.slots).map((_, i) => (
          <BracketMatchCard
            key={i}
            match={round.matches.length > 0 ? round.matches[i] : undefined}
            slot={round.matches.length > 0 ? undefined : round.slots[i]}
            className="w-full"
          />
        ))}
      </div>
    </div>
  );
}
