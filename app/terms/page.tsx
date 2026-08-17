import type { Metadata } from "next";
import LegalPage, { SupportEmail } from "@/components/LegalPage";
import { site } from "@/lib/site";

export const metadata: Metadata = {
  title: "Terms",
};

export default function TermsPage() {
  return (
    <LegalPage title="Terms" updated="August 2026">
      <h2>What this website is</h2>
      <p>
        This website presents {site.name}, a desktop application{" "}
        <strong>currently in development</strong>, and takes refundable{" "}
        {site.reservationPrice} founding reservations to validate demand before
        the product is built. Product screens shown on this site are concept
        mockups, labeled as such. They show what we intend to build — they are
        not screenshots of finished software.
      </p>

      <h2>What a reservation is (and isn&rsquo;t)</h2>
      <p>
        A founding reservation is a {site.reservationPrice} deposit credited
        toward the planned {site.price} one-time license at launch. It is{" "}
        <strong>not</strong> a purchase of software: nothing is downloadable
        today, and we make no guarantee of a release date. Planned features,
        formats, and compatibility described on this site are goals subject to
        development and real-machine testing, and may change before release.
      </p>
      <p>
        Your protection is the refund: reservations are fully refundable any
        time before launch on request, and refunded in full by us if the
        product doesn&rsquo;t launch. See the{" "}
        <a href="/refunds">refund policy</a>.
      </p>

      <h2>Payments</h2>
      <p>
        Payments are processed by Stripe on its hosted checkout pages, under
        Stripe&rsquo;s own terms. We never handle your card details directly.
      </p>

      <h2>Contact</h2>
      <p>
        Questions about these terms: <SupportEmail />.
      </p>
    </LegalPage>
  );
}
