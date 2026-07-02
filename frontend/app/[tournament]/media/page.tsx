import { Newspaper } from "lucide-react";
import ComingSoon from "@/components/ui/ComingSoon";

export default function MediaPage() {
  return (
    <ComingSoon
      icon={Newspaper}
      title="Media"
      description="Curated news from RSS / News API — title, thumbnail, source and published date. Click through to the original article."
      milestone="Milestone 5"
    />
  );
}
