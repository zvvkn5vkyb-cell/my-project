import { Motif, type MotifName } from "./motifs";

export type Design = {
  motif: MotifName;
  name: string;
  format: "PES" | "DST" | "JEF" | "VP3" | "EXP" | "XXX";
  dims: string;
  stitches?: string;
};

const FORMAT_COLORS: Record<Design["format"], string> = {
  PES: "bg-clay-tint text-clay-dark",
  DST: "bg-sky-tint text-sky-deep",
  JEF: "bg-sage-tint text-sage",
  VP3: "bg-gold-tint text-gold",
  EXP: "bg-linen text-soft",
  XXX: "bg-linen text-soft",
};

export default function DesignCard({
  design,
  compact = false,
}: {
  design: Design;
  compact?: boolean;
}) {
  return (
    <div className="overflow-hidden rounded-lg border border-ink/10 bg-surface">
      <div className="flex aspect-square items-center justify-center bg-[#fbf9f5] p-2">
        <Motif name={design.motif} className="h-full w-full max-h-24" />
      </div>
      <div className={`border-t border-ink/10 px-2 ${compact ? "py-1" : "py-1.5"}`}>
        <p className="truncate text-[11px] font-semibold leading-tight text-ink">
          {design.name}
        </p>
        <p className="mt-0.5 flex items-center gap-1 text-[10px] text-soft">
          <span
            className={`rounded px-1 py-px font-bold ${FORMAT_COLORS[design.format]}`}
          >
            {design.format}
          </span>
          <span className="truncate">{design.dims}</span>
          {!compact && design.stitches && (
            <span className="ml-auto hidden truncate sm:inline">
              {design.stitches}
            </span>
          )}
        </p>
      </div>
    </div>
  );
}
