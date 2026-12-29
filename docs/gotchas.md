# Gotchas — battery EMD sites

Every entry cost real time once. Dated, with the evidence.

## Deploy / Vercel
- **Vercel Hobby author block (learned 2026-10-15):** team giebz
  blocks any git deployment whose commit author is not the team
  owner (MagicWifiMoney / Jaycub Giebel <magicwifimoney@gmail.com>)
  — blocked pre-build, no build logs. Every commit meant to deploy
  here, human or automation, must use that author AND committer
  identity. The refresh workflow already sets it; copy that, never
  improvise an identity.
- **NO REDIRECTS on EMDs — universal (Jay, confirmed 2026-11-19):**
  every exact-match domain gets its own built-out site,
  cross-linked to siblings, never 301/308'd away. The only allowed
  redirect is www → apex.
- **This repo direct-pushes to main by design** (the automation
  flow). The dated-batch-branch → one-PR rule applies to
  data-sites, NOT here. Don't "fix" the refresh workflow into a PR
  flow.
- **GitHub silently drops scheduled workflow runs** (~2 of 4/day
  landed 2026-11-21..24). That is why refresh.yml carries TWO
  offset cron slots. Don't simplify it back to one.
- **Stale prices hide themselves:** pages suppress numeric prices
  once the snapshot is >48h old. If prices look "missing," check
  the refresh watchdog / `data/fetch_log.json` before debugging
  the builder.

## Awin link status (both traps proven live)
- **Joined ≠ links live (EcoFlow, 2026-11-29 → 2026-12-05):**
  membership showed Joined while the program's link status was
  OFFLINE at the advertiser level — deep links redirected to
  `closedMerchant.html`. Links only verified Online on 2026-12-05.
  Never flip a config entry on the membership email alone.
- **A live deep link is NOT proof of approval (2026-12-05 check):**
  Eco-Worthy, BougeRV, and SunGoldPower deep links ALSO redirect
  to the merchant with tracking attached while their membership is
  still Pending in the dashboard. The dashboard membership read
  governs flips; the deep-link test only confirms link mechanics.
  Correct flip test: dashboard says Joined AND one deep link 302s
  to the merchant with the tracking parameter.
- **Account traps:** use Jay's existing Awin publisher account
  (login jake.giebel@gmail.com). Do NOT use the duplicate
  magicwifimoney signup. The Awin password in the Secure Vault is
  STALE — the current one is the saved password in oldie's Chrome.
  The Awin web session expires within hours; expect to sign in
  again on every check.

## Catalog / data
- **Never rewrite a product's catalog `url`.** It is the product's
  identity (slugs, price history, dedupe). Affiliate wrapping
  happens only at build time from `config/affiliate_links.json`.
- **EG4 has NO scrapeable live price** — never invent one. (This
  also gates comparison pages that would need EG4 data.)
- **Vatrer prices are manual browser pulls (4 rack models, in
  `config/manual_products.json`) until its feed automation is
  switched on.
- **Renogy's 51.2V listing ships variant rows on one URL** — the
  builder dedupes by URL; don't "fix" the duplicates in the feed.
- **BLUETTI's main domain has no product JSON** (it is a Hydrogen
  storefront). The fetcher polls its Shopify shop domain for the
  feed while product links display the main domain. Detail in
  `../README.md`.
- **Anker SOLIX is absent from the catalog** — no public feed and
  JS-loaded prices; it only enters via a network catalog feed.

## Records
- **Amazon Associates record conflict (found 2026-12-05):**
  `../PROGRAMS.md` says Associates is not started (Jay-gated, no
  account for the portfolio login), while
  `config/affiliate_links.json` records an Associates tag added
  2026-11-24 under Jay's personal account, used on product pages'
  check-price links. Which record governs is not recorded —
  reconcile before changing any Amazon link behavior.
- **This repo is public.** Keep credential values out of it and
  out of these docs; refer to where a credential is stored
  instead of copying it.

## Indexing (2026-12-18)
- **Sitemap lastmod is content-based, not build-date.** Pages without an
  editorial `updated` date get the date their normalized content last
  changed (dates and timestamps stripped; prices and copy still count),
  tracked in `data/sitemap_lastmod.json`. Before this, ~120 URLs per site
  claimed "changed today" on every refresh, which teaches Google to ignore
  lastmod. Don't delete the state file; the refresh workflow commits it.
