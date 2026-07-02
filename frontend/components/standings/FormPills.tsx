import clsx from "clsx";
import { parseForm } from "@/lib/format";

export default function FormPills({ form }: { form: string | null }) {
  const results = parseForm(form);
  if (results.length === 0) return <span className="text-ink-faint">—</span>;

  return (
    <div className="flex items-center gap-1">
      {results.map((r, i) => (
        <span
          key={i}
          className={clsx(
            "flex h-5 w-5 items-center justify-center rounded text-[10px] font-bold",
            r === "W" && "bg-pitch-500/20 text-pitch-400",
            r === "D" && "bg-ink-faint/15 text-ink-muted",
            r === "L" && "bg-live/15 text-live",
          )}
        >
          {r}
        </span>
      ))}
    </div>
  );
}
