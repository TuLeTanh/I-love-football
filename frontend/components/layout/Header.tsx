import Link from "next/link";
import SearchBar from "@/components/layout/SearchBar";
import { getAllTournaments } from "@/lib/tournaments";

export default async function Header() {
  const tournaments = await getAllTournaments();

  return (
    <header className="sticky top-0 z-50 border-b border-border-subtle bg-bg/85 backdrop-blur-md">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <Link href="/" className="flex items-center gap-2.5 shrink-0">
          <span className="flex h-8 w-8 items-center justify-center rounded-md bg-pitch-500 text-bg">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path
                d="M12 2L4 7v10l8 5 8-5V7l-8-5z"
                stroke="currentColor"
                strokeWidth="1.6"
                strokeLinejoin="round"
                fill="none"
              />
              <path d="M12 9l3 2.2-1.1 3.6H10.1L9 11.2 12 9z" fill="currentColor" />
            </svg>
          </span>
          <span className="font-display text-xl font-semibold tracking-wide text-ink">
            FOOTBALL <span className="text-pitch-500">HUB</span>
          </span>
        </Link>

        <SearchBar tournaments={tournaments} />
      </div>
    </header>
  );
}
