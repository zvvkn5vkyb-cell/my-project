import type { CSSProperties } from "react";

/**
 * Lightweight "stitched design" motifs, drawn as inline SVG.
 *
 * These stand in for embroidery-design previews inside the product-concept
 * mockups. The dashed strokes and layered fills suggest thread and satin
 * stitching without shipping any images — the whole library is a few KB.
 */

type Stroke = {
  stroke: string;
  strokeWidth: number;
  strokeDasharray: string;
  strokeLinecap: "round";
  fill: "none";
};

/** Satin-stitch style outline. */
const st = (stroke: string, strokeWidth = 2.2): Stroke => ({
  stroke,
  strokeWidth,
  strokeDasharray: "2.6 2",
  strokeLinecap: "round",
  fill: "none",
});

/** Running-stitch style (longer dashes). */
const run = (stroke: string, strokeWidth = 1.8): Stroke => ({
  stroke,
  strokeWidth,
  strokeDasharray: "4 2.6",
  strokeLinecap: "round",
  fill: "none",
});

const Poppy = (
  <g>
    <path d="M38 92 C40 74 44 62 50 50" {...run("#4b7040", 2.4)} />
    <path d="M62 92 C60 78 58 68 60 56" {...run("#4b7040", 2.4)} />
    <path d="M50 92 C50 80 48 72 44 64" {...run("#4b7040", 2.4)} />
    <path d="M40 78 C32 74 28 68 27 62 C34 64 39 68 42 73 Z" fill="#5d8450" />
    <path d="M40 78 C32 74 28 68 27 62 C34 64 39 68 42 73 Z" {...st("#436339", 1.6)} />
    <circle cx="50" cy="38" r="15" fill="#c94f38" />
    <circle cx="50" cy="38" r="15" {...st("#9a3c1e")} />
    <circle cx="50" cy="38" r="6" fill="#3a2c22" />
    <circle cx="68" cy="50" r="11" fill="#d96a4e" />
    <circle cx="68" cy="50" r="11" {...st("#a84a2c")} />
    <circle cx="68" cy="50" r="4.5" fill="#3a2c22" />
    <circle cx="33" cy="52" r="9" fill="#b74430" />
    <circle cx="33" cy="52" r="9" {...st("#8d3319")} />
    <circle cx="33" cy="52" r="3.5" fill="#3a2c22" />
  </g>
);

const Sunflower = (
  <g>
    {Array.from({ length: 12 }).map((_, i) => (
      <ellipse
        key={i}
        cx="50"
        cy="24"
        rx="7"
        ry="14"
        fill={i % 2 ? "#e0a72e" : "#c98f1d"}
        transform={`rotate(${i * 30} 50 50)`}
      />
    ))}
    <circle cx="50" cy="50" r="14" fill="#6b4a26" />
    <circle cx="50" cy="50" r="14" {...st("#4c3418")} />
    <circle cx="50" cy="50" r="8" {...st("#8a6532", 1.4)} />
  </g>
);

const Gnome = (
  <g>
    <path d="M50 8 C64 20 68 32 68 42 L32 42 C32 32 36 20 50 8 Z" fill="#b74430" />
    <path d="M50 8 C64 20 68 32 68 42 L32 42 C32 32 36 20 50 8 Z" {...st("#8d3319")} />
    <rect x="28" y="40" width="44" height="7" rx="3.5" fill="#8d3319" />
    <path d="M34 47 C32 66 38 84 50 88 C62 84 68 66 66 47 Z" fill="#efe6d6" />
    <path d="M34 47 C32 66 38 84 50 88 C62 84 68 66 66 47 Z" {...st("#c9b998")} />
    <path d="M43 52 C42 64 45 74 50 80" {...run("#c9b998", 1.6)} />
    <path d="M57 52 C58 64 55 74 50 80" {...run("#c9b998", 1.6)} />
    <circle cx="50" cy="50" r="6" fill="#e8b48d" />
    <circle cx="50" cy="50" r="6" {...st("#c08b60", 1.4)} />
    <rect x="72" y="58" width="10" height="13" rx="2" fill="#e0a72e" />
    <rect x="72" y="58" width="10" height="13" rx="2" {...st("#8a6532", 1.6)} />
    <path d="M73 58 C73 52 81 52 81 58" {...st("#8a6532", 1.6)} />
    <circle cx="77" cy="64" r="2.6" fill="#fdf3d8" />
  </g>
);

