import Section from "@/components/Section";
import ReserveButton from "@/components/ReserveButton";
import WaitlistLink from "@/components/WaitlistLink";
import FaqItem from "@/components/FaqItem";
import { ScrollTracker, SectionViewTracker } from "@/components/AnalyticsBits";
import FileChaos from "@/components/mockups/FileChaos";
import LibraryMockup from "@/components/mockups/LibraryMockup";
import DetailMockup from "@/components/mockups/DetailMockup";
import SearchMockup from "@/components/mockups/SearchMockup";
import ZipMockup from "@/components/mockups/ZipMockup";
import ConvertMockup from "@/components/mockups/ConvertMockup";
import PrivacyDiagram from "@/components/mockups/PrivacyDiagram";
import DesignCard, { type Design } from "@/components/mockups/DesignCard";
import { site } from "@/lib/site";

const AFTER_STRIP: Design[] = [
  { motif: "gnome", name: "Gnome with lantern", format: "PES", dims: "4x4" },
  { motif: "snowflake", name: "Lace snowflake", format: "VP3", dims: "98 × 102 mm" },
  { motif: "sunflower", name: "Sunflower bloom", format: "DST", dims: "110 × 108 mm" },
  { motif: "butterfly", name: "FSL butterfly", format: "JEF", dims: "89 × 74 mm" },
];

const FEATURES_V1 = [
  "Thumbnail library with stitched previews",
  "Scan folders & drives",
  "Browse inside ZIPs without extracting",
  "Tags & collections",
  "Fast search & filters",
  "Dimensions, stitch count & color sequence (where the format stores it)",
  "Convert: PES ⇄ DST ⇄ EXP ⇄ JEF ⇄ VP3 ⇄ XXX",
  "Honest conversion warnings",
  "Import/view for HUS & VIP + 30+ legacy formats",
  "Notes & tags that never touch your original files",
  "USB / machine-export workflow",
  "Windows first, Mac planned",
];

const FAQ_JSONLD = {
  "@context": "https://schema.org",
  "@type": "FAQPage",
  mainEntity: [
    {
      "@type": "Question",
      name: "Is the app available now?",
      acceptedAnswer: {
        "@type": "Answer",
        text: `No. ${site.name} is in active development. This page exists to gather founding reservations and prove the demand is real before release.`,
      },
    },
    {
      "@type": "Question",
      name: "Is it a subscription?",
      acceptedAnswer: {
        "@type": "Answer",
        text: "No. The core app is planned as a $79 one-time purchase. An optional cloud-backup add-on may exist someday; it will never be required.",
      },
    },
    {
      "@type": "Question",
      name: "Are my files uploaded anywhere?",
      acceptedAnswer: {
        "@type": "Answer",
        text: "No. The app is designed so scanning, previews, search, and conversion all happen locally on your computer.",
      },
    },
    {
      "@type": "Question",
      name: "What exactly does the $10 reservation get me?",
      acceptedAnswer: {
        "@type": "Answer",
        text: "A locked-in $69 balance-due price (vs. $79), first access at launch, input on format/machine testing priorities — and a full refund any time before launch if you change your mind.",
      },
    },
  ],
};

