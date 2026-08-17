import MockupWindow from "../MockupWindow";
import { Motif } from "./motifs";
import { site } from "@/lib/site";

/**
 * Mockup 6 — Conversion: a calm, honest PES → JEF dialog, plus the DST
 * color-limitation note. No unsupported compatibility promises.
 */

export default function ConvertMockup() {
  return (
    <div className="space-y-4">
      <MockupWindow title={`${site.name} — Convert design`}>
        <div className="bg-surface p-4 sm:p-5">
          <div className="flex items-center gap-3">
            <div className="flex h-16 w-16 shrink-0 items-center justify-center rounded-lg border border-ink/10 bg-[#fbf9f5] p-1.5">
              <Motif name="snowflake" className="h-full w-full" />
            </div>
            <div className="min-w-0 text-sm">
              <p className="font-semibold text-ink">Convert design</p>
              <p className="truncate font-mono text-[12px] text-faint">
                snowman.PES · 4x4 · 21,204 st · 6 colors
              </p>
            </div>
          </div>
          <div className="mt-4 grid gap-2 text-sm sm:grid-cols-2">
            <div>
              <p className="mb-1 text-[11px] font-bold uppercase tracking-wider text-faint">
                Convert to
              </p>
              <p className="rounded-lg border border-ink/20 bg-surface px-3 py-2 font-semibold text-ink">
                JEF — Janome ▾
              </p>
            </div>
            <div className="min-w-0">
              <p className="mb-1 text-[11px] font-bold uppercase tracking-wider text-faint">
                Save copy to
              </p>
              <p className="truncate rounded-lg border border-ink/20 bg-surface px-3 py-2 font-mono text-[12px] text-soft">
                E:\For the machine\
              </p>
            </div>
          </div>
          <div className="mt-4 flex gap-2.5 rounded-lg border border-sky-deep/20 bg-sky-tint px-3.5 py-3 text-[13px] leading-snug text-sky-deep">
            <span aria-hidden className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 border-current text-[11px] font-bold">
              i
            </span>
            <p>
              JEF stores hoop size differently than PES. We&rsquo;ll set the
              closest Janome hoop (110 × 110). Colors and stitches carry over.
              Your original file is not changed.
            </p>
          </div>
          <div className="mt-4 flex justify-end gap-2 text-sm">
            <span className="rounded-lg border border-ink/20 px-4 py-1.5 font-semibold text-soft">
              Cancel
            </span>
            <span className="rounded-lg bg-clay px-4 py-1.5 font-bold text-white">
              Convert
            </span>
          </div>
        </div>
      </MockupWindow>

      <div className="flex gap-2.5 rounded-xl border border-gold/25 bg-gold-tint px-4 py-3.5 text-[15px] leading-snug text-gold shadow-card">
        <span aria-hidden className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 border-current text-[11px] font-bold">
          i
        </span>
        <p>
          <strong>Example — converting to DST:</strong> &ldquo;Heads up: DST
          doesn&rsquo;t store true thread colors — your machine will show
          stops, not colors. This is a limitation of the DST format
          itself.&rdquo;
        </p>
      </div>
    </div>
  );
}
