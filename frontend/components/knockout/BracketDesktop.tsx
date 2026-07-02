"use client";

import type { ReactNode } from "react";
import type { KnockoutRound } from "@/types";
import BracketMatchCard from "@/components/knockout/BracketMatchCard";

function itemCount(round: KnockoutRound): number {
  return round.matches.length || round.slots.length;
}

/**
 * Cây đệ quy chỉ vẽ được khi số trận mỗi vòng đúng bằng 1 nửa vòng trước (cây nhị phân chuẩn).
 * Data thật từ provider free tier đôi khi thiếu/lệch (vd chưa đủ fixture cho 1 vòng) -> nếu vậy
 * fallback về layout cột đơn giản (BracketFallback) thay vì crash hoặc vẽ sai.
 */
function isValidBinaryShape(rounds: KnockoutRound[]): boolean {
  if (rounds.length === 0) return false;
  const counts = rounds.map(itemCount);
  if (counts[0] < 1 || (counts[0] & (counts[0] - 1)) !== 0) return false; // không phải luỹ thừa của 2
  for (let i = 1; i < counts.length; i++) {
    if (counts[i] !== Math.max(1, Math.floor(counts[i - 1] / 2))) return false;
  }
  return true;
}

export default function BracketDesktop({ rounds }: { rounds: KnockoutRound[] }) {
  const thirdPlace = rounds.find((r) => r.stage === "THIRD_PLACE");
  const treeRounds = rounds.filter((r) => r.stage !== "THIRD_PLACE");

  const validShape = isValidBinaryShape(treeRounds);

  return (
    <div className="space-y-8">
      <div className="overflow-x-auto pb-4">
        {validShape ? (
          <BracketTree rounds={treeRounds} />
        ) : (
          <BracketFallback rounds={treeRounds} />
        )}
      </div>

      {thirdPlace && (thirdPlace.matches[0] || thirdPlace.slots[0]) && (
        <div className="border-t border-border-subtle pt-6">
          <BracketMatchCard
            roundLabel={thirdPlace.label}
            match={thirdPlace.matches[0]}
            slot={thirdPlace.slots[0]}
          />
        </div>
      )}
    </div>
  );
}

function BracketTree({ rounds }: { rounds: KnockoutRound[] }) {
  function renderNode(roundIndex: number, itemIndex: number): ReactNode {
    const round = rounds[roundIndex];
    const isRealRound = round.matches.length > 0;
    const match = isRealRound ? round.matches[itemIndex] : undefined;
    const slot = isRealRound ? undefined : round.slots[itemIndex];
    const card = <BracketMatchCard match={match} slot={slot} roundLabel={round.label} />;

    if (roundIndex === 0) {
      return card;
    }

    return (
      <div className="flex items-stretch">
        <div className="mr-6 flex flex-col justify-around gap-y-8 border-r-2 border-border/60 pr-6">
          {renderNode(roundIndex - 1, itemIndex * 2)}
          {renderNode(roundIndex - 1, itemIndex * 2 + 1)}
        </div>
        <div className="flex items-center">{card}</div>
      </div>
    );
  }

  const finalIndex = rounds.length - 1;
  return <div className="inline-block">{renderNode(finalIndex, 0)}</div>;
}

/** Layout dự phòng: mỗi vòng 1 cột dọc đơn giản, không vẽ connector - vẫn đầy đủ thông tin. */
function BracketFallback({ rounds }: { rounds: KnockoutRound[] }) {
  return (
    <div className="flex gap-8">
      {rounds.map((round) => (
        <div key={round.stage} className="flex flex-col gap-4">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-ink-faint">{round.label}</p>
          {(round.matches.length > 0 ? round.matches : round.slots).map((item, i) => (
            <BracketMatchCard
              key={i}
              match={round.matches.length > 0 ? round.matches[i] : undefined}
              slot={round.matches.length > 0 ? undefined : round.slots[i]}
            />
          ))}
        </div>
      ))}
    </div>
  );
}