const Snowflake = (
  <g>
    {Array.from({ length: 6 }).map((_, i) => (
      <g key={i} transform={`rotate(${i * 60} 50 50)`}>
        <path d="M50 50 L50 14" {...st("#5b87a6", 2.4)} />
        <path d="M50 24 L42 16 M50 24 L58 16" {...st("#5b87a6", 2)} />
        <path d="M50 36 L44 30 M50 36 L56 30" {...st("#7ba3bd", 1.8)} />
      </g>
    ))}
    <circle cx="50" cy="50" r="5" fill="#33566e" />
  </g>
);

const Butterfly = (
  <g>
    <path d="M48 50 C28 26 10 30 14 48 C17 60 34 62 48 56 Z" fill="#7b5ea6" />
    <path d="M48 50 C28 26 10 30 14 48 C17 60 34 62 48 56 Z" {...st("#5a4380")} />
    <path d="M52 50 C72 26 90 30 86 48 C83 60 66 62 52 56 Z" fill="#7b5ea6" />
    <path d="M52 50 C72 26 90 30 86 48 C83 60 66 62 52 56 Z" {...st("#5a4380")} />
    <path d="M48 58 C36 66 28 78 36 82 C42 84 47 74 49 62 Z" fill="#a284c9" />
    <path d="M48 58 C36 66 28 78 36 82 C42 84 47 74 49 62 Z" {...st("#5a4380", 1.8)} />
    <path d="M52 58 C64 66 72 78 64 82 C58 84 53 74 51 62 Z" fill="#a284c9" />
    <path d="M52 58 C64 66 72 78 64 82 C58 84 53 74 51 62 Z" {...st("#5a4380", 1.8)} />
    <circle cx="30" cy="46" r="4" fill="#efe6d6" />
    <circle cx="70" cy="46" r="4" fill="#efe6d6" />
    <ellipse cx="50" cy="58" rx="4" ry="14" fill="#3a2c22" />
    <path d="M48 44 C44 36 38 32 34 32 M52 44 C56 36 62 32 66 32" {...run("#3a2c22", 1.6)} />
  </g>
);

const Cardinal = (
  <g>
    <path d="M18 84 L88 76" {...run("#6b4a26", 2.4)} />
    <path d="M38 76 C30 62 32 44 46 38 L54 22 L60 36 C74 38 80 52 76 64 C72 76 56 82 38 76 Z" fill="#c0392b" />
    <path d="M38 76 C30 62 32 44 46 38 L54 22 L60 36 C74 38 80 52 76 64 C72 76 56 82 38 76 Z" {...st("#8d2317")} />
    <path d="M50 40 C56 38 62 40 64 46 C58 48 52 46 50 40 Z" fill="#3a2c22" />
    <circle cx="62" cy="42" r="2.2" fill="#efe6d6" />
    <path d="M64 46 L74 48 L64 51 Z" fill="#e0a72e" />
    <path d="M40 60 C46 58 54 58 60 62" {...run("#8d2317", 1.8)} />
    <path d="M38 76 C30 80 24 80 20 78" {...st("#8d2317", 2)} />
  </g>
);

const SantaHat = (
  <g>
    <path d="M26 62 C28 36 44 18 66 18 C58 30 56 44 58 58 Z" fill="#c0392b" />
    <path d="M26 62 C28 36 44 18 66 18 C58 30 56 44 58 58 Z" {...st("#8d2317")} />
    <path d="M36 40 C40 32 48 26 56 24" {...run("#e2685c", 1.8)} />
    <rect x="20" y="58" width="46" height="14" rx="7" fill="#f4ede1" />
    <rect x="20" y="58" width="46" height="14" rx="7" {...st("#cbbc9d", 1.8)} />
    <circle cx="70" cy="22" r="8" fill="#f4ede1" />
    <circle cx="70" cy="22" r="8" {...st("#cbbc9d", 1.8)} />
  </g>
);

