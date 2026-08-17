"use client";

import { useState } from "react";
import { site } from "@/lib/site";
import { track } from "@/lib/analytics";
import { buildReservationUrl, getStoredUtms } from "@/lib/utm";

/**
 * The primary reservation CTA.
 *
 * - With NEXT_PUBLIC_RESERVATION_URL configured: fires reserve_click +
 *   checkout_start, then navigates to the hosted checkout (Stripe Payment
 *   Link), carrying a UTM-derived client_reference_id.
 * - Without it: shows an unmissable "checkout not connected" notice instead
 *   of failing silently, plus a persistent dev badge under the button.
 */
export default function ReserveButton({
  placement,
  isHero = false,
  className = "",
}: {
  placement: string;
  isHero?: boolean;
  className?: string;
}) {
  const [showNotice, setShowNotice] = useState(false);
  const configured = Boolean(site.reservationUrl);

  const handleClick = () => {
    const props = { placement, ...getStoredUtms() };
    if (isHero) track("hero_cta_click", props);
    track("reserve_click", props);
    if (!configured) {
      setShowNotice(true);
      return;
    }
    track("checkout_start", props);
    window.location.assign(buildReservationUrl(site.reservationUrl));
  };

  return (
    <div className={className}>
      <button
        type="button"
        onClick={handleClick}
        className="inline-flex min-h-14 w-full items-center justify-center rounded-xl bg-clay px-8 py-3.5 text-lg font-bold text-white shadow-card transition-colors hover:bg-clay-dark sm:w-auto"
      >
        Reserve your copy — {site.reservationPrice} refundable
      </button>
      {!configured && (
        <p className="mt-2 inline-block rounded-md bg-gold-tint px-2.5 py-1 text-sm font-semibold text-gold">
          Preview mode — checkout not connected yet
        </p>
      )}
      {showNotice && (
        <div
          role="alert"
          className="mt-3 max-w-md rounded-xl border-2 border-gold/40 bg-gold-tint px-4 py-3 text-base text-gold"
        >
          <strong>Checkout isn&rsquo;t connected yet.</strong> This is a
          preview build — set <code className="font-mono text-sm">NEXT_PUBLIC_RESERVATION_URL</code>{" "}
          to your Stripe Payment Link to take real reservations.
        </div>
      )}
    </div>
  );
}
