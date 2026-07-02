"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import clsx from "clsx";

interface NavItem {
  label: string;
  href: string;
  exact?: boolean;
}

export default function Navigation({ slug, hasKnockout }: { slug: string; hasKnockout: boolean }) {
  const pathname = usePathname();
  const base = `/${slug}`;

  const items: NavItem[] = [
    { label: "Overview", href: base, exact: true },
    { label: "Standings", href: `${base}/standings` },
    ...(hasKnockout ? [{ label: "Knockout", href: `${base}/knockout` }] : []),
    { label: "Stats", href: `${base}/stats` },
    { label: "Media", href: `${base}/media` },
  ];

  return (
    <nav className="sticky top-16 z-40 border-b border-border-subtle bg-bg/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl gap-1 overflow-x-auto px-4 sm:px-6 lg:px-8" role="tablist">
        {items.map((item) => {
          const active = item.exact ? pathname === item.href : pathname.startsWith(item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              role="tab"
              aria-selected={active}
              className={clsx(
                "relative whitespace-nowrap px-4 py-3.5 text-sm font-semibold transition-colors",
                active ? "text-ink" : "text-ink-faint hover:text-ink-muted",
              )}
            >
              {item.label}
              {active && <span className="absolute inset-x-3 -bottom-px h-0.5 rounded-full bg-pitch-500" />}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
