"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { site } from "@/lib/site";
import { track, trackOncePerSession } from "@/lib/analytics";
import { getStoredUtms } from "@/lib/utm";

/**
 * Stripe Payment Link success page.
 *
 * reservation_complete attribution (documented in README): the Payment Link's
 * success URL points here, so landing on /thank-you after checkout is our
 * completion signal. The event fires once per browser session (sessionStorage
 * guard) with the visitor's stored UTM props attached. Ground truth for the
 * decision metric is always the Stripe dashboard's payment list; this event
 * exists so Plausible can break completions down by ad source.
 */
export default function ThankYouContent() {
  const [platform, setPlatform] = useState<string | null>(null);

  useEffect(() => {
    trackOncePerSession("reservation_complete", getStoredUtms());
  }, []);

  const answerPlatform = (choice: "Windows" | "Mac") => {
    track("platform_answer", { platform: choice, ...getStoredUtms() });
    setPlatform(choice);
  };

  return (
    <main className="mx-auto max-w-2xl px-5 py-16 sm:py-24">
      <p className="text-base font-bold uppercase tracking-widest text-clay">
        Reservation received
      </p>
      <h1 className="mt-3 font-display text-4xl font-semibold leading-tight text-ink sm:text-5xl">
        Thank you — you&rsquo;re a founding customer.
      </h1>
      <p className="mt-6 text-xl leading-relaxed text-soft">
        Your {site.reservationPrice} founding reservation for {site.name} is
        in. That takes real trust in something that doesn&rsquo;t exist yet,
        and we don&rsquo;t take it lightly.
      </p>

      <div className="mt-8 rounded-2xl border-2 border-ink/15 bg-surface p-6 shadow-card sm:p-8">
        <h2 className="font-display text-2xl font-semibold text-ink">
          What happens now
        </h2>
        <ul className="mt-4 space-y-3 text-lg leading-relaxed text-soft">
          <li>
            • <strong className="text-ink">{site.name} is still in development</strong> —
            there is no software to download today.
          </li>
          <li>
            • Your {site.reservationPrice} is{" "}
            <strong className="text-ink">
              credited toward the {site.price} launch price
            </strong>
            , so you&rsquo;d pay {site.balanceDue} at launch.
          </li>
          <li>
            • You&rsquo;ll get{" "}
            <strong className="text-ink">first access</strong> when it ships,
            and we&rsquo;ll email progress updates — no spam.
          </li>
          <li>
            • Changed your mind?{" "}
            <strong className="text-ink">
              Email us any time before launch for a full refund
            </strong>
            , no questions asked. If we decide not to launch, we&rsquo;ll
            refund every reservation in full — we initiate those ourselves, so
            you won&rsquo;t have to chase us.{" "}
            <a href="/refunds" className="font-semibold text-clay underline underline-offset-4">
              Refund policy
            </a>
          </li>
        </ul>
        {site.supportEmail ? (
          <p className="mt-4 text-lg text-soft">
            Refunds &amp; questions:{" "}
            <a
              href={`mailto:${site.supportEmail}`}
              className="font-semibold text-clay underline underline-offset-4"
            >
              {site.supportEmail}
            </a>
          </p>
        ) : (
          <p className="mt-4 text-lg text-soft">
            Refund and support contact details are also in your payment
            receipt.
          </p>
        )}
      </div>

      <div className="mt-8 rounded-2xl border border-ink/10 bg-linen/60 p-6 sm:p-8">
        <h2 className="font-display text-2xl font-semibold text-ink">
          One quick question (optional)
        </h2>
        <p className="mt-2 text-lg text-soft">
          Which computer would you run {site.name} on? Your answer directly
          shapes what we build first.
        </p>
        {platform ? (
          <p className="mt-4 rounded-xl bg-sage-tint px-4 py-3 text-lg font-semibold text-sage" role="status">
            Noted: {platform}. Thank you — that genuinely helps.
          </p>
        ) : (
          <div className="mt-4 flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() => answerPlatform("Windows")}
              className="min-h-14 rounded-xl border-2 border-clay px-8 py-3 text-lg font-bold text-clay hover:bg-clay-tint"
            >
              Windows
            </button>
            <button
              type="button"
              onClick={() => answerPlatform("Mac")}
              className="min-h-14 rounded-xl border-2 border-clay px-8 py-3 text-lg font-bold text-clay hover:bg-clay-tint"
            >
              Mac
            </button>
          </div>
        )}
        {site.platformFormUrl && (
          <p className="mt-4 text-lg text-soft">
            Have another minute?{" "}
            <a
              href={site.platformFormUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="font-semibold text-clay underline underline-offset-4"
            >
              Tell us about your machine and collection
            </a>{" "}
            — it decides which formats we test first.
          </p>
        )}
      </div>

      <p className="mt-10">
        <Link href="/" className="text-lg font-semibold text-clay underline underline-offset-4">
          ← Back to the {site.name} page
        </Link>
      </p>
    </main>
  );
}
