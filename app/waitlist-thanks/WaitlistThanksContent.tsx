"use client";

import Link from "next/link";
import { useEffect } from "react";
import { site } from "@/lib/site";
import { trackOncePerSession } from "@/lib/analytics";
import { getStoredUtms } from "@/lib/utm";

/**
 * Optional waitlist confirmation page. Point your form provider's
 * "redirect after submit" setting here so waitlist_signup is measurable.
 * (Without the redirect, only waitlist_click is tracked.)
 */
export default function WaitlistThanksContent() {
  useEffect(() => {
    trackOncePerSession("waitlist_signup", getStoredUtms());
  }, []);

  return (
    <main className="mx-auto max-w-2xl px-5 py-16 sm:py-24">
      <p className="text-base font-bold uppercase tracking-widest text-clay">
        Launch list
      </p>
      <h1 className="mt-3 font-display text-4xl font-semibold leading-tight text-ink sm:text-5xl">
        You&rsquo;re on the list.
      </h1>
      <p className="mt-6 text-xl leading-relaxed text-soft">
        Thanks — we&rsquo;ll email you when {site.name} launches, and only
        about {site.name}. Remember: it&rsquo;s still in development, so there
        is nothing to download yet.
      </p>
      <p className="mt-6 text-xl leading-relaxed text-soft">
        Want first access and the {site.balanceDue} founding price instead? A{" "}
        {site.reservationPrice} refundable reservation holds your spot.
      </p>
      <p className="mt-8">
        <Link
          href="/#pricing"
          className="inline-flex min-h-14 items-center rounded-xl bg-clay px-8 py-3.5 text-lg font-bold text-white shadow-card hover:bg-clay-dark"
        >
          See the founding reservation
        </Link>
      </p>
      <p className="mt-8">
        <Link href="/" className="text-lg font-semibold text-clay underline underline-offset-4">
          ← Back to the {site.name} page
        </Link>
      </p>
    </main>
  );
}
