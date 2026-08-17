"use client";

import { useState } from "react";
import { site } from "@/lib/site";
import { track } from "@/lib/analytics";
import { getStoredUtms } from "@/lib/utm";

/**
 * Secondary CTA: the free launch list, hosted by an external form provider
 * (MailerLite / Tally / etc.) configured via NEXT_PUBLIC_WAITLIST_URL.
 * We track the click here; the completed signup (waitlist_signup) fires on
 * /waitlist-thanks when the form is configured to redirect there.
 */
export default function WaitlistLink({
  placement,
  className = "",
  children = "Join the free launch list",
}: {
  placement: string;
  className?: string;
  children?: React.ReactNode;
}) {
  const [showNotice, setShowNotice] = useState(false);
  const configured = Boolean(site.waitlistUrl);

  const baseClass =
    className ||
    "text-lg font-semibold text-clay underline decoration-2 underline-offset-4 hover:text-clay-dark";

  if (configured) {
    return (
      <a
        href={site.waitlistUrl}
        target="_blank"
        rel="noopener noreferrer"
        onClick={() => track("waitlist_click", { placement, ...getStoredUtms() })}
        className={baseClass}
      >
        {children}
      </a>
    );
  }

  return (
    <span className="inline-block">
      <button
        type="button"
        onClick={() => {
          track("waitlist_click", { placement, ...getStoredUtms() });
          setShowNotice(true);
        }}
        className={baseClass}
      >
        {children}
      </button>
      {showNotice && (
        <span
          role="alert"
          className="mt-2 block max-w-md rounded-xl border-2 border-gold/40 bg-gold-tint px-4 py-3 text-base font-normal text-gold"
        >
          <strong>The launch list isn&rsquo;t connected yet.</strong> Set{" "}
          <code className="font-mono text-sm">NEXT_PUBLIC_WAITLIST_URL</code>{" "}
          to your signup form&rsquo;s link.
        </span>
      )}
    </span>
  );
}
