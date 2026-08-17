# Embrary — validation website

This is the **market-validation landing page** for Embrary (working name;
*embroidery + library*), a proposed desktop app that turns folders of
embroidery files (PES, DST, JEF…) into a visual, searchable library.

**This site is not the product.** It exists to answer one question:

> Will strangers pay a refundable $10 reservation toward a future $79
> one-time license?

The product screens on the page are concept mockups built in HTML/CSS, each
labeled **"Product concept — in development."** There is no embroidery
functionality anywhere in this codebase, on purpose.

> **Why "Embrary" and not "StitchVault"?** A knockout search found
> stitchvault.co — an existing embroidery design management platform (same
> category), plus stitchvault.com and stitch-vault.com. The fallback
> StitchStash also conflicts (an existing "StitchStash" craft app and Wild
> Ginger's "Stitch-n-Stash" organizer). Embrary was the strongest clean name
> on the shortlist. To rename later, edit `lib/site.ts` (one place).

---

## 1. Run it on your computer

You need [Node.js](https://nodejs.org) 20 or newer installed. Then, in this
folder:

```bash
npm install        # one time
npm run dev        # starts the site at http://localhost:3000
```

Open http://localhost:3000 in your browser. Edit files; the page reloads
itself. Before the payment/waitlist links are configured, the buttons show a
clearly-labeled "not connected yet" notice — that's expected.

## 2. Environment variables (the site's settings)

All settings live in environment variables. Locally, copy `.env.example` to
`.env.local` and fill values in. On Vercel, add the same variables under
**Project → Settings → Environment Variables**, then redeploy.

| Variable | What it is | Example |
|---|---|---|
| `NEXT_PUBLIC_RESERVATION_URL` | Your Stripe Payment Link | `https://buy.stripe.com/abc123` |
| `NEXT_PUBLIC_WAITLIST_URL` | Your waitlist form's public link | `https://tally.so/r/abc123` |
| `NEXT_PUBLIC_PLATFORM_FORM_URL` | Optional post-purchase survey link | `https://tally.so/r/xyz789` |
| `NEXT_PUBLIC_SUPPORT_EMAIL` | Refund/support email shown on the site | `hello@embrary.com` |
| `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` | Your domain as added in Plausible | `embrary.com` |
| `NEXT_PUBLIC_SITE_URL` | Full production URL (for SEO tags) | `https://embrary.com` |

Nothing crashes when a variable is missing — the related button explains
it isn't connected yet.

## 3. Deploy to Vercel (first time, step by step)

1. Push this repository to GitHub (it likely already is).
2. Go to [vercel.com](https://vercel.com) → sign up **with your GitHub
   account** (free Hobby plan is fine).
3. Click **Add New… → Project**, pick this repository, and click **Import**.
4. Vercel auto-detects Next.js. Change nothing. Click **Deploy**.
5. ~1 minute later you get a live URL like `embrary.vercel.app`. Every push
   to the default branch deploys automatically from now on.
6. Add the environment variables (section 2) under **Settings → Environment
   Variables** → select all three environments → **Save**, then
   **Deployments → ⋯ → Redeploy** so they take effect.

### Connect your own domain

1. Buy the domain at any registrar (Namecheap, Cloudflare, etc.).
2. In Vercel: **Project → Settings → Domains → Add**, type the domain.
3. Vercel shows you exactly which DNS record to add at your registrar
   (usually an `A` record and a `CNAME` for `www`). Copy it over; wait a few
   minutes; Vercel issues HTTPS automatically.

## 4. Configure the Stripe Payment Link

1. Create a [Stripe](https://stripe.com) account and complete activation.
2. **Product catalog → Add product**: name it exactly
   `Embrary Founding Reservation (fully refundable)`, one-time price $10.
3. **Payment Links → New**: pick that product.
4. In the link's settings, set **After payment → Redirect customers to your
   website** and enter `https://YOUR-DOMAIN/thank-you`.
5. In **Settings → Business → Public details**, set the statement descriptor
   to `EMBRARY` and your support email.
6. In **Settings → Emails**, enable receipts, and add the refund promise to
   the receipt footer text, e.g.: *"Your $10 Embrary reservation is fully
   refundable any time before launch — just reply to this email. If Embrary
   doesn't launch, we will refund every reservation in full."*
7. Copy the Payment Link URL into `NEXT_PUBLIC_RESERVATION_URL`.
8. **Test it end to end**: make a real $10 purchase yourself, confirm you
   land on `/thank-you`, then refund yourself from the Stripe dashboard
   (Payments → ⋯ → Refund). This also verifies the refund path you're
   promising customers.

Refund reality check (this is what the site promises): refunds are issued
**manually** from the Stripe dashboard when a customer emails. The site
deliberately says "email us and we'll refund you" — do **not** change the
copy to "automatic" or "one-click" unless you build that.

## 5. Configure the waitlist

Use any hosted form — no email database is built here on purpose.

- **Tally** (free): create a form with one email field. Copy its share link
  into `NEXT_PUBLIC_WAITLIST_URL`. In the form's settings, set **redirect on
  completion** to `https://YOUR-DOMAIN/waitlist-thanks` — that's what makes
  the `waitlist_signup` analytics event fire.
- **MailerLite** (free tier, double-opt-in): create a signup form, use its
  hosted form URL the same way, with the same redirect if supported.

## 6. Configure analytics (Plausible)

1. Create a [plausible.io](https://plausible.io) account ($9/mo) and add
   your domain.
2. Set `NEXT_PUBLIC_PLAUSIBLE_DOMAIN` to that domain. Done — the script only
   loads when this variable is set.
3. In Plausible, the custom events appear under **Goals** once fired. Add
   these as goals: `reserve_click`, `checkout_start`, `reservation_complete`,
   `waitlist_click`, `waitlist_signup`, `pricing_view`, `scroll_50`,
   `hero_cta_click`, `faq_open`, `platform_answer`.

### How reservation completion is attributed (important)

- Ad URLs carry `utm_source` / `utm_medium` / `utm_campaign` / `utm_content`
  / `utm_term` (e.g. `?utm_source=meta&utm_campaign=validation&utm_content=zip-ad`).
- On arrival, the site stores those UTMs for the browser session and attaches
  them as properties to every custom event.
- The Stripe Payment Link is opened with a `client_reference_id` built from
  the UTMs (e.g. `meta__validation__zip-ad`), so **each payment in the Stripe
  dashboard shows which ad produced it**.
- Stripe's success redirect lands on `/thank-you`, which fires
  `reservation_complete` (once per browser session) with the stored UTM
  properties.
- Caveats, stated honestly: someone who navigates to `/thank-you` directly
  would fire the event too, and a buyer who closes the tab before the
  redirect wouldn't. Therefore the **decision metric** (completed
  reservations ÷ unique visitors) should always use the Stripe dashboard's
  payment count as the numerator. Plausible's `reservation_complete` is for
  per-source breakdowns; the `client_reference_id` in Stripe is the
  tie-breaker.
- Video events (`video_25/50/75/complete`) have a ready helper in
  `lib/analytics.ts` (`makeVideoTracker`) but no video ships with the page
  yet — wire it to the ad video's `timeupdate` event if you embed one.

## 7. Change the price or copy later

- **Name, prices, support email fallbacks**: `lib/site.ts` — one file.
- **Landing page copy**: `app/page.tsx` (sections are labeled with comments
  matching the validation kit).
- **FAQ**: also in `app/page.tsx`, each entry is a `<FaqItem>`.
- **Legal pages**: `app/privacy/page.tsx`, `app/terms/page.tsx`,
  `app/refunds/page.tsx`.
- To test $99 later: change `price` in `lib/site.ts` **and** create a new
  Stripe product/payment link if the reservation terms change.

## 8. Checks before spending ad money

```bash
npm run lint        # code style
npm run typecheck   # TypeScript
npm run build       # production build (must pass)
```

Then walk the funnel yourself on your phone: ad link with UTMs → landing
page → Reserve → real $10 checkout → /thank-you → platform answer →
self-refund from Stripe. Verify each event shows in Plausible with the right
`utm_source`.
