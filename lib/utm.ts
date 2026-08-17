"use client";

/**
 * UTM attribution helpers.
 *
 * On first page view we persist any utm_* parameters into sessionStorage so
 * they survive navigation to /thank-you (the Stripe success redirect returns
 * the visitor there without query params).
 *
 * Attribution flow, documented end to end:
 * 1. Ad URL carries utm_source / utm_medium / utm_campaign / utm_content /
 *    utm_term. Plausible reads these automatically for page_view breakdowns.
 * 2. UtmCapture (in app/layout.tsx) stores them in sessionStorage.
 * 3. Custom events (reserve_click, checkout_start, reservation_complete,
 *    waitlist_click) attach the stored values as event props, so Plausible
 *    can break every event down by source/campaign/content.
 * 4. The reservation URL additionally gets a Stripe-supported
 *    client_reference_id built from the UTMs, so each individual payment in
 *    the Stripe dashboard shows which ad produced it.
 */

export const UTM_KEYS = [
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "utm_content",
  "utm_term",
] as const;

const STORAGE_KEY = "embrary_utm";

export function captureUtmsFromLocation(): void {
  if (typeof window === "undefined") return;
  try {
    const params = new URLSearchParams(window.location.search);
    const found: Record<string, string> = {};
    for (const key of UTM_KEYS) {
      const value = params.get(key);
      if (value) found[key] = value.slice(0, 100);
    }
    if (Object.keys(found).length > 0) {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(found));
    }
  } catch {
    // Storage unavailable — attribution degrades gracefully.
  }
}

export function getStoredUtms(): Record<string, string> {
  if (typeof window === "undefined") return {};
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as Record<string, string>) : {};
  } catch {
    return {};
  }
}

/**
 * Build the checkout URL: the configured Stripe Payment Link plus a
 * client_reference_id derived from UTM values (Stripe allows letters,
 * numbers, dashes and underscores, max 200 chars).
 */
export function buildReservationUrl(base: string): string {
  if (!base) return "";
  const utms = getStoredUtms();
  const refParts = [
    utms.utm_source || "direct",
    utms.utm_campaign || "",
    utms.utm_content || "",
  ]
    .filter(Boolean)
    .map((part) => part.replace(/[^a-zA-Z0-9_-]/g, "_"));
  const ref = refParts.join("__").slice(0, 190);
  try {
    const url = new URL(base);
    if (ref) url.searchParams.set("client_reference_id", ref);
    return url.toString();
  } catch {
    return base;
  }
}
