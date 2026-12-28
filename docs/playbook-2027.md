# Battery sites vs the 2027 affiliate playbook (Dec 20, 2026)

Sites: 12vlifepo4battery.com, 24vlifepo4battery.com, 48vlifepo4battery.com, serverrackbatteries.com.
Indexable URLs today (sitemaps): 12V 187, 24V 56, 48V 76, server rack 47.
Growth: 12V went from 136 to 187 URLs between Dec 8 and Dec 20 (+51 in 12 days). 24V 48 to 56, 48V 60 to 76, rack 37 to 47.
Rankings we can see (DataForSEO, Dec 17): 12 tracked keywords, positions 46 to 78, none on 24V, no backlinks.

Status key: Pass, Partial, Missing. "Now" is after the Dec 20 build.

| # | Rule | Before | Now | Evidence and what changed |
|---|---|---|---|---|
| 1 | EMDs/PMDs | Pass | Pass | All four are exact-match domains; no redirects except www to apex. |
| 2 | As small as possible | 12V Partial, others Pass | same | 12V carries 187 URLs incl. 25 "how long will 12V X run Y" pages. Stop lines below. |
| 3 | Money pages first | Pass | Pass | Capacity clusters, product pages, cheapest, alternatives and vs pages on all four. Gap: the brands buyers keep naming (see consensus.md) are mostly not in our catalog. |
| 4 | Humans first | Partial | Partial | Data is honest (maker prices, no ratings), but no hands-on testing or photos, and guides were shipping near-daily. This pass added no new pages. |
| 5 | Format matches intent | Pass | Pass | Price tables on every money page; calculators on 12V, 24V, 48V (rack links to 48V's); vs pages. No video. |
| 6 | Information gain | Partial | Partial+ | Product pages already had our own price trend. New: "Our price record" on 55 money pages (home, clusters, hubs) from 181 snapshots since Nov 21: median $/Wh then vs now and the lowest $/Wh we ever recorded. Still missing: measurements, teardown photos, experiments (needs physical batteries). |
| 7 | Study the consensus | Missing | Partial | Research in consensus.md. Main finding: Google results for these terms are AI listicle farms and seller pages; the brands they and boating press name (Dakota, RELiON, Battle Born, Epoch, EG4, SOK, Ruixu) are mostly absent from our tables. |
| 8 | Social + parasite | Partial | Partial | A battery-only parasite test has run since Dec 5 outside this repo (review was due Dec 19). No owned social profiles. Plan and ready drafts in social-and-parasite-plan.md. |
| 9 | Publish at indexation speed | Missing | Partial | Search Console (checked Dec 20 in Jay's Chrome): 47 of about 350 pages indexed; 12V 2%, 24V 9%, 48V 21%, rack 47%. Publishing gate added: no new pages on any site until coverage passes about 70%. |
| 10 | Buyer-journey links | Partial | Pass | "Your next step" box on 192 pages (guides to the matching money table plus the calculator); product pages point to their class table. |
| 11 | Impatient buyers | Missing | Pass | "Quick verdict" (Buy A if / Buy B if / Avoid both if / Third option) on 173 pages; "Buy it or skip it" on 161 product pages. Built from the table's numbers and features named in maker listings. Top picks and the "Best value" tag now only name in-stock products. |
| 12 | GSC leads expansion | Partial | Partial | Read GSC Dec 20: 1,333 impressions in 3 months, 1,160 of them on 48V. Refreshed the 48V charging guide for the voltage searches it already gets. |
| 13 | Refresh before publishing | Partial | Pass (this pass) | Zero new pages. Removed sale banners and emoji from product titles (138 pages had "Flash Sale"), fixed a broken internal link, stock-aware picks, verdict and record blocks on existing pages. |
| 14 | Diversify traffic | Partial | Partial | Google and Bing (IndexNow) set up, AI crawlers allowed, llms.txt on all four. Nothing on YouTube, Reddit, Pinterest yet. |
| 15 | Revenue per 1,000 visitors | Missing | Partial | Vercel Web Analytics switched on for all four projects (free, cookieless) and the script ships on every page, including /go/ redirects, so visitors and outbound clicks are now counted. Commissions live in Awin, Impact and Amazon dashboards. Template in rpm-plan.md. |
| 16 | Automate the boring stuff | Partial | Pass | Already: price refresh every 6h, stale prices hidden past 72h. New `pipeline/site_audit.py` after every refresh: 20,792 internal links checked (found and fixed 1), 178 of 413 feed rows listed unavailable, 6 dropped from feeds in 7 days, biggest price moves, outbound routing counts. Weekly workflow checks every Awin deep link for closed-merchant redirects. |
| 17 | Know when to stop | Missing | Pass | Stop lines below, also written into the repo docs. |

## Update, December 28, 2026
- The "no new pages until about 70% is indexed" gate was our own rule. Jay asked for more comparison and long-tail pages on Dec 28, so it no longer blocks them. Pace: a few pages per site, then wait for Google to index them before the next batch.
- Sitemaps now list only pages worth crawling (341 URLs to 230). The rules and the reasons are in `pipeline/content_compare.py` (`SITEMAP_KEEP`, `SITEMAP_DROP`, `product_keepers`). Pages left out stay online.
- One search, one page. Before adding a page, check that no page on any of the four sites already answers the search. The golf cart fit guide drafted on Dec 18 was dropped for that reason: /golf-cart-batteries/ covers it.

## Stop lines (rule 17)
- serverrackbatteries.com (47 URLs): done building. Refresh only. One exception worth considering later: an EG4 explainer (4,400 searches a month) if EG4 ever gets a price source.
- 24vlifepo4battery.com (56 URLs): done building. It has no tracked rankings yet, so more pages will not fix that; links and time will.
- 48vlifepo4battery.com (76 URLs): hold. New pages only for a brand that gets approved in Awin or Impact.
- 12vlifepo4battery.com (187 URLs): freeze. No new pages until Search Console shows most of the sitemap indexed. If coverage is low, merge or noindex the weakest runtime pages (needs Jay's yes).

## Decisions for Jay
1. Search Console is read (see the section below). Coverage is low on all four.
2. The 12V freeze is now backed by data (4 of 172 pages indexed). Whether to merge the 25 runtime pages into fewer, stronger pages is your call.
3. Affiliate programs for the brands buyers keep naming (Epoch, RELiON, SOK; Dakota is pending in Awin).
4. Social accounts (Reddit, YouTube, Pinterest) are yours to open; drafts are ready.
5. Monthly commission totals from Awin, Impact and Amazon for the revenue per 1,000 visitors sheet.

## Publishing gate (rule 9, binding for every agent from Dec 20, 2026)
Before adding any new page to any of the four sites:
1. Check Search Console page indexing for that property. If fewer than about 70% of its sitemap URLs are indexed, do not publish; refresh an existing page instead.
2. Respect the stop lines above (rack and 24V: refresh only; 48V: only newly approved brands; 12V: frozen).
3. Prefer improving a page that already gets impressions (rule 13).
Pruning, noindexing or redirecting pages waits for Jay (and redirects stay banned except www to apex).

## What runs automatically
- `pipeline/site_audit.py` after every refresh build: report in `data/audit_report.json` and `docs/audit-latest.md`.
- `.github/workflows/audit-weekly.yml` (Mondays): same audit plus an Awin deep-link check.
- Vercel Web Analytics is on for all four projects (Dec 20); /go/ page views count outbound clicks. See the revenue per 1,000 visitors plan in the channel's project files.

## Search Console check (Dec 20, 2026, read in Jay's Chrome)
Page indexing (Google's report, last updated about Dec 18) and search performance for the last 3 months:

| Site | Indexed | Not indexed | Share indexed | Clicks | Impressions | Avg position |
|---|---|---|---|---|---|---|
| 48vlifepo4battery.com | 16 | 59 (38 crawled, 20 discovered, 1 noindex) | 21% | 12 | 1,160 | 15.8 |
| serverrackbatteries.com | 22 | 25 (15 crawled, 9 discovered, 1 noindex) | 47% | 0 | 130 | 41 |
| 24vlifepo4battery.com | 5 | 50 (25 crawled, 25 discovered) | 9% | 0 | 27 | 32.5 |
| 12vlifepo4battery.com | 4 | 168 (31 crawled, 137 discovered) | 2% | 0 | 16 | 40.4 |

What it means:
- Google has indexed 47 of roughly 350 pages. "Discovered, not indexed" means Google knows the page and chose not to crawl it yet; it is the classic sign of publishing faster than a new domain earns crawl budget. 12V is the extreme case: 137 pages waiting.
- All 12 clicks so far came from the 48V homepage (905 impressions). Its next pages by impressions are the charging guide (137, for "absorption voltage" and "full charge voltage" searches), the server rack hub (54) and the golf cart hub (24).
- Publishing gate result: every site is under 70% indexed, so no site gets new pages. Work goes into links, refreshes of the pages above, and waiting for Google.
- Refresh shipped from this: a "full charge voltage" answer on the 48V charging guide, which already ranks for "absorption voltage lifepo4 48v".

## Dec 22, 2026: 12V runtime pages folded (Jay: "Fold them in")
The 25 "how long will a 12V battery run X" pages (hub, 23 generated pages, the hand-written 100Ah fridge guide) had no clicks or impressions in Search Console through Dec 20 and sat among the 168 unindexed 12V pages. They were removed (no redirects, per the house rule). Their runtime tables, method, worked example and per-load notes now render on the 12V 100Ah, 200Ah and 314Ah capacity pages (`#runtime`), the fridge guide's sections on the 100Ah page (`#fridge-runtime`), and the all-loads table on the runtime calculator (`#runtime-table`). `content_runtime_matrix.runtime_pages()` is no longer called, so the price refresh cannot recreate them. 12V sitemap: 187 to 162 URLs.
