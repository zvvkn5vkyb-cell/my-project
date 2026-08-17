import ConceptBadge from "../ConceptBadge";
import { Motif } from "./motifs";
import { site } from "@/lib/site";

/**
 * Mockup 7 — Local-first diagram: cloud upload crossed out on the left;
 * everything inside one computer on the right.
 */

function Laptop({ children, dim = false }: { children?: React.ReactNode; dim?: boolean }) {
  return (
    <div className={dim ? "opacity-60" : ""}>
      <div className="mx-auto w-36 rounded-t-lg border-2 border-ink/30 bg-surface p-1.5 sm:w-44">
        <div className="flex h-20 items-center justify-center overflow-hidden rounded bg-[#fbf9f5] sm:h-24">
          {children}
        </div>
      </div>
      <div className="mx-auto h-2 w-44 rounded-b-lg bg-ink/25 sm:w-52" />
    </div>
  );
}

export default function PrivacyDiagram() {
  return (
    <div className="relative grid gap-6 overflow-hidden rounded-2xl border border-ink/10 bg-surface p-6 shadow-card sm:grid-cols-2 sm:gap-4 sm:p-8">
      <ConceptBadge className="absolute right-4 top-4 inline-block" />

      {/* The cloud way — crossed out */}
      <div className="flex flex-col items-center pt-8 text-center sm:pt-6">
        <p className="mb-4 text-sm font-bold uppercase tracking-wider text-faint">
          The cloud way — not {site.name}
        </p>
        <div className="flex items-center gap-2 opacity-70">
          <Laptop dim>
            <span className="font-mono text-[10px] text-faint">your designs</span>
          </Laptop>
          <div className="flex flex-col items-center px-1 text-faint">
            <span className="text-[10px] font-bold uppercase tracking-wide">upload</span>
            <span aria-hidden className="text-xl">→</span>
          </div>
          <div className="relative">
            <svg viewBox="0 0 80 52" className="h-14 w-20 text-faint" aria-hidden="true">
              <path
                d="M20 44 a12 12 0 0 1 -2 -24 a16 16 0 0 1 31 -5 a11 11 0 0 1 12 29 z"
                fill="#e9e2d4"
                stroke="currentColor"
                strokeWidth="2"
              />
            </svg>
            <p className="mt-1 text-center text-[10px] font-semibold text-faint">
              their server
            </p>
            <svg
              viewBox="0 0 100 100"
              className="absolute -left-2 -top-4 h-20 w-24 text-clay"
              aria-hidden="true"
            >
              <path d="M8 8 L92 92 M92 8 L8 92" stroke="currentColor" strokeWidth="7" strokeLinecap="round" />
            </svg>
          </div>
        </div>
        <p className="mt-4 text-base text-soft">
          Your collection lives on someone else&rsquo;s computer — usually for
          a monthly fee.
        </p>
      </div>

      {/* The local way */}
      <div className="flex flex-col items-center border-t border-ink/10 pt-6 text-center sm:border-l sm:border-t-0 sm:pl-4">
        <p className="mb-4 text-sm font-bold uppercase tracking-wider text-sage">
          The {site.name} way
        </p>
        <Laptop>
          <div className="grid grid-cols-4 gap-1 p-1.5">
            {(["poppy", "snowflake", "gnome", "butterfly", "sunflower", "rose", "cardinal", "bee"] as const).map(
              (m) => (
                <span key={m} className="flex h-5 w-6 items-center justify-center rounded-sm bg-surface sm:h-6 sm:w-7">
                  <Motif name={m} className="h-4 w-4 sm:h-5 sm:w-5" />
                </span>
              )
            )}
          </div>
        </Laptop>
        <p className="mt-2 inline-block rounded-full bg-sage-tint px-3 py-0.5 text-sm font-bold text-sage">
          Everything happens here.
        </p>
        <p className="mt-3 text-base text-soft">
          Scanning, previews, search, and conversion are all designed to run on
          your own computer.
        </p>
      </div>

      <p className="col-span-full border-t border-ink/10 pt-4 text-center font-display text-xl font-semibold text-ink sm:text-2xl">
        Your designs stay on your computer.
      </p>
    </div>
  );
}
