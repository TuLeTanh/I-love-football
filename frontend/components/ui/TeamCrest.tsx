"use client";

import Image from "next/image";
import { useState } from "react";
import type { Team } from "@/types";

export default function TeamCrest({ team, size = 28 }: { team: Team | null; size?: number }) {
  const [errored, setErrored] = useState(false);
  const initials = (team?.tla || team?.short_name || team?.name || "?").slice(0, 3).toUpperCase();

  if (!team || !team.crest || errored) {
    return (
      <span
        style={{ width: size, height: size }}
        className="flex shrink-0 items-center justify-center rounded-full bg-bg-hover text-[10px] font-bold text-ink-muted ring-1 ring-border"
      >
        {initials}
      </span>
    );
  }

  return (
    <Image
      src={team.crest}
      alt={team.name}
      width={size}
      height={size}
      className="shrink-0 object-contain"
      onError={() => setErrored(true)}
      unoptimized
    />
  );
}
