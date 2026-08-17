import MockupWindow from "../MockupWindow";
import DesignCard, { type Design } from "./DesignCard";
import { site } from "@/lib/site";

/**
 * Mockup 2 — "After": the primary product-concept screen. Sidebar with
 * collections and tags; main area with a visual grid of design previews.
 */

export const LIBRARY_DESIGNS: Design[] = [
  { motif: "gnome", name: "Gnome with lantern", format: "PES", dims: "4x4", stitches: "24,318 st" },
  { motif: "poppy", name: "Poppy Bouquet", format: "PES", dims: "127 × 178 mm", stitches: "38,412 st" },
  { motif: "snowflake", name: "Lace snowflake", format: "VP3", dims: "98 × 102 mm", stitches: "12,940 st" },
  { motif: "butterfly", name: "FSL butterfly", format: "JEF", dims: "89 × 74 mm", stitches: "17,206 st" },
  { motif: "sunflower", name: "Sunflower bloom", format: "DST", dims: "110 × 108 mm", stitches: "21,554 st" },
  { motif: "cardinal", name: "Winter cardinal", format: "PES", dims: "96 × 91 mm", stitches: "19,867 st" },
  { motif: "rose", name: "Garden rose", format: "JEF", dims: "84 × 96 mm", stitches: "15,433 st" },
  { motif: "wreath", name: "Holly wreath", format: "PES", dims: "4x4", stitches: "18,092 st" },
  { motif: "bee", name: "Honey bee", format: "DST", dims: "62 × 70 mm", stitches: "9,318 st" },
  { motif: "mushroom", name: "Cottage mushroom", format: "VP3", dims: "88 × 95 mm", stitches: "14,725 st" },
  { motif: "monogramA", name: "Monogram A — floral", format: "PES", dims: "76 × 82 mm", stitches: "8,204 st" },
  { motif: "leafSpray", name: "Eucalyptus spray", format: "EXP", dims: "102 × 122 mm", stitches: "11,648 st" },
];

const SIDEBAR = {
  library: ["All Designs", "★ Favorites"],
  collections: ["Christmas", "Florals", "In-the-hoop", "Fonts"],
  tags: ["4x4", "applique", "FSL", "gnome"],
};

export default function LibraryMockup() {
  return (
    <MockupWindow title={site.name}>
      {/* Top bar */}
      <div className="flex items-center gap-3 border-b border-ink/10 bg-[#fbf9f5] px-4 py-2.5">
        <div className="flex min-w-0 flex-1 items-center gap-2 rounded-lg border border-ink/15 bg-surface px-3 py-1.5 text-sm text-faint">
          <svg viewBox="0 0 20 20" className="h-4 w-4 shrink-0" aria-hidden="true">
            <circle cx="9" cy="9" r="6" fill="none" stroke="currentColor" strokeWidth="2" />
            <path d="M13.5 13.5 L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <span className="truncate">Search your designs…</span>
        </div>
        <span className="hidden shrink-0 rounded-lg border border-ink/15 bg-surface px-3 py-1.5 text-sm text-soft md:inline">
          Recently added ▾
        </span>
      </div>

      <div className="flex">
        {/* Sidebar */}
        <nav
          aria-hidden="true"
          className="hidden w-44 shrink-0 border-r border-ink/10 bg-[#fbf9f5] px-3 py-3 text-[13px] leading-6 text-soft md:block"
        >
          <p className="text-[11px] font-bold uppercase tracking-wider text-faint">
            Library
          </p>
          <p className="mt-1 rounded bg-clay-tint px-2 py-0.5 font-semibold text-clay-dark">
            All Designs <span className="float-right text-xs">2,847</span>
          </p>
          {SIDEBAR.library.slice(1).map((item) => (
            <p key={item} className="px-2 py-0.5">{item}</p>
          ))}
          <p className="mt-3 text-[11px] font-bold uppercase tracking-wider text-faint">
            Collections
          </p>
          {SIDEBAR.collections.map((item) => (
            <p key={item} className="px-2 py-0.5">▸ {item}</p>
          ))}
          <p className="mt-3 text-[11px] font-bold uppercase tracking-wider text-faint">
            Tags
          </p>
          <p className="flex flex-wrap gap-1 px-1 py-1">
            {SIDEBAR.tags.map((tag) => (
              <span key={tag} className="rounded-full bg-linen px-2 text-xs">
                {tag}
              </span>
            ))}
          </p>
        </nav>

        {/* Grid */}
        <div className="min-w-0 flex-1 bg-surface p-3">
          <div className="mb-2 flex flex-wrap items-center gap-1 md:hidden">
            <span className="rounded-full bg-clay-tint px-2.5 py-0.5 text-xs font-semibold text-clay-dark">
              All Designs · 2,847
            </span>
            {SIDEBAR.collections.map((item) => (
              <span key={item} className="rounded-full bg-linen px-2.5 py-0.5 text-xs text-soft">
                {item}
              </span>
            ))}
          </div>
          <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-4">
            {LIBRARY_DESIGNS.map((d) => (
              <DesignCard key={d.name} design={d} />
            ))}
          </div>
        </div>
      </div>
    </MockupWindow>
  );
}
