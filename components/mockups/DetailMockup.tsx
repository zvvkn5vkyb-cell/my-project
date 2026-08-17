import MockupWindow from "../MockupWindow";
import { Motif } from "./motifs";
import { site } from "@/lib/site";

/**
 * Mockup 3 — Design detail: Poppy Bouquet with full metadata, thread
 * sequence, notes, and export/convert actions.
 */

const THREADS = [
  { color: "#c94f38", label: "Red — 1147" },
  { color: "#a84a2c", label: "Rust — 1158" },
  { color: "#3a2c22", label: "Espresso — 1346" },
  { color: "#5d8450", label: "Leaf Green — 1051" },
  { color: "#4b7040", label: "Fern — 1049" },
  { color: "#e8b48d", label: "Blush — 1017" },
  { color: "#e0a72e", label: "Marigold — 1137" },
  { color: "#efe6d6", label: "Ivory — 1071" },
  { color: "#7a2e13", label: "Brick — 1181" },
];

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-wrap justify-between gap-x-3 border-b border-ink/5 py-1.5">
      <dt className="text-faint">{label}</dt>
      <dd className="min-w-0 text-right font-semibold text-ink">{value}</dd>
    </div>
  );
}

export default function DetailMockup() {
  return (
    <MockupWindow title={`${site.name} — Design details`}>
      <div className="grid gap-0 bg-surface sm:grid-cols-[minmax(0,1fr)_15rem]">
        <div className="flex min-w-0 items-center justify-center bg-[#fbf9f5] p-6">
          <Motif name="poppy" className="aspect-square h-auto w-full max-w-56" />
        </div>
        <div className="min-w-0 border-t border-ink/10 p-4 text-[13px] sm:border-l sm:border-t-0">
          <h4 className="font-display text-lg font-semibold text-ink">
            Poppy Bouquet
          </h4>
          <p className="mb-2 truncate font-mono text-[11px] text-faint">
            poppy_bouquet_5x7.PES
          </p>
          <dl>
            <Row label="Size" value={'127 × 178 mm (5" × 7")'} />
            <Row label="Stitches" value="38,412" />
            <Row label="Color changes" value="9" />
            <Row label="Format" value="PES (v6)" />
          </dl>
          <p className="mt-2 text-[11px] font-bold uppercase tracking-wider text-faint">
            Thread sequence
          </p>
          <ul className="mt-1 flex flex-wrap gap-1">
            {THREADS.map((t) => (
              <li
                key={t.label}
                className="flex items-center gap-1 rounded-full border border-ink/10 py-0.5 pl-1 pr-2 text-[10px] text-soft"
              >
                <span
                  className="h-3 w-3 rounded-full border border-ink/20"
                  style={{ backgroundColor: t.color }}
                  aria-hidden="true"
                />
                {t.label}
              </li>
            ))}
          </ul>
          <p className="mt-2 text-[11px] font-bold uppercase tracking-wider text-faint">
            Tags
          </p>
          <p className="mt-1 flex gap-1">
            <span className="rounded-full bg-linen px-2 py-0.5 text-[11px]">florals</span>
            <span className="rounded-full bg-linen px-2 py-0.5 text-[11px]">5x7</span>
          </p>
          <p className="mt-2 text-[11px] font-bold uppercase tracking-wider text-faint">
            Notes
          </p>
          <p className="mt-1 rounded-lg border border-ink/10 bg-[#fbf9f5] px-2.5 py-1.5 text-[12px] italic text-soft">
            stitched on the blue tote — looked great
          </p>
          <div className="mt-3 grid gap-1.5">
            <span className="rounded-lg bg-clay px-3 py-1.5 text-center text-[13px] font-bold text-white">
              Export to USB
            </span>
            <span className="rounded-lg border border-ink/20 px-3 py-1.5 text-center text-[13px] font-semibold text-ink">
              Convert…
            </span>
            <span className="text-center text-[12px] text-faint underline">
              Open file location
            </span>
          </div>
        </div>
      </div>
    </MockupWindow>
  );
}
