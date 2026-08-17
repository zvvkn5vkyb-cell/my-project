"use client";

/**
 * Lightweight analytics wrapper, Plausible-compatible.
 *
 * - When NEXT_PUBLIC_PLAUSIBLE_DOMAIN is set, the Plausible script is loaded
 *   in app/layout.tsx and custom events are forwarded to window.plausible.
 * - When it is not set, events are logged to the console in development so
 *   the instrumentation can be verified without an account.
 *
 * Events used across the site (see README for the full attribution notes):
 *   page_view (automatic via Plausible), hero_cta_click, scroll_50,
 *   pricing_view, reserve_click, checkout_start, reservation_complete,
 *   waitlist_click, waitlist_signup, faq_open, platform_answer,
 *   video_25 / video_50 / video_75 / video_complete (helper provided for
 *   when a video is added — no video ships with the initial page).
 */

type EventProps = Record<string, string | number | boolean>;

declare global {
  interface Window {
    plausible?: {
      (event: string, options?: { props?: EventProps }): void;
      q?: unknown[];
    };
  }
}

export function track(event: string, props?: EventProps): void {
  if (typeof window === "undefined") return;
  if (window.plausible) {
    window.plausible(event, props ? { props } : undefined);
  } else if (process.env.NODE_ENV !== "production") {
    // Dev visibility when no analytics provider is configured.
    console.info(`[analytics] ${event}`, props ?? {});
  }
}

/** Fire an event exactly once per browser session (guards refresh/dupes). */
export function trackOncePerSession(event: string, props?: EventProps): void {
  if (typeof window === "undefined") return;
  const key = `embrary_evt_${event}`;
  try {
    if (sessionStorage.getItem(key)) return;
    sessionStorage.setItem(key, "1");
  } catch {
    // Storage unavailable (private mode etc.) — still fire the event.
  }
  track(event, props);
}

/** Video-progress helper for when the 30-second ad video is embedded. */
export function makeVideoTracker() {
  const fired = new Set<number>();
  return (percent: number) => {
    for (const mark of [25, 50, 75] as const) {
      if (percent >= mark && !fired.has(mark)) {
        fired.add(mark);
        track(`video_${mark}`);
      }
    }
    if (percent >= 99 && !fired.has(100)) {
      fired.add(100);
      track("video_complete");
    }
  };
}
