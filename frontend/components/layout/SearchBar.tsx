"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { Search, ChevronDown, User, ExternalLink } from "lucide-react";
import type { SearchResults, Tournament } from "@/types";
import { useClickOutside } from "@/hooks/useClickOutside";
import { api } from "@/lib/api";
import TeamCrest from "@/components/ui/TeamCrest";

// Milestone 5: query >= 2 ký tự -> search team/player qua /search (debounce 250ms).
// Cầu thủ không có profile trong PRD -> click mở Google Search tab mới.
const MIN_QUERY_LEN = 2;
const DEBOUNCE_MS = 250;

export default function SearchBar({ tournaments }: { tournaments: Tournament[] }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResults | null>(null);
  const [searching, setSearching] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useClickOutside(ref, () => setOpen(false));

  const filteredTournaments = useMemo(
    () => tournaments.filter((t) => t.name.toLowerCase().includes(query.toLowerCase())),
    [tournaments, query],
  );

  const tournamentById = useMemo(() => {
    const map = new Map<number, Tournament>();
    tournaments.forEach((t) => map.set(t.id, t));
    return map;
  }, [tournaments]);

  useEffect(() => {
    const trimmed = query.trim();
    if (trimmed.length < MIN_QUERY_LEN) {
      setResults(null);
      setSearching(false);
      return;
    }
    setSearching(true);
    const timer = setTimeout(async () => {
      try {
        const res = await api.search(trimmed);
        setResults(res);
      } catch {
        setResults(null);
      } finally {
        setSearching(false);
      }
    }, DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [query]);

  const hasQuery = query.trim().length >= MIN_QUERY_LEN;
  const noResults =
    hasQuery &&
    !searching &&
    filteredTournaments.length === 0 &&
    (!results || (results.teams.length === 0 && results.players.length === 0));

  return (
    <div ref={ref} className="relative w-full max-w-sm">
      <div
        className="flex items-center gap-2 rounded-lg border border-border bg-bg-surface px-3 py-2 transition-colors focus-within:border-pitch-500/60 focus-within:ring-1 focus-within:ring-pitch-500/30"
        onClick={() => setOpen(true)}
      >
        <Search size={16} className="shrink-0 text-ink-faint" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => setOpen(true)}
          placeholder="Search tournament, team, player..."
          className="w-full bg-transparent text-sm text-ink placeholder:text-ink-faint focus:outline-none"
        />
        <ChevronDown size={14} className={`shrink-0 text-ink-faint transition-transform ${open ? "rotate-180" : ""}`} />
      </div>

      {open && (
        <div className="absolute right-0 z-50 mt-2 max-h-[28rem] w-80 overflow-y-auto rounded-lg border border-border bg-bg-raised shadow-card animate-rise">
          {noResults && <p className="px-3 py-4 text-sm text-ink-muted">No results found.</p>}

          {filteredTournaments.length > 0 && (
            <section>
              <p className="border-b border-border-subtle px-3 py-2 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                Tournaments
              </p>
              <ul className="py-1">
                {filteredTournaments.map((t) => (
                  <li key={t.id}>
                    <Link
                      href={`/${t.slug}`}
                      onClick={() => {
                        setOpen(false);
                        setQuery("");
                      }}
                      className="flex items-center justify-between px-3 py-2 text-sm text-ink-muted transition-colors hover:bg-bg-hover hover:text-ink"
                    >
                      <span>{t.name}</span>
                      <span className="text-[10px] font-medium uppercase text-ink-faint">{t.provider_code}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {results && results.teams.length > 0 && (
            <section>
              <p className="border-b border-t border-border-subtle px-3 py-2 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                Teams
              </p>
              <ul className="py-1">
                {results.teams.map((team) => {
                  const tournament = tournamentById.get(team.tournament_id);
                  return (
                    <li key={`${team.name}-${team.tournament_id}`}>
                      <Link
                        href={tournament ? `/${tournament.slug}/standings` : "#"}
                        onClick={() => {
                          setOpen(false);
                          setQuery("");
                        }}
                        className="flex items-center gap-2.5 px-3 py-2 text-sm text-ink-muted transition-colors hover:bg-bg-hover hover:text-ink"
                      >
                        <TeamCrest
                          team={{
                            id: 0,
                            provider_team_id: 0,
                            name: team.name,
                            short_name: team.short_name,
                            tla: null,
                            crest: team.crest,
                            country: null,
                          }}
                          size={20}
                        />
                        <span className="truncate">{team.name}</span>
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </section>
          )}

          {results && results.players.length > 0 && (
            <section>
              <p className="border-b border-t border-border-subtle px-3 py-2 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
                Players
              </p>
              <ul className="py-1">
                {results.players.map((player) => (
                  <li key={`${player.name}-${player.team}`}>
                    <a
                      href={`https://www.google.com/search?q=${encodeURIComponent(player.name)}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={() => {
                        setOpen(false);
                        setQuery("");
                      }}
                      className="flex items-center gap-2.5 px-3 py-2 text-sm text-ink-muted transition-colors hover:bg-bg-hover hover:text-ink"
                    >
                      <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-bg-hover text-ink-faint">
                        <User size={11} />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate">{player.name}</span>
                        <span className="block truncate text-[11px] text-ink-faint">{player.team}</span>
                      </span>
                      <ExternalLink size={12} className="shrink-0 text-ink-faint" />
                    </a>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>
      )}
    </div>
  );
}
