import type { Metadata } from "next";
import LegalPage, { SupportEmail } from "@/components/LegalPage";
import { site } from "@/lib/site";

export const metadata: Metadata = {
  title: "Refund policy",
};

export default function RefundsPage() {
  return (
    <LegalPage title="Refund policy" updated="August 2026">
      <p>
        <strong>{site.name} is software in development.</strong> This website
        takes {site.reservationPrice} founding reservations toward a planned{" "}
        {site.price} one-time license. No software is delivered today.
      </p>

      <h2>Your reservation is fully refundable before launch</h2>
      <p>
        You can request a refund of your {site.reservationPrice} reservation{" "}
        <strong>any time before the product launches, for any reason</strong>.
        No questions asked.
      </p>

      <h2>How to request a refund</h2>
      <p>
        Email <SupportEmail /> from the address you used at checkout (or
        include your receipt number). That&rsquo;s it — there is no form and
        nothing to justify. We process the refund through Stripe, our payment
        provider, back to your original payment method.
      </p>
      <p>
        To be accurate rather than impressive: refunds are{" "}
        <strong>issued by a person, not by an automated system</strong>. We aim
        to issue them within 2 business days of your email; once issued, banks
        typically post the money back within 5–10 business days.
      </p>

      <h2>If we decide not to launch</h2>
      <p>
        If {site.name} does not launch, <strong>we will refund every
        reservation in full</strong>, to the original payment method, without
        you needing to ask. We initiate those refunds from our side and will
        email you when yours is issued.
      </p>

      <h2>After launch</h2>
      <p>
        At launch, your reservation is credited toward the {site.price} license
        price (you&rsquo;d pay {site.balanceDue}). Refund terms for the
        launched product will be published before anyone pays the balance.
      </p>
    </LegalPage>
  );
}
