# Launch audit — rozbazaar.shop (customer website)

3 Dec 2026. Scope: the public customer site (`customer/`). The vendor, admin and staff sites are login-only
(`noindex` / own sub-domains) and were not part of this check. Live checks were run against https://rozbazaar.shop
(still the 1 Nov upload); everything below takes effect once `customer/` is uploaded to Hostinger.

| # | Check | Status | What was found / done |
|---|---|---|---|
| 1 | Canonical URLs | DONE | Home already had `https://rozbazaar.shop/`. Added `https://rozbazaar.shop/privacy.html` to the privacy page. `vendor.html` (a forwarder) is `noindex`. |
| 2 | Open Graph | DONE | Home already complete (1200×630 `og-customer-v3.jpg`). Added OG + Twitter tags to `privacy.html`. |
| 3 | Security headers | DONE (partly by choice) | Live: HSTS, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy were already sent. Added a CSP that lists **no sources** (`frame-ancestors 'self'; base-uri 'self'; object-src 'none'; upgrade-insecure-requests`), so it cannot block Supabase, maps, fonts or Google login. A full source-list CSP is left out on purpose: the page uses inline handlers and several CDNs, and it can't be tested against the live server here. `_headers` (unused, Netlify) mic fixed to `(self)`. |
| 4 | robots.txt | DONE | Was a 404. New `robots.txt`: allow all, disallow `/app/` (APK) and `/vendor.html`, sitemap link. |
| 5 | sitemap.xml | DONE | Was a 404. New `sitemap.xml` with the 2 public URLs (`/`, `/privacy.html`). The site is one page (screens are inside it), so there are no other routes. |
| 6 | Page titles | DONE | Home: "RozBazaar — स्लॉट बुक करें, सब्ज़ी घर पर"; privacy: "Privacy Policy — RozBazaar"; 404: "Page not found \| RozBazaar". |
| 7 | Meta descriptions | DONE | Home + privacy already had their own accurate ones. |
| 8 | Alt text | DONE | One decorative login-screen icon had no `alt` → `alt=""`. Logos have `alt="RozBazaar"`; product photos use the item name; cut-out decorations use `alt=""`. |
| 9 | Internal links | DONE | Privacy is linked from the footer, the bottom of My account and the desktop footer; privacy and 404 link back home. App screens are not separate URLs (single-page app), so only `/` and `/privacy.html` need crawlable links. |
| 10 | Custom 404 | DONE | Live server showed Hostinger's default page (status 404). New `404.html` (bilingual, home + vendor app + privacy links) via `ErrorDocument 404 /404.html`; Apache keeps the 404 status. Tested at 320 px. |
| 11 | Privacy policy | DONE — your review | `privacy.html` exists (21 Nov: location, microphone, photos, notifications, account deletion, real contact). Not legal advice — have it checked against India's DPDP Act when convenient. |
| 12 | HTTPS | DONE | Live: `http://` → 301 to `https://`, HSTS on. No `http://` resources in the page (only the SVG namespace string). |
| 13 | Exposed secrets | DONE | Searched every tracked file and the whole git history: no service-role keys, no `sb_secret_`, no private keys, no keystores, no `.env`. The Supabase publishable key in the page is public by design (all data goes through RPCs with checks). |
| 14 | Mobile / responsive | DONE (bug fixed) | Checked 320, 640×360, 768, 820, 900, 1024, 1099, 1100, 1180, 1280, 1366, 1440, 1600 px. **Bug:** the desktop/tablet top bar was 20–40 px wider than the window (Log in button cut off, sideways scroll) at 768–1440 px. Fixed: search box can shrink, the tablet basket button shows icon + count only. |
| 15 | Page speed | NEEDS YOUR CHECK | Lighthouse isn't available here. Known: `index.html` is ~870 KB (all screens + drawings in one file, gzip ≈ 200 KB); item photos are local WebP (~34 KB, lazy); 1.3.0 draws the item list from the phone's saved copy at once. Run https://pagespeed.web.dev/ on rozbazaar.shop after upload. Splitting the file is the big win but is a larger job (the `platform/` React app already does it). |
| 16 | Working forms | N/A as HTML forms | There are no `<form>` posts. Data entry (login, address, booking, message to RozBazaar) goes through Supabase RPCs, tested end-to-end earlier with the fake backend; the real ones are used daily in testing. |
| 17 | Form feedback | DONE (existing) | Buttons show progress, errors come back in Hindi/English from the server (e.g. `BELOW_MIN`, `SLOT_PAST`), success screens only after the server says ok; offline shows a clear message (1.3.0). |
| 18 | Calls to action | DONE (existing) | First screen: slot line + search + "ADD" on items; basket bar "View basket" → "Confirm booking". One main action per screen. |
| 19 | Accessibility | PARTLY | 404 page: Tab goes to "Go home" first, visible focus ring. Main app: buttons are real `<button>`s with `aria-label`s on icon buttons, `prefers-reduced-motion` respected. Not checked here: full keyboard pass, colour contrast audit, screen reader. Not a WCAG claim. |
| 20 | Browser testing | PARTLY | Chromium (desktop + mobile emulation) all widths: no errors. Firefox and WebKit/Safari are not installed in this workspace. Needs: a real Android Chrome test, a real iPhone Safari test, and the Play app. |

## Left for you
1. Upload to Hostinger `public_html`: `index.html`, `404.html`, `robots.txt`, `sitemap.xml`, `privacy.html`, `.htaccess`, `img/q/`, `app/RozBazaar.apk`, `og-customer-v3.jpg`, `.well-known/assetlinks.json`.
2. Then check: https://rozbazaar.shop/robots.txt, /sitemap.xml, /any-wrong-link (should show the new page), share the link in WhatsApp.
3. Google Search Console → add rozbazaar.shop → Sitemaps → submit `https://rozbazaar.shop/sitemap.xml`.
4. PageSpeed Insights on the live site; open the site on an iPhone (Safari) and Android (Chrome).
