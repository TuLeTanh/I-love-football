import { BarChart3 } from "lucide-react";
import ComingSoon from "@/components/ui/ComingSoon";

export default function StatsPage() {
  return (
    <ComingSoon
      icon={BarChart3}
      title="Tournament Stats"
      description="Top scorers, assists, clean sheets, cards and more — once player stats sync is wired up."
      milestone="Milestone 5"
    />
  );
}
