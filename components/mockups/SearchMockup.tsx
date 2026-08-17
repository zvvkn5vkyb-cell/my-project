import MockupWindow from "../MockupWindow";
import DesignCard, { type Design } from "./DesignCard";
import { site } from "@/lib/site";

/**
 * Mockup 4 — Search: "christmas red 4x4" filtering the library live.
 */

const RESULTS: Design[] = [
  { motif: "santaHat", name: "Santa hat", format: "PES", dims: "4x4" },
  { motif: "cardinal", name: "Winter cardinal", format: "PES", dims: "4x4" },
  { motif: "poinsettia", name: "Poinsettia bloom", format: "JEF", dims: "4x4" },
  { motif: "gnome", name: "Gnome with lantern", format: "PES", dims: "4x4" },
  { motif: "ornament", name: "Zigzag ornament", format: "VP3", dims: "4x4" },
  { motif: "stocking", name: "Striped stocking", format: "DST", dims: "4x4" },
];

export default function SearchMockup() {
  return (
    <MockupWindow title={`${site.name} — Search`}>
      <div className="flex items-center gap-3 border-b border-ink/10 bg-[#fbf9f5] px-4 py-2.5">
        <div className="flex min-w-0 flex-1 items-center gap-2 rounded-lg border-2 border-clay/50 bg-surface px-3 py-1.5 text-sm">
          <svg viewBox="0 0 20 20" className="h-4 w-4 shrink-0 text-faint" aria-hidden="true">
            <circle cx="9" cy="9" r="6" fill="none" stroke="currentColor" strokeWidth="2" />
            <path d="M13.5 13.5 L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <span className="truncate font-semibold text-ink">
            christmas red 4x4<span aria-hidden className="animate-pulse font-normal text-faint">|</span>
          </span>
        </div>
      </div>
      <div className="bg-surface p-3">
        <p className="mb-2 px-1 text-xs font-semibold text-soft">
          6 designs match
        </p>
        <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3">
          {RESULTS.map((d) => (
            <DesignCard key={d.name} design={d} compact />
          ))}
        </div>
      </div>
    </MockupWindow>
  );
}
