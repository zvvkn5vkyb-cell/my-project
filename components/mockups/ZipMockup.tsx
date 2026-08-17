import MockupWindow from "../MockupWindow";
import { Motif, type MotifName } from "./motifs";
import { site } from "@/lib/site";

/**
 * Mockup 5 — ZIP browsing: mega-bundle-2019.zip shown as a visual grid,
 * with nothing extracted.
 */

const ZIP_CONTENTS: MotifName[] = [
  "snowflake",
  "gnome",
  "wreath",
  "cardinal",
  "stocking",
  "ornament",
  "santaHat",
  "poinsettia",
  "rose",
  "sunflower",
  "butterfly",
  "bee",
];

export default function ZipMockup() {
  return (
    <MockupWindow title={`${site.name} — Browsing a ZIP`}>
      <div className="grid bg-surface sm:grid-cols-[13rem_1fr]">
        <div className="border-b border-ink/10 bg-[#fbf9f5] p-3 text-[13px] sm:border-b-0 sm:border-r">
          <p className="mb-1.5 text-[11px] font-bold uppercase tracking-wider text-faint">
            Downloads
          </p>
          <ul className="space-y-0.5 font-mono text-[12px] text-soft">
            <li className="truncate rounded px-2 py-1">download(27).zip</li>
            <li className="truncate rounded border-2 border-clay/50 bg-clay-tint px-2 py-1 font-bold text-clay-dark">
              mega-bundle-2019.zip
            </li>
            <li className="truncate rounded px-2 py-1">FSL-butterfly-set.zip</li>
            <li className="truncate rounded px-2 py-1">bday-font-BX.zip</li>
          </ul>
        </div>
        <div className="p-3">
          <p className="mb-2 inline-flex items-center gap-1.5 rounded-full bg-sage-tint px-3 py-1 text-xs font-semibold text-sage">
            <svg viewBox="0 0 16 16" className="h-3.5 w-3.5" aria-hidden="true">
              <path d="M2 8.5 L6 12.5 L14 3.5" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
            </svg>
            Browsing inside ZIP — nothing extracted
          </p>
          <div className="grid grid-cols-3 gap-2 sm:grid-cols-4">
            {ZIP_CONTENTS.map((m) => (
              <div
                key={m}
                className="flex aspect-square items-center justify-center rounded-lg border border-ink/10 bg-[#fbf9f5] p-3 sm:p-5"
              >
                <Motif name={m} className="h-full w-full" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </MockupWindow>
  );
}
