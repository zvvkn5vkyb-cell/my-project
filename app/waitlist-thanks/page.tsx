import type { Metadata } from "next";
import WaitlistThanksContent from "./WaitlistThanksContent";

export const metadata: Metadata = {
  title: "You're on the list",
  robots: { index: false, follow: false },
};

export default function WaitlistThanksPage() {
  return <WaitlistThanksContent />;
}