const Poinsettia = (
  <g>
    {Array.from({ length: 6 }).map((_, i) => (
      <path
        key={`l${i}`}
        d="M50 50 L38 16 L50 24 L62 16 Z"
        fill="#3f6136"
        transform={`rotate(${i * 60 + 30} 50 50)`}
      />
    ))}
    {Array.from({ length: 6 }).map((_, i) => (
      <g key={`p${i}`} transform={`rotate(${i * 60} 50 50)`}>
        <path d="M50 50 L40 20 L50 28 L60 20 Z" fill="#c0392b" />
        <path d="M50 50 L40 20 L50 28 L60 20 Z" {...st("#8d2317", 1.6)} />
      </g>
    ))}
    <circle cx="46" cy="48" r="3.4" fill="#e0a72e" />
    <circle cx="54" cy="46" r="3.4" fill="#e0a72e" />
    <circle cx="51" cy="54" r="3.4" fill="#c98f1d" />
  </g>
);

const Ornament = (
  <g>
    <rect x="44" y="14" width="12" height="9" rx="2" fill="#c98f1d" />
    <circle cx="50" cy="10" r="4" {...st("#8a6532", 1.8)} />
    <circle cx="50" cy="56" r="28" fill="#3d6b6b" />
    <circle cx="50" cy="56" r="28" {...st("#28504f")} />
    <path d="M23 52 L31 58 L39 52 L47 58 L55 52 L63 58 L71 52 L77 58" {...st("#e9ddc4", 2)} />
    <path d="M28 68 C36 74 64 74 72 68" {...run("#28504f", 1.8)} />
    <circle cx="40" cy="42" r="3" fill="#e9ddc4" />
  </g>
);

const Stocking = (
  <g>
    <path d="M36 30 L64 30 L64 58 C76 60 84 68 80 78 C76 88 58 90 48 80 C40 72 36 52 36 30 Z" fill="#b74430" />
    <path d="M36 30 L64 30 L64 58 C76 60 84 68 80 78 C76 88 58 90 48 80 C40 72 36 52 36 30 Z" {...st("#8d3319")} />
    <rect x="32" y="18" width="36" height="14" rx="6" fill="#f4ede1" />
    <rect x="32" y="18" width="36" height="14" rx="6" {...st("#cbbc9d", 1.8)} />
    <path d="M42 44 L58 44 M42 52 L58 52" {...run("#e2685c", 1.8)} />
    <path d="M62 74 C68 70 74 72 76 77" {...st("#f4ede1", 2)} />
  </g>
);

const Rose = (
  <g>
    <path d="M50 92 C50 78 50 70 50 62" {...run("#4b7040", 2.4)} />
    <path d="M50 74 C40 72 34 66 33 58 C42 60 48 66 50 72 Z" fill="#5d8450" />
    <path d="M50 78 C60 76 66 70 67 62 C58 64 52 70 50 76 Z" fill="#5d8450" />
    <circle cx="50" cy="38" r="22" fill="#cd6a82" />
    <circle cx="50" cy="38" r="22" {...st("#a84860")} />
    <path d="M50 38 C56 34 58 40 52 44 C44 48 38 42 42 34 C48 26 60 28 62 38 C64 50 52 56 42 52" {...st("#a84860", 2)} />
  </g>
);

const Bee = (
  <g>
    <ellipse cx="38" cy="30" rx="14" ry="9" fill="#dce8ef" transform="rotate(-28 38 30)" />
    <ellipse cx="38" cy="30" rx="14" ry="9" {...st("#9fb4c2", 1.6)} transform="rotate(-28 38 30)" />
    <ellipse cx="62" cy="30" rx="14" ry="9" fill="#dce8ef" transform="rotate(28 62 30)" />
    <ellipse cx="62" cy="30" rx="14" ry="9" {...st("#9fb4c2", 1.6)} transform="rotate(28 62 30)" />
    <ellipse cx="50" cy="58" rx="20" ry="24" fill="#e0a72e" />
    <ellipse cx="50" cy="58" rx="20" ry="24" {...st("#8a6532")} />
    <path d="M32 50 L68 50 M31 60 L69 60 M34 70 L66 70" stroke="#3a2c22" strokeWidth="5" strokeLinecap="round" strokeDasharray="3 2" fill="none" />
    <circle cx="50" cy="38" r="9" fill="#3a2c22" />
    <path d="M46 30 C42 24 38 22 34 22 M54 30 C58 24 62 22 66 22" {...run("#3a2c22", 1.6)} />
  </g>
);

