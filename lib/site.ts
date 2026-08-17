/**
 * Central site configuration.
 *
 * Everything an owner is likely to want to change lives here or in
 * environment variables (see .env.example and README.md).
 */

export const site = {
  /** Product name. Change here once; it flows through the whole site. */
  name: "Embrary",
  /** One-line explanation of the (coined) name. */
  nameGloss: "embroidery + library",
  tagline: "Your embroidery designs, finally visible.",

  /** Pricing (display strings kept together so they never drift apart). */
  price: "$79",
  priceSuffix: "one-time",
  reservationPrice: "$10",
  balanceDue: "$69",

  /**
   * External integration points — all optional. When unset, the UI shows an
   * obvious "not connected yet" state instead of failing silently.
   */
  reservationUrl: process.env.NEXT_PUBLIC_RESERVATION_URL || "",
  waitlistUrl: process.env.NEXT_PUBLIC_WAITLIST_URL || "",
  platformFormUrl: process.env.NEXT_PUBLIC_PLATFORM_FORM_URL || "",
  supportEmail: process.env.NEXT_PUBLIC_SUPPORT_EMAIL || "",
  plausibleDomain: process.env.NEXT_PUBLIC_PLAUSIBLE_DOMAIN || "",

  /** Used in metadata. Set to the real production domain before launch. */
  siteUrl: process.env.NEXT_PUBLIC_SITE_URL || "https://example.com",
} as const;

/** The label stamped on every product mockup. Required by the validation kit. */
export const CONCEPT_LABEL = "Product concept — in development";