export default function Home() {
  return (
    <>
      <ScrollTracker />
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(FAQ_JSONLD) }}
      />

      {/* 1 — Development-status bar */}
      <div className="bg-ink px-4 py-2.5 text-center text-base font-semibold text-cream">
        {site.name} is in development. Nothing to download yet — this page takes
        refundable {site.reservationPrice} founding reservations.
      </div>

      <header className="flex items-center justify-between px-5 py-4 sm:px-8">
        <p className="font-display text-2xl font-bold text-ink">
          {site.name}
          <span className="ml-2 hidden text-sm font-normal text-faint sm:inline">
            {site.nameGloss}
          </span>
        </p>
        <a
          href="#pricing"
          className="inline-flex min-h-11 items-center rounded-lg border-2 border-clay px-5 text-base font-bold text-clay hover:bg-clay-tint"
        >
          Reserve
        </a>
      </header>

      <main>
        {/* 2 — Hero */}
        <Section center>
          <h1 className="mx-auto max-w-3xl font-display text-4xl font-semibold leading-tight text-ink sm:text-6xl">
            Finally <em>see</em> every embroidery design you own.
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-xl leading-relaxed text-soft sm:text-2xl">
            {site.name} turns folders of cryptic PES, DST, and JEF files into a
            visual library you can search in seconds — right on your own
            computer. No uploads. No subscription.
          </p>

          <div className="mt-9 flex flex-col items-center gap-4">
            <ReserveButton placement="hero" isHero />
            <p className="text-lg text-soft">
              or <WaitlistLink placement="hero" />
            </p>
          </div>

          {/* Unmissable disclosure — never buried */}
          <div className="mx-auto mt-8 max-w-2xl rounded-2xl border-2 border-ink/15 bg-surface px-6 py-5 text-left shadow-card">
            <p className="mb-2 text-base font-bold uppercase tracking-wider text-clay">
              The honest deal, up front
            </p>
            <ul className="space-y-1.5 text-lg leading-relaxed text-ink">
              <li>
                • {site.name} is <strong>in development</strong> — no software
                is delivered today.
              </li>
              <li>
                • The planned full price is <strong>{site.price} one-time</strong>{" "}
                (no subscription).
              </li>
              <li>
                • Your <strong>{site.reservationPrice} reservation counts toward
                that price</strong> — you&rsquo;d pay {site.balanceDue} at launch.
              </li>
              <li>
                • <strong>Fully refundable before launch</strong> — and refunded
                in full if we decide not to launch.
              </li>
            </ul>
          </div>

          {/* 4 — The most important visual on the page */}
          <div className="mt-12 text-left">
            <LibraryMockup />
          </div>
        </Section>

        {/* 3 — Before → After */}
        <Section
          tinted
          eyebrow="The problem"
          title={<>Your designs are in there… somewhere.</>}
          intro={
            <p>
              Every design you&rsquo;ve bought is a blank icon with a name only
              a computer could love. Finding{" "}
              <em>that one snowman from two Christmases ago</em> means opening
              files one at a time — or buying it again.
            </p>
          }
        >
          <div className="mt-10">
            <FileChaos />
          </div>

          <div className="my-10 flex items-center justify-center gap-4" aria-hidden="true">
            <span className="h-px flex-1 bg-ink/15" />
            <span className="rounded-full bg-clay px-5 py-2 text-base font-bold text-white">
              One scan later ↓
            </span>
            <span className="h-px flex-1 bg-ink/15" />
          </div>

          <h3 className="max-w-2xl font-display text-2xl font-semibold text-ink sm:text-3xl">
            One scan. Every design, visible.
          </h3>
          <p className="mt-4 max-w-2xl text-xl leading-relaxed text-soft">
            Point {site.name} at your Designs folder (and your USB sticks, and
            that ZIP graveyard in Downloads). It will read your embroidery
            files right on your computer and build a picture library of your
            whole collection — every design shown as a stitched preview with
            its size, stitch count, and colors. Nothing gets moved, changed, or
            uploaded. Your files stay exactly where they are; {site.name} just
            finally lets you <em>see</em> them.
          </p>
          <div className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4">
            {AFTER_STRIP.map((d) => (
              <DesignCard key={d.name} design={d} />
            ))}
          </div>
        </Section>

        {/* 5 — Three primary benefits */}
        <Section
          eyebrow="What it will do"
          title="Three things, done properly."
        >
          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {[
              {
                title: "Your collection becomes a picture library.",
                body: "Browse thousands of designs the way you browse photos. Automatic stitch previews for every file — across folders, drives, and USB sticks, all in one window.",
              },
              {
                title: "Find any design in seconds.",
                body: "Type what you remember; get the design. Search by name, tag, folder, or format. Filter by hoop size, stitch count, or colors. Organize with tags and collections without touching your folder structure.",
              },
              {
                title: "Check it, convert it, stitch it.",
                body: "See dimensions, stitch count, and thread colors (where the format stores them) before you hoop up. Convert between major formats with plain-English warnings whenever a format can't carry something over.",
              },
            ].map((b, i) => (
              <div
                key={b.title}
                className="rounded-2xl border border-ink/10 bg-surface p-7 shadow-card"
              >
                <span className="flex h-11 w-11 items-center justify-center rounded-full bg-clay-tint font-display text-xl font-bold text-clay-dark">
                  {i + 1}
                </span>
                <h3 className="mt-4 font-display text-2xl font-semibold leading-snug text-ink">
                  {b.title}
                </h3>
                <p className="mt-3 text-lg leading-relaxed text-soft">{b.body}</p>
              </div>
            ))}
          </div>
          <ul className="mt-10 flex flex-wrap gap-2">
            {FEATURES_V1.map((f) => (
              <li
                key={f}
                className="rounded-full border border-ink/15 bg-surface px-4 py-1.5 text-base text-soft"
              >
                {f}
              </li>
            ))}
          </ul>
          <p className="mt-3 text-base text-faint">
            Feature list planned for version 1 — final scope confirmed during
            development.
          </p>
        </Section>

        {/* 6 — Search demonstration */}
        <Section
          tinted
          id="search"
          eyebrow="Search"
          title="Type what you remember. Get the design."
          intro={
            <p>
              &ldquo;I <em>know</em> I bought a gnome design last
              Christmas.&rdquo; Type <strong>christmas red 4x4</strong> and
              there it is — with its size and format, ready to stitch.
            </p>
          }
        >
          <div className="mt-10 grid items-start gap-8 lg:grid-cols-2">
            <SearchMockup />
            <DetailMockup />
          </div>
          <p className="mt-6 max-w-2xl text-lg text-soft">
            Opening a design is planned to show you the full picture:
            dimensions, stitch count, color changes, the thread sequence, your
            tags and notes — plus an export step for your machine&rsquo;s USB
            stick.
          </p>
        </Section>

        {/* 7 — ZIP browsing */}
        <Section
          id="zips"
          eyebrow="ZIP browsing"
          title="Your ZIP graveyard, finally browsable."
          intro={
            <p>
              Those 200 design bundles you never extracted? {site.name} is
              designed to look <em>inside</em> your ZIPs and show every design
              as a picture — without unzipping a thing.
            </p>
          }
        >
          <div className="mt-10">
            <ZipMockup />
          </div>
        </Section>

        {/* 8 — Conversion demonstration */}
        <Section
          tinted
          id="convert"
          eyebrow="Conversion"
          title="Convert formats without the guesswork."
          intro={
            <p>
              PES machine but the design came as DST? Convert between the major
              formats — with plain-English notes whenever a format can&rsquo;t
              carry something over. No surprises at the machine.
            </p>
          }
        >
          <div className="mx-auto mt-10 max-w-2xl">
            <ConvertMockup />
          </div>
        </Section>

        {/* 9 — Local-first / privacy */}
        <Section
          id="local"
          eyebrow="Local-first"
          title="Your designs stay on your computer. Full stop."
          intro={
            <p>
              {site.name} is being built as a real desktop app — not a website
              you upload your life&rsquo;s collection to. Scanning, previews,
              search, and conversion are all designed to happen locally on your
              PC. That makes it private by design, fast with large collections,
              and able to keep working with no internet and no account. You
              spent years (and real money) building your collection. It should
              live with you.
            </p>
          }
        >
          <div className="mt-10">
            <PrivacyDiagram />
          </div>
        </Section>

        {/* 10 — No subscription */}
        <Section tinted center eyebrow="Pricing philosophy" title={<>{site.price}. Once.</>}>
          <p className="mx-auto mt-5 max-w-2xl text-xl leading-relaxed text-soft">
            Buy it, own it. No monthly fee to see your own designs — no renting
            your library back from us. Minor updates free; if we ever ship a
            major paid upgrade, it will be optional and clearly worth it. An
            optional cloud backup service may come later for those who want it
            — never required.
          </p>
        </Section>

        {/* 11 — Supported formats, stated carefully */}
        <Section
          id="formats"
          eyebrow="Formats"
          title="Format support, stated carefully."
        >
          <div className="mt-10 grid gap-5 md:grid-cols-3">
            <div className="rounded-2xl border border-ink/10 bg-surface p-6 shadow-card">
              <p className="text-base font-bold uppercase tracking-wider text-sage">
                Planned full read + write
              </p>
              <p className="mt-3 text-2xl font-bold text-ink">
                PES · DST · EXP · JEF · VP3 · XXX
              </p>
            </div>
            <div className="rounded-2xl border border-ink/10 bg-surface p-6 shadow-card">
              <p className="text-base font-bold uppercase tracking-wider text-gold">
                Planned import / read-only
              </p>
              <p className="mt-3 text-2xl font-bold text-ink">HUS · VIP</p>
              <p className="mt-2 text-base text-soft">
                View, organize, and convert <em>out</em> — not written back.
                Plus viewing for 30+ legacy formats.
              </p>
            </div>
            <div className="rounded-2xl border border-ink/10 bg-surface p-6 shadow-card">
              <p className="text-base font-bold uppercase tracking-wider text-clay">
                Not supported
              </p>
              <p className="mt-3 text-2xl font-bold text-ink">ART · EMB</p>
              <p className="mt-2 text-base text-soft">
                These digitizing project files are closed formats — we&rsquo;d
                rather tell you that plainly than pretend.
              </p>
            </div>
          </div>
          <p className="mt-5 max-w-3xl text-lg text-soft">
            Final format compatibility is subject to real-machine testing
            before release — that&rsquo;s part of why founding reservations
            exist.
          </p>
          <div className="mt-8 max-w-3xl rounded-2xl border border-ink/10 bg-surface p-6 text-lg leading-relaxed text-soft shadow-card">
            <p className="font-bold text-ink">A note on resizing</p>
            <p className="mt-2">
              {site.name} will offer modest, clearly-labeled scaling — small
              percentage adjustments with an on-screen density note. What it
              will <em>not</em> do is pretend that stretching stitches is the
              same as re-digitizing a design: true resizing requires
              recalculating stitch density and underlay, which is professional
              digitizing work. Tools that quietly over-scale designs ruin
              fabric. We&rsquo;d rather earn your trust than your ruined
              hoodie.
            </p>
          </div>
        </Section>

        {/* 12 — Who it's for */}
        <Section
          tinted
          eyebrow="Who it's for"
          title="Made for people with a stash."
        >
          <ul className="mt-8 grid gap-4 text-xl leading-relaxed text-soft sm:grid-cols-2">
            {[
              "Machine embroidery hobbyists whose design stash outgrew their memory",
              "Design collectors with years of purchases across folders, drives, and ZIPs",
              "Etsy embroidery-design sellers managing catalogs of their own files",
              "Anyone with hundreds — or thousands — of downloaded designs and no way to see them",
            ].map((who) => (
              <li
                key={who}
                className="flex gap-3 rounded-2xl border border-ink/10 bg-surface p-5 shadow-card"
              >
                <span aria-hidden className="text-clay">✦</span>
                {who}
              </li>
            ))}
          </ul>
        </Section>

        {/* 13 — Pricing + reservation */}
        <Section id="pricing" eyebrow="Reserve your copy" title="The founding reservation.">
          <SectionViewTracker event="pricing_view" />
          <div className="mt-10 grid gap-6 lg:grid-cols-[1.2fr_1fr]">
            <div className="rounded-2xl border-2 border-clay/30 bg-surface p-7 shadow-card sm:p-9">
              <p className="font-display text-5xl font-semibold text-ink">
                {site.price}{" "}
                <span className="text-2xl font-normal text-soft">
                  {site.priceSuffix} license
                </span>
              </p>
              <p className="mt-1 text-lg text-soft">
                Planned launch price. No subscription required.
              </p>
              <hr className="my-6 border-ink/10" />
              <p className="text-2xl font-bold text-ink">
                Founding reservation — {site.reservationPrice}
                <span className="ml-2 rounded-full bg-sage-tint px-3 py-1 align-middle text-sm font-bold text-sage">
                  fully refundable
                </span>
              </p>
              <p className="mt-4 text-lg font-semibold text-ink">
                Here&rsquo;s the honest deal — {site.name} is in development
                right now. A founding reservation:
              </p>
              <ol className="mt-3 list-decimal space-y-2.5 pl-6 text-lg leading-relaxed text-soft">
                <li>
                  Is credited toward your {site.price} license at launch — so
                  you&rsquo;d pay {site.balanceDue} more, not {site.price}.
                </li>
                <li>
                  Is refundable any time before launch, for any reason — send
                  one email and we&rsquo;ll refund you in full, no questions
                  asked.
                </li>
                <li>
                  Is refunded in full if the product doesn&rsquo;t launch — we
                  initiate the refunds, so you won&rsquo;t have to chase us.
                </li>
                <li>
                  Gets you first access and a voice in which formats and
                  machines we test first.
                </li>
              </ol>
              <p className="mt-4 rounded-xl bg-linen px-4 py-3 text-lg font-semibold text-ink">
                It does <strong>not</strong> unlock software today — there is
                nothing to download yet, and we won&rsquo;t pretend otherwise.
              </p>
              <ReserveButton placement="pricing" className="mt-7" />
            </div>
            <div className="flex flex-col justify-center rounded-2xl border border-ink/10 bg-surface p-7 shadow-card sm:p-9">
              <h3 className="font-display text-2xl font-semibold text-ink">
                Not ready to put {site.reservationPrice} down?
              </h3>
              <p className="mt-3 text-lg leading-relaxed text-soft">
                Join the free launch list instead. We&rsquo;ll email you when{" "}
                {site.name} ships — and only about {site.name}. No spam,
                unsubscribe anytime.
              </p>
              <WaitlistLink
                placement="pricing"
                className="mt-6 inline-flex min-h-14 items-center justify-center rounded-xl border-2 border-clay px-6 py-3 text-center text-lg font-bold text-clay hover:bg-clay-tint"
              />
            </div>
          </div>
        </Section>

        {/* 14 — FAQ */}
        <Section tinted id="faq" eyebrow="Questions" title="Fair questions, straight answers.">
          <div className="mt-10 space-y-3">
            <FaqItem question="Is the app available now?">
              No. {site.name} is in active development. This page exists to
              gather founding reservations and prove to ourselves the demand is
              real before release. We&rsquo;re being deliberately upfront about
              that.
            </FaqItem>
            <FaqItem question="What exactly does the $10 reservation get me?">
              A locked-in {site.balanceDue} balance-due price (vs. {site.price}),
              first access at launch, input on the format/machine testing
              priority list — and a full refund any time before launch if you
              change your mind. Just email us; no questions asked.
            </FaqItem>
            <FaqItem question="What if the product never launches?">
              Every reservation will be refunded in full, back to your original
              payment method. We initiate those refunds ourselves — you will
              not have to chase us.
            </FaqItem>
            <FaqItem question="Is it a subscription?">
              No. The core app is planned as a {site.price} one-time purchase.
              An optional cloud-backup add-on may exist someday; it will never
              be required to use your library.
            </FaqItem>
            <FaqItem question="Does it run on Windows?">
              Yes — Windows is the first release platform.
            </FaqItem>
            <FaqItem question="What about Mac?">
              A Mac version is planned. Reserve and tell us your platform — it
              directly shapes the order we ship in.
            </FaqItem>
            <FaqItem question="Which embroidery formats will it support?">
              Planned full read/write: PES, DST, EXP, JEF, VP3, XXX. Planned
              import/read-only: HUS, VIP, plus viewing for 30+ legacy formats.
              Final compatibility is confirmed by testing before release.
            </FaqItem>
            <FaqItem question="Does it digitize embroidery designs?">
              No. {site.name} organizes, previews, converts, and exports
              finished stitch files. It is not digitizing software and
              doesn&rsquo;t claim to be.
            </FaqItem>
            <FaqItem question="Does it resize designs?">
              Only modestly and honestly: small scaling adjustments with a
              clear density note. True resizing requires re-digitizing, which
              no organizer can safely do — and we won&rsquo;t pretend
              otherwise.
            </FaqItem>
            <FaqItem question="Are my files uploaded anywhere?">
              No. Everything — scanning, previews, search, conversion — is
              designed to happen locally on your computer. Your designs never
              touch our servers.
            </FaqItem>
            <FaqItem question="Will it modify my existing designs?">
              Never in place. Your original files stay untouched where they
              are; conversions and exports always create new copies, and your
              tags and notes live in {site.name}&rsquo;s own local database.
            </FaqItem>
            <FaqItem question="Can it look inside ZIP files?">
              Yes — browsing your unextracted design ZIPs visually is a core
              planned feature. Your Downloads folder is welcome here.
            </FaqItem>
            <FaqItem question="Can it convert between formats?">
              Yes, between the six full-support formats — with plain-English
              warnings whenever a conversion inherently loses something. For
              example, DST files don&rsquo;t store true color information —
              that&rsquo;s the format, and we&rsquo;ll tell you rather than
              hide it.
            </FaqItem>
            <FaqItem question="Will it work with my machine?">
              If your machine reads one of the supported formats from USB, the
              export workflow is designed for it. We are deliberately not
              publishing a machine-by-machine compatibility list until
              we&rsquo;ve tested against real hardware — founding users&rsquo;
              machines get tested first.
            </FaqItem>
          </div>
        </Section>

        {/* 15 — Final CTA */}
        <Section center>
          <h2 className="mx-auto max-w-2xl font-display text-3xl font-semibold leading-tight text-ink sm:text-5xl">
            Your design collection deserves better than a junk drawer.
          </h2>
          <p className="mx-auto mt-6 max-w-2xl text-xl leading-relaxed text-soft">
            Reserve {site.name} for {site.reservationPrice} — credited at
            launch, refundable any time before launch, and refunded in full if
            we don&rsquo;t ship. Help us build the organizer this craft should
            have had years ago.
          </p>
          <div className="mt-9 flex flex-col items-center gap-4">
            <ReserveButton placement="final" />
            <p className="text-lg text-soft">
              Not ready to reserve?{" "}
              <WaitlistLink placement="final">
                Join the free launch list instead
              </WaitlistLink>
            </p>
          </div>
        </Section>
      </main>

      {/* 16 — Footer */}
      <footer className="border-t border-ink/10 bg-linen/60 px-5 py-10 sm:px-8">
        <div className="mx-auto max-w-5xl">
          <p className="font-display text-xl font-bold text-ink">{site.name}</p>
          <p className="mt-1 max-w-xl text-base text-soft">
            A product concept in development. This site validates interest in{" "}
            {site.name} before we build it — reservations are fully refundable
            before launch.
          </p>
          <nav className="mt-3 flex flex-wrap gap-x-6 text-base font-semibold text-clay">
            <a
              href="/refunds"
              className="inline-flex min-h-11 items-center underline underline-offset-4 hover:text-clay-dark"
            >
              Refund policy
            </a>
            <a
              href="/privacy"
              className="inline-flex min-h-11 items-center underline underline-offset-4 hover:text-clay-dark"
            >
              Privacy
            </a>
            <a
              href="/terms"
              className="inline-flex min-h-11 items-center underline underline-offset-4 hover:text-clay-dark"
            >
              Terms
            </a>
          </nav>
          <p className="mt-5 text-base text-faint">
            {site.supportEmail ? (
              <>
                Questions? Email{" "}
                <a href={`mailto:${site.supportEmail}`} className="underline">
                  {site.supportEmail}
                </a>
              </>
            ) : (
              <>Support email coming soon.</>
            )}{" "}
            · © {new Date().getFullYear()} {site.name}
          </p>
        </div>
      </footer>
    </>
  );
}
