import { Network } from "lucide-react";
import ComingSoon from "@/components/ui/ComingSoon";

export default function KnockoutPage() {
  return (
    <ComingSoon
      icon={Network}
      title="Knockout Bracket"
      description="Responsive bracket tree (horizontal on desktop, vertical on mobile) from Round of 32 through to the Final."
      milestone="Milestone 4"
    />
  );
}