const Wreath = (
  <g>
    <circle cx="50" cy="48" r="26" fill="none" stroke="#3f6136" strokeWidth="11" strokeDasharray="5 3" strokeLinecap="round" />
    <circle cx="50" cy="48" r="26" fill="none" stroke="#5d8450" strokeWidth="4" strokeDasharray="3 4" strokeLinecap="round" />
    {[0, 60, 120, 180, 240, 300].map((a) => (
      <circle
        key={a}
        cx={50 + 26 * Math.cos((a * Math.PI) / 180)}
        cy={48 + 26 * Math.sin((a * Math.PI) / 180)}
        r="3.4"
        fill="#c0392b"
      />
    ))}
    <path d="M42 74 L50 80 L58 74 L54 86 L50 82 L46 86 Z" fill="#b74430" />
    <path d="M42 74 L50 80 L58 74 L54 86 L50 82 L46 86 Z" {...st("#8d3319", 1.6)} />
  </g>
);

const Mushroom = (
  <g>
    <path d="M22 50 C22 30 34 16 50 16 C66 16 78 30 78 50 Z" fill="#b74430" />
    <path d="M22 50 C22 30 34 16 50 16 C66 16 78 30 78 50 Z" {...st("#8d3319")} />
    <circle cx="38" cy="34" r="4.4" fill="#f4ede1" />
    <circle cx="56" cy="26" r="3.6" fill="#f4ede1" />
    <circle cx="62" cy="40" r="5" fill="#f4ede1" />
    <path d="M40 52 C40 68 40 76 42 84 L58 84 C60 76 60 68 60 52 Z" fill="#efe6d6" />
    <path d="M40 52 C40 68 40 76 42 84 L58 84 C60 76 60 68 60 52 Z" {...st("#c9b998")} />
    <path d="M28 88 L36 82 M46 90 L50 84 M64 88 L58 82 M74 86 L68 82" {...run("#5d8450", 2)} />
  </g>
);

const MonogramA = (
  <g>
    <path d="M30 82 L50 20 L70 82" fill="none" stroke="#33566e" strokeWidth="10" strokeLinecap="round" strokeDasharray="3 2.2" />
    <path d="M38 62 L62 62" fill="none" stroke="#33566e" strokeWidth="9" strokeLinecap="round" strokeDasharray="3 2.2" />
    <circle cx="50" cy="14" r="4" fill="#cd6a82" />
    <path d="M24 86 C32 90 42 90 50 88" {...run("#5b87a6", 1.8)} />
  </g>
);

const LeafSpray = (
  <g>
    <path d="M28 88 C40 66 52 44 72 18" {...run("#4b7040", 2.6)} />
    {[
      [40, 66, -40],
      [50, 52, -35],
      [60, 38, -30],
      [46, 74, 140],
      [56, 60, 145],
      [66, 46, 150],
    ].map(([x, y, r], i) => (
      <g key={i} transform={`rotate(${r} ${x} ${y})`}>
        <ellipse cx={x} cy={y} rx="12" ry="5.5" fill={i % 2 ? "#5d8450" : "#3f6136"} />
        <ellipse cx={x} cy={y} rx="12" ry="5.5" {...st("#31492a", 1.4)} />
      </g>
    ))}
    <circle cx="74" cy="14" r="4.5" fill="#cd6a82" />
  </g>
);

export const MOTIFS = {
  poppy: Poppy,
  sunflower: Sunflower,
  gnome: Gnome,
  snowflake: Snowflake,
  butterfly: Butterfly,
  cardinal: Cardinal,
  santaHat: SantaHat,
  poinsettia: Poinsettia,
  ornament: Ornament,
  stocking: Stocking,
  rose: Rose,
  bee: Bee,
  wreath: Wreath,
  mushroom: Mushroom,
  monogramA: MonogramA,
  leafSpray: LeafSpray,
} as const;

export type MotifName = keyof typeof MOTIFS;

export function Motif({
  name,
  className = "",
  style,
}: {
  name: MotifName;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <svg
      viewBox="0 0 100 100"
      className={className}
      style={style}
      aria-hidden="true"
      focusable="false"
    >
      {MOTIFS[name]}
    </svg>
  );
}
