import type { Metadata } from "next";
import { Fraunces, Nunito_Sans } from "next/font/google";
import Script from "next/script";
import { UtmCapture } from "@/components/AnalyticsBits";
import { site } from "@/lib/site";
import "./globals.css";

const fraunces = Fraunces({
  variable: "--font-fraunces",
  subsets: ["latin"],
  display: "swap",
});

const nunitoSans = Nunito_Sans({
  variable: "--font-nunito",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(site.siteUrl),
  title: {
    default: `${site.name} — Embroidery Design Organizer`,
    template: `%s — ${site.name}`,
  },
  description:
    "See, search, organize, and convert your embroidery designs in one visual desktop library. Local-first. No subscription. In development — founding reservations open.",
  openGraph: {
    title: `${site.name} — Embroidery Design Organizer`,
    description:
      "Turn folders of PES, DST, and JEF files into a visual, searchable embroidery design library. Local, private, no subscription. $79 once. In development.",
    type: "website",
    siteName: site.name,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className={`${fraunces.variable} ${nunitoSans.variable}`}>
        <UtmCapture />
        {children}
        {site.plausibleDomain && (
          <>
            {/* Queue stub so events fired before the script loads are kept */}
            <Script id="plausible-stub" strategy="afterInteractive">
              {`window.plausible = window.plausible || function() { (window.plausible.q = window.plausible.q || []).push(arguments) };`}
            </Script>
            <Script
              defer
              data-domain={site.plausibleDomain}
              src="https://plausible.io/js/script.js"
              strategy="afterInteractive"
            />
          </>
        )}
      </body>
    </html>
  );
}
