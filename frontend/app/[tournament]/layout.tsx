import { notFound } from "next/navigation";
import { getTournamentBySlug } from "@/lib/tournaments";
import { api } from "@/lib/api";
import TournamentBanner from "@/components/layout/TournamentBanner";
import Navigation from "@/components/layout/Navigation";
import { TournamentProvider } from "@/lib/tournament-context";

export const revalidate = 0;

export default async function TournamentLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ tournament: string }>;
}) {
  const { tournament: slug } = await params;
  const found = await getTournamentBySlug(slug);
  if (!found) notFound();

  const [detail, liveMatches] = await Promise.all([
    api.getTournament(found.id).catch(() => ({ ...found, team_count: 0, match_count: 0 })),
    api.listLiveMatches(found.id).catch(() => []),
  ]);

  const hasKnockout = found.type !== "LEAGUE";

  return (
    <TournamentProvider tournament={found}>
      <TournamentBanner tournament={detail} liveCount={liveMatches.length} />
      <Navigation slug={slug} hasKnockout={hasKnockout} />
      <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">{children}</div>
    </TournamentProvider>
  );
}
