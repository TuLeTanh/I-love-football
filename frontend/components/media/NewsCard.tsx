import Image from "next/image";
import { Newspaper } from "lucide-react";
import type { NewsItem } from "@/types";
import { formatPublishedDate } from "@/lib/format";

// Milestone 5: click -> mở thẳng trang báo gốc, tab mới. Không scrape, không tự viết bài.
export default function NewsCard({ item }: { item: NewsItem }) {
  return (
    <a
      href={item.url}
      target="_blank"
      rel="noopener noreferrer nofollow"
      className="group flex flex-col overflow-hidden rounded-xl border border-border-subtle bg-bg-surface transition-colors hover:border-border"
    >
      <div className="relative aspect-[16/9] w-full overflow-hidden bg-bg-hover">
        {item.thumbnail ? (
          <Image
            src={item.thumbnail}
            alt=""
            fill
            unoptimized
            className="object-cover transition-transform duration-300 group-hover:scale-105"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-ink-faint">
            <Newspaper size={26} />
          </div>
        )}
      </div>
      <div className="flex flex-1 flex-col gap-2 p-4">
        <p className="line-clamp-3 text-sm font-medium leading-snug text-ink transition-colors group-hover:text-pitch-400">
          {item.title}
        </p>
        <div className="mt-auto flex items-center justify-between gap-2 text-[11px] uppercase tracking-wider text-ink-faint">
          <span className="truncate font-semibold">{item.source}</span>
          {item.published && <span className="shrink-0">{formatPublishedDate(item.published)}</span>}
        </div>
      </div>
    </a>
  );
}
