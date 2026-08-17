"use client";

import { useEffect, useRef } from "react";
import { track } from "@/lib/analytics";
import { captureUtmsFromLocation, getStoredUtms } from "@/lib/utm";

/** Stores utm_* params for the session. Mounted once in the root layout. */
export function UtmCapture() {
  useEffect(() => {
    captureUtmsFromLocation();
  }, []);
  return null;
}

/** Fires scroll_50 once when the visitor scrolls halfway down the page. */
export function ScrollTracker() {
  const fired = useRef(false);
  useEffect(() => {
    const onScroll = () => {
      if (fired.current) return;
      const scrolled = window.scrollY + window.innerHeight;
      if (scrolled >= document.documentElement.scrollHeight * 0.5) {
        fired.current = true;
        track("scroll_50", getStoredUtms());
        window.removeEventListener("scroll", onScroll);
      }
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);
  return null;
}

/**
 * Fires a named event once when the wrapped anchor element scrolls into view.
 * Used for pricing_view on the pricing section.
 */
export function SectionViewTracker({ event }: { event: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const fired = useRef(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting) && !fired.current) {
          fired.current = true;
          track(event, getStoredUtms());
          observer.disconnect();
        }
      },
      { threshold: 0.3 }
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [event]);
  return <span ref={ref} aria-hidden="true" />;
}
