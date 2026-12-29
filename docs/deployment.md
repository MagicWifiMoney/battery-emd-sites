# Deployment & configuration — battery EMD sites

## Sites and Vercel projects
Vercel team **giebz** (`team_gKylAwRPTijImb5afYKbtCih`), Hobby plan.
Every project is git-connected to this repo with Root Directory =
`sites/<domain>`. Domains were bought via Vercel at $12.03 each,
auto-renew ON, registrant Jacob Giebel / SBFX LLC.

| Domain | Vercel project | Accent | Sitemap URLs (2026-11-24) |
|---|---|---|---|
| 48vlifepo4battery.com | prj_0jIcnOhTWzOY9Uo7myGMhTMXLID4 | amber #d97706 | 56 |
| 12vlifepo4battery.com | prj_O0nS2oWSr1SCFsBfnpeXXfHSlQ0G | blue #2563eb | 110 |
| 24vlifepo4battery.com | prj_vzoYrzCE4hAzoCcQMBHYYmSvm95r | teal #0d9488 | 37 |
| serverrackbatteries.com | prj_8wFrw1exH0bydVHvMy6HmFsrhZAK | violet #7c3aed | 32 |

Canonical local working copy (per the portfolio hub):
`~/workspace/battery-per-wh/stage-a/`.

## Deploy flow — direct push to main (by design)
- Pushing to `main` deploys all four projects. This repo is EXEMPT
  from the dated-batch-branch → single-PR rule that governs
  data-sites: its automation commits and pushes straight to `main`,
  and manual changes follow the same flow.
- The refresh workflow commits as Jaycub Giebel
  <magicwifimoney@gmail.com> — that identity is load-bearing, see
  `gotchas.md` (Vercel Hobby author block).

## Automation: price refresh (GitHub Actions)
`.github/workflows/refresh.yml` ("Battery EMD price refresh",
Actions ID 425610157):
- Two cron slots — `17 */6 * * *` and `47 1,7,13,19 * * *` UTC —
  because GitHub silently drops many scheduled runs (see gotchas).
  Concurrency group `price-refresh`, no cancel-in-progress.
- Steps: `pipeline/fetch_prices.py` (maker Shopify feeds →
  `data/products.json`) → `pipeline/awin_feed.py` (Vatrer prices from the Awin product feed (a no-op until the feed
  URL is provided to the workflow as an Actions secret) →
  `pipeline/build_sites.py` → commit + push to `main` if anything
  changed (which redeploys all four sites).
- Cost rule (Jay, 2026-11-20): GitHub Actions is approved for this
  refresh ONLY because it runs at $0 inside the free allowance
  (the repo is public). Do not move it onto anything billable.

## Watchdog and IndexNow
- Watchdog cron `battery-emd-actions-watchdog` (daily ~09:52 CT):
  last refresh succeeded within 8h + all 4 sites HTTP 200; IndexNow
  ping when healthy; alerts only when unhealthy (prices count as
  stale after 72h unfixed). Last recorded state: healthy, 2026-11-24.
- IndexNow: handled by `pipeline/indexnow_ping.py`; the portfolio
  IndexNow key file is live at the web root of all 4 sites
  (verified 2026-11-29). The key value itself lives in the pipeline
  script — do not copy it into docs.

- `indexnow-changed.json` keeps every URL that changed in the last 36
  hours (it used to hold only the latest refresh, so one daily ping
  missed the others). `changed_at` says when each one changed.

## Domains
- Each generated `vercel.json` sends www to the apex (308, same path).
  That is the only redirect allowed on these domains. Dead addresses get
  the site's own `404.html`, never a redirect.

## Affiliate link configuration
- Single swap point: `config/affiliate_links.json`.
  `pipeline/build_sites.py` applies it at build time; only entries
  with status `joined` change outbound Buy/View hrefs. A product's
  catalog `url` is NEVER rewritten — it is the product's identity
  for slugs, price history, and dedupe.
- On an advertiser approval: flip that entry's status to `joined`,
  add the date, and test-fire one deep link first (see gotchas for
  the two ways this check can mislead).
- Current link state and program terms: `../PROGRAMS.md` (canonical)
  and `../AFFILIATE-APPLICATIONS.md` (log).

## Search consoles
- GSC + Bing Webmaster: all 4 properties verified 2026-11-21,
  sitemaps reading Success in both (per-site GSC meta tag + shared
  Bing tag ship in each homepage via the builder).
- A service-account identity ("botti-485") was added as Owner on all
  4 GSC properties 2026-11-25; the ownership matrix is at
  `~/workspace/gsc-api/SHARING.md` and its key file lives outside
  this repo (never commit it).

## Secrets handling
- This repo is public. Secret audit clean 2026-11-20 (hub record).
  No credential values in the repo or in these docs — workflow
  secrets are referenced by name only, in the workflow file.
- Awin sign-in: the password stored in the Secure Vault is STALE;
  the current one is the saved password in oldie's Chrome
  (see gotchas).
