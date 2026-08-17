import Link from "next/link";
import type { ReactNode } from "react";
import { site } from "@/lib/site";

/** Shared shell for the plain-English legal/trust pages. */
export default function LegalPage({
  title,
  updated,
  children,
}: {
  title: string;
  updated: string;
  children: ReactNode;
}) {
  return (
    <main className="mx-auto max-w-2xl px-5 py-16 sm:py-20">
      <p className="mb-6 rounded-xl border border-gold/30 bg-gold-tint px-4 py-3 text-base font-semibold text-gold">
        Plain-English summary — scheduled for final legal review before paid
        traffic runs to this site.
      </p>
      <h1 className="font-display text-4xl font-semibold text-ink">{title}</h1>
      <p className="mt-2 text-base text-faint">Last updated: {updated}</p>
      <div className="prose-embrary mt-8 space-y-5 text-lg leading-relaxed text-soft [&_h2]:mt-8 [&_h2]:font-display [&_h2]:text-2xl [&_h2]:font-semibold [&_h2]:text-ink [&_strong]:text-ink [&_a]:font-semibold [&_a]:text-clay [&_a]:underline [&_a]:underline-offset-4">
        {children}
      </div>
      <p className="mt-10">
        <Link
          href="/"
          className="text-lg font-semibold text-clay underline underline-offset-4"
        >
          ← Back to the {site.name} page
        </Link>
      </p>
    </main>
  );
}

export function SupportEmail() {
  return site.supportEmail ? (
    <a href={`mailto:${site.supportEmail}`}>{site.supportEmail}</a>
  ) : (
    <em>
      our support email (published here and in every payment receipt before
      paid traffic begins)
    </em>
  );
}
