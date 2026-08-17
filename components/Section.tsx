import type { ReactNode } from "react";

/**
 * Consistent section shell: generous vertical rhythm, readable measure,
 * optional eyebrow + display heading.
 */
export default function Section({
  id,
  eyebrow,
  title,
  intro,
  children,
  tinted = false,
  center = false,
}: {
  id?: string;
  eyebrow?: string;
  title?: ReactNode;
  intro?: ReactNode;
  children?: ReactNode;
  tinted?: boolean;
  center?: boolean;
}) {
  return (
    <section
      id={id}
      className={`scroll-mt-20 px-5 py-16 sm:px-8 sm:py-24 ${tinted ? "bg-linen/60" : ""}`}
    >
      <div className={`mx-auto max-w-5xl ${center ? "text-center" : ""}`}>
        {eyebrow && (
          <p className="mb-3 text-base font-bold uppercase tracking-widest text-clay">
            {eyebrow}
          </p>
        )}
        {title && (
          <h2 className="max-w-3xl font-display text-3xl font-semibold leading-tight text-ink sm:text-4xl [&:is(.text-center_*)]:mx-auto">
            {title}
          </h2>
        )}
        {intro && (
          <div className="mt-5 max-w-2xl text-xl leading-relaxed text-soft [&:is(.text-center_*)]:mx-auto">
            {intro}
          </div>
        )}
        {children}
      </div>
    </section>
  );
}
