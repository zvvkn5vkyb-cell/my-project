import MockupWindow from "../MockupWindow";

/**
 * Mockup 1 — "Before": a believable file browser full of embroidery files
 * with meaningless names and identical blank icons.
 */

const FILES: Array<{ name: string; kind: string; isZip?: boolean; isFolder?: boolean }> = [
  { name: "ABC123.PES", kind: "PES File" },
  { name: "flower_4x4_final2.DST", kind: "DST File" },
  { name: "design009.JEF", kind: "JEF File" },
  { name: "download(27).zip", kind: "Compressed folder", isZip: true },
  { name: "xmas-elf-BX-8x12-vp3(1).zip", kind: "Compressed folder", isZip: true },
  { name: "FSL-butterfly-set.zip", kind: "Compressed folder", isZip: true },
  { name: "New folder (3)", kind: "File folder", isFolder: true },
  { name: "applique_TEST_v2.PES", kind: "PES File" },
  { name: "sunflower(1).DST", kind: "DST File" },
  { name: "mega-bundle-2019.zip", kind: "Compressed folder", isZip: true },
  { name: "freebie_friday.pes", kind: "PES File" },
  { name: "snowman - Copy.JEF", kind: "JEF File" },
  { name: "4x4 sampler.vp3", kind: "VP3 File" },
  { name: "untitled.EXP", kind: "EXP File" },
  { name: "gnome???.pes", kind: "PES File" },
  { name: "bday-font-BX.zip", kind: "Compressed folder", isZip: true },
  { name: "misc designs old laptop.zip", kind: "Compressed folder", isZip: true },
];

function BlankFileIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5 shrink-0" aria-hidden="true">
      <path
        d="M5 2 h7 l4 4 v12 h-11 z"
        fill="#fff"
        stroke="#b6ac9b"
        strokeWidth="1"
      />
      <path d="M12 2 v4 h4" fill="none" stroke="#b6ac9b" strokeWidth="1" />
    </svg>
  );
}

function ZipIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5 shrink-0" aria-hidden="true">
      <rect x="3" y="5" width="14" height="11" rx="1.5" fill="#f0e6c8" stroke="#c2a94e" strokeWidth="1" />
      <path d="M10 5 v2 m0 2 v2 m0 2 v2" stroke="#c2a94e" strokeWidth="1.4" />
    </svg>
  );
}

function FolderIcon() {
  return (
    <svg viewBox="0 0 20 20" className="h-5 w-5 shrink-0" aria-hidden="true">
      <path
        d="M3 5 h5 l2 2 h7 v9 h-14 z"
        fill="#f5d98d"
        stroke="#cfa940"
        strokeWidth="1"
      />
    </svg>
  );
}

export default function FileChaos() {
  return (
    <MockupWindow title="Downloads — File Explorer">
      <div className="flex items-center gap-2 border-b border-ink/10 bg-[#fbf9f5] px-4 py-2 text-xs text-faint">
        <span aria-hidden>←</span>
        <span aria-hidden>→</span>
        <span className="rounded border border-ink/10 bg-surface px-2 py-0.5">
          This PC › Downloads
        </span>
      </div>
      <div className="max-h-[380px] overflow-hidden bg-surface px-1 py-1 text-sm">
        <div className="hidden grid-cols-[1fr_8rem] gap-2 border-b border-ink/5 px-3 py-1 text-[11px] font-semibold uppercase tracking-wide text-faint sm:grid">
          <span>Name</span>
          <span>Type</span>
        </div>
        <ul>
          {FILES.map((f) => (
            <li
              key={f.name}
              className="grid grid-cols-1 items-center gap-2 rounded px-3 py-[5px] odd:bg-[#fbf9f5] sm:grid-cols-[1fr_8rem]"
            >
              <span className="flex min-w-0 items-center gap-2.5">
                {f.isFolder ? <FolderIcon /> : f.isZip ? <ZipIcon /> : <BlankFileIcon />}
                <span className="truncate font-mono text-[13px] text-ink/80">
                  {f.name}
                </span>
              </span>
              <span className="hidden truncate text-xs text-faint sm:inline">
                {f.kind}
              </span>
            </li>
          ))}
        </ul>
      </div>
    </MockupWindow>
  );
}
