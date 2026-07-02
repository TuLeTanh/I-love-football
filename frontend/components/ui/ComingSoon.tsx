import type { LucideIcon } from "lucide-react";

export default function ComingSoon({
  icon: Icon,
  title,
  description,
  milestone,
}: {
  icon: LucideIcon;
  title: string;
  description: string;
  milestone: string;
}) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-border px-6 py-20 text-center">
      <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-full bg-bg-hover text-pitch-500">
        <Icon size={22} />
      </div>
      <h2 className="font-display text-xl font-semibold uppercase tracking-wide text-ink">{title}</h2>
      <p className="mt-2 max-w-sm text-sm text-ink-faint">{description}</p>
      <span className="mt-4 rounded-full bg-bg-hover px-3 py-1 text-[11px] font-semibold uppercase tracking-wider text-ink-faint">
        Planned — {milestone}
      </span>
    </div>
  );
}
