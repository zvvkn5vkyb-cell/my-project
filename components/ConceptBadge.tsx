import { CONCEPT_LABEL } from "@/lib/site";

/**
 * The mandatory "Product concept — in development" label stamped on every
 * product mockup. Visible but tasteful; never hidden.
 */
export default function ConceptBadge({
  className = "",
}: {
  className?: string;
}) {
  return (
    <span
      className={`rounded-full bg-ink/80 px-3 py-1 text-xs font-semibold tracking-wide text-cream ${className}`}
    >
      {CONCEPT_LABEL}
    </span>
  );
}