- **`/go/` is disallowed in robots.txt for every crawler group.** Those are
  noindex click-redirect pages (one or two per product); crawling them
  only spends Google's small crawl allowance for a new domain. Users and
  external links to `/go/` are unaffected.
- **`/guides/` is the site index** (every sitemap URL in plain links),
  linked from the header nav and footer of every page.

## Playbook (2026-12-20)
- **Publishing gate (superseded 2026-12-28, see below):** no new pages while Search Console coverage is
  unchecked or under ~70% of the sitemap; stop lines per site are in
  `playbook-2027.md`. 12V went 136 to 187 URLs in 12 days with only 12
  tracked rankings (positions 46-78) - more pages was not the fix.
- **Analytics:** Vercel Web Analytics enabled on all four projects
  2026-12-20; `page()` and `go_page()` load `/_vercel/insights/script.js`.
  /go/ pages redirect after the script loads (max 0.6s, meta refresh at 1s
  as a fallback) so outbound clicks count as /go/ page views. Don't strip
  the script to "speed up" the redirect.
- **Verdict blocks name in-stock products only,** and multi-pack listings
  ("4 X 12V") are never called "one case". Feature claims come only from
  words in the maker's own title (`_row_feats`).

## Design system (2026-12-22)
- **Styles and scripts live in `pipeline/assets/site.css` and `site.js`,**
  minified and inlined into every page by `build_sites.py`. Site colours are
  in `THEMES`. Guides and calculators use the CSS variable names; keep them.
- **`font-display: optional` is deliberate.** With `swap`, late fonts moved
  the hero by up to 0.18 CLS on phones; optional measures 0.000. Font files
  are cached for a year (`vercel.json`), so rename the file when it changes.
- **Hover prefetch must keep excluding `/go/`,** or hovering would count as
  outbound clicks and could touch affiliate links.
- **Page hashes read only the words inside `<main>`** (`content_hash`,
  `HASH_V`). Design changes and chart updates do not move sitemap lastmod or
  trigger IndexNow. Bump `HASH_V` if the function changes; dates carry over.
- **Redesign PRs commit pipeline source only, not `sites/`.** The refresh
  job rebuilds `sites/` on main, so built files in a branch conflict within hours.
- **Charts live in `<figure>` and labels inside tables use `class="gx"`,** so
  `content_hash` skips them. Keep new graphics in one of the two, or every
  page will claim a content change.
- **Motion rule: the HTML is always the finished picture.** `site.js` adds
  `.pre` only to charts below the first screen and removes it on scroll. No
  JavaScript, reduced motion and print all show complete charts.
- **`.hero` redefines the colour variables** for its dark background, and
  `.hero .buybox` sets them back. Site hero colours are `hero2` and `glow`.
- **`price_history.json` keeps one price per store URL.** Three LiTime URLs
  list both a 12V and a 24V battery, so the 24V pages once showed a false
  $0.036/Wh record low. `load_snapshots` now drops URLs that span voltages.

## Comparison pages and sitemaps (2026-12-28)
- **Picks and comparison tables are computed at build time** in
  `content_compare.py` from listings that are open for orders, one battery
  each. Text fields in a guide may be callables. Never type a live price or
  a pick into the copy.
- **A page leaves the sitemap through `sitemap_reason()`, not by hand.** Rules
  read brand, size and page type, never price or stock, so a refresh can't
  put a page back. Any page with Google impressions goes in `SITEMAP_KEEP`.
- **Vatrer and Redodo prices are read by hand** (`config/manual_products.json`).
  Each row has a `checked` date that the tables print. Nine of 17 had moved
  between December 5 and 28, so re-read them at least every two weeks.
- **The series-string parts are read by hand too** (`SERIES_PARTS` and
  `SERIES_SPECS` in `content_compare.py`, checked December 28, 2026). Re-read
  them on the same two-week round. A 12V battery joins that table only when
  its maker states both a discharge rating and four in series.
- **The charging cards and the compatibility matrix are read by hand**
  (`CHARGE_*` in `content_compare.py`, `MX_*` in `content_guides.py`, checked
  December 28, 2026). Inverter makers reissue battery lists often (Growatt
  LV48-0028 and Deye LV48-0135 were both issued the week before), so re-read
  the matrix on the two-week round. wfcotech.com and vatrerpower.com refuse
  scripted fetches (403 / Cloudflare): read WFCO through the Internet
  Archive copy of its own URLs and Vatrer through vatrerpower.ca. Schneider's
  battery list (XW Pro guide 990-6359) was not reachable on se.com at all.
