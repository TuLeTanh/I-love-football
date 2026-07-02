import Link from "next/link";

export default function NotFound() {
  return (
    <div className="mx-auto flex max-w-xl flex-col items-center px-4 py-24 text-center">
      <p className="font-display text-7xl font-bold text-pitch-500">404</p>
      <h1 className="mt-2 font-display text-2xl font-semibold uppercase tracking-wide text-ink">
        Tournament not found
      </h1>
      <p className="mt-2 text-sm text-ink-faint">
        We couldn&apos;t find that tournament. It might not be synced yet.
      </p>
      <Link
        href="/"
        className="mt-6 rounded-lg bg-pitch-500 px-4 py-2 text-sm font-semibold text-bg transition-colors hover:bg-pitch-400"
      >
        Back to tournaments
      </Link>
    </div>
  );
}
