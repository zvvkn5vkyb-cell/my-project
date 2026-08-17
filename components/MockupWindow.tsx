import type { ReactNode } from "react";
import ConceptBadge from "./ConceptBadge";

/**
 * Desktop-app window chrome shared by all product-concept mockups.
 * Every window carries the concept badge in its top-right corner.
 */
export default function MockupWindow({
  title,
  children,
  className = "",
  badge = true,
}: {
  title: string;
  children: ReactNode;
  className?: string;
  badge?: boolean;
}) {
  return (
    <div
      className={`overflow-hidden rounded-xl border border-ink/10 bg-surface shadow-window ${className}`}
    >
      <div className="flex items-center gap-2 border-b border-ink/10 bg-linen px-4 py-2.5">
        <span aria-hidden className="flex shrink-0 gap-1.5">
          <span className="h-3 w-3 rounded-full bg-ink/15" />
          <span className="h-3 w-3 rounded-full bg-ink/15" />
          <span className="h-3 w-3 rounded-full bg-ink/15" />
        </span>
        <span className="min-w-0 flex-1 truncate text-center text-sm font-semibold text-soft">
          {title}
        </span>
        {badge && <ConceptBadge className="hidden shrink-0 sm:inline-block" />}
      </div>
      {badge && (
        <div className="border-b border-ink/10 bg-linen/60 px-4 py-1.5 sm:hidden">
          <ConceptBadge className="inline-block" />
        </div>
      )}
      {children}
    </div>
  );
}