- **A feed can say "available" for a battery on backorder** (Renogy does), so
  the copy says "open for orders", not "in stock and shipping".
- **The Tier 2 tables are read by hand too** (the Tier 2 block in
  `content_compare.py`, sources read December 29, 2026): ResMed CPAP amps, Minn
  Kota and MotorGuide motor draws, Trojan lead-acid Ah, eight makers' voltage
  charts and five makers' BMS protection steps. ResMed prints amps, not Wh per
  night, so the CPAP Wh figures are labelled as our arithmetic. Minn Kota's help
  center and motorguide.com return 403 to scripted fetches: read Minn Kota
  through its help-center API (`/api/v2/help_center/en-us/articles/<id>.json`)
  and MotorGuide through the Internet Archive. The LiTime and Redodo manuals
  are image-only PDFs, so render the pages to read them. The CPAP page stays
  `editorial_only` (Dec 14 decision): no picks, no buy links.
- **The Tier 3 tables are read by hand** (the Tier 3 block in
  `content_compare.py`, sources read December 29, 2026). `CAP_TESTS` lists a
  capacity result only when the measured figure is in the tester's text or a
  published table and the unit maps to one listing we price; `CAP_UNUSED` says
  why every other tester source was left out. Most testers state the figure
  only in the video. `WV_YEARS`, `WV_CYCLES` and `WV_READ` hold the warranty
  and cycle figures read on the makers' pages; brand-level warranty rules live
  in `_wv_years()`. On Dec 29 every maker store we price (Shopify) started
  returning 403/429 to this machine after a per-product crawl, so most cycle
  ratings and all Renogy SKUs (Renogy's warranty is per SKU, version A9 table)
  are "Not read*". Re-read them with one paginated `/products.json` request per
  store, spaced out, never a per-product crawl. Renogy's FAQ still links the
  older A7 warranty PDF; A9 (May 2026) is the current one.

## Tier 3 data products (2026-12-29)
- **The price record keeps 365 days** (`HISTORY_KEEP_DAYS` in
  `fetch_prices.py`, raised from 35 on December 29, 2026). The price index on
  12vlifepo4battery.com/lifepo4-price-index/ and the product-page history
  tables are only as deep as this window: at 35 days the index deleted its own
  oldest week every refresh. At about 9 MB per 35 days the compact
  `data/price_history.json` nears GitHub's 100 MB file limit around a full
  year, so watch its size.
- **Stock and compare-at prices are recorded only in git history** (every
  refresh commits `data/products.json`). `pipeline/market_history.py` reads
  that history into `data/market_behaviour.json`. The refresh workflow checks
  out one commit with no history, so it can't run in the build: re-run it by
  hand on the two-week round. The page prints its window and computed date.
- **Cold and BMS figures are read by hand** (`COLD_SPECS` in
  `content_data.py`, checked December 29, 2026), keyed by catalog URL like
  `SERIES_SPECS`. A field the maker doesn't publish is None and prints a dash.
  Vatrer: vatrerpower.com product data is readable through `/products/<handle>.js`
  even though its pages return 403; the vatrerpower.ca spec tables are used only
  where the .ca SKU is the .com SKU plus "-CA". LiTime, Vatrer and some
  SunGoldPower data sheets are image-only PDFs, so their figures are missing,
  not unknown to the maker.
- **`prices.csv` columns are append-only.** The first ten have been there since
  launch; new columns go on the end so old readers keep working.
- **`polish()` in `build_sites.py` adds markup, never words (UX batch 6,
  2026-12-29).** It wraps every table in `.tw`, right-aligns all-figure
  columns, marks 5+ column tables `.wide`, tags matrix verdict cells
  (`v-yes`, `v-part`, `v-no`, `v-none`), and turns a few listed paragraphs
  into callouts (`_CALLOUTS`). Because `content_hash` strips tags, none of
  this moves sitemap lastmod. Keep it that way: new text belongs in the
  content modules, inside a `<figure>` (charts), or outside `<main>`.
- **Page-specific CSS travels with its markup.** The price index chart
  carries its own `<style>` (`content_data.IX_CSS`) so the shared CSS that
  every page inlines does not grow for one page.
