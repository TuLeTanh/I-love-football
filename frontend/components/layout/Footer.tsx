export default function Footer() {
  return (
    <footer className="mt-16 border-t border-border-subtle">
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="flex flex-col items-center justify-between gap-3 sm:flex-row">
          <p className="font-display text-sm font-semibold tracking-wide text-ink-muted">
            FOOTBALL <span className="text-pitch-500">HUB</span>
          </p>
          <p className="text-xs text-ink-faint">
            Fast, focused tournament tracking. Built for fans who just want the scores.
          </p>
        </div>
      </div>
    </footer>
  );
}
