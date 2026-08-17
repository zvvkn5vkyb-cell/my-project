import type { Metadata } from "next";
import LegalPage, { SupportEmail } from "@/components/LegalPage";
import { site } from "@/lib/site";

export const metadata: Metadata = {
  title: "Privacy",
};

export default function PrivacyPage() {
  return (
    <LegalPage title="Privacy" updated="August 2026">
      <p>
        This website exists to validate interest in {site.name}, a desktop
        application currently in development. We collect as little as possible.
      </p>

      <h2>What this website collects</h2>
      <p>
        <strong>Anonymous usage analytics.</strong> We use a privacy-focused
        analytics service (Plausible) to count page views and button clicks in
        aggregate — including which ad brought a visitor here (UTM tags). It
        does not use cookies and does not build personal profiles.
      </p>
      <p>
        <strong>Payment details — handled by Stripe, not us.</strong> If you
        place a reservation, checkout happens on Stripe&rsquo;s secure hosted
        page. Stripe processes your card details; we never see or store your
        card number. We receive your name, email address, and payment
        confirmation so we can honor (and refund) your reservation. See{" "}
        <a href="https://stripe.com/privacy">Stripe&rsquo;s privacy policy</a>.
      </p>
      <p>
        <strong>Your email address, if you join the launch list.</strong> The
        signup form is hosted by our email-list provider and is used only to
        email you about {site.name}. Every email includes an unsubscribe link.
      </p>

      <h2>What we don&rsquo;t do</h2>
      <p>
        We don&rsquo;t sell or share your information for advertising. We
        don&rsquo;t run third-party ad trackers on this site. And when the
        product exists, its core promise applies here too: your embroidery
        designs are yours — the app is being designed so they never touch our
        servers.
      </p>

      <h2>Your choices</h2>
      <p>
        Want your email removed, your reservation refunded, or a copy of what
        little we hold about you? Email <SupportEmail /> and we&rsquo;ll take
        care of it.
      </p>
    </LegalPage>
  );
}
