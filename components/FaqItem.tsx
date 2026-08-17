"use client";

import type { ReactNode } from "react";
import { track } from "@/lib/analytics";
import { getStoredUtms } from "@/lib/utm";

/**
 * One FAQ entry. Uses native <details>/<summary> for built-in keyboard and
 * screen-reader support; fires faq_open (with the question label) on open.
 */
export default function FaqItem({
  question,
  children,
}: {
  question: string;
  children: ReactNode;
}) {
  return (
    <details
      className="group rounded-xl border border-ink/10 bg-surface shadow-card"
      onToggle={(e) => {
        if ((e.target as HTMLDetailsElement).open) {
          track("faq_open", { question, ...getStoredUtms() });
        }
      }}
    >
      <summary className="flex min-h-14 cursor-pointer items-center justify-between gap-4 px-5 py-4 text-lg font-bold text-ink sm:px-6">
        <span>{question}</span>
        <svg
          viewBox="0 0 20 20"
          className="faq-chevron h-5 w-5 shrink-0 text-clay transition-transform"
          aria-hidden="true"
        >
          <path
            d="M4 7 L10 13 L16 7"
            fill="none"
            stroke="currentColor"
            strokeWidth="2.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </summary>
      <div className="px-5 pb-5 text-lg leading-relaxed text-soft sm:px-6">
        {children}
      </div>
    </details>
  );
}
