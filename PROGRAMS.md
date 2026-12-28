# Programs — battery-emd-sites ($/Wh battery comparison sites)

_Last updated: 2026-12-05 — Wally_

The four live sites in this repo — 48vlifepo4battery.com,
12vlifepo4battery.com, serverrackbatteries.com, 24vlifepo4battery.com —
publish live manufacturer-store prices ranked by price per watt-hour
($/Wh). They monetize through the affiliate programs below. The detailed
application log is in [`AFFILIATE-APPLICATIONS.md`](AFFILIATE-APPLICATIONS.md)
in this repo; this file is the summary + status map.

## Programs

| Program | What it pays / does | Status (2026-12-05) | Applies to |
|---|---|---|---|
| **Impact** (affiliate network; account 8279972, under magicwifimoney@gmail.com) | Affiliate commissions from battery/power brands; the four domains are registered as media properties, each verified by a public site-verification tag in the homepage. | **Live — all 4 properties Connected** (24V added + verified 2026-11-21, property ID 9204903). Payout still gated on Jay-only Finance/tax steps + the Verify Email click in Impact. | All 4 sites |
| **Awin** (affiliate network; publisher ID 3113529, under jake.giebel@gmail.com) | Affiliate commissions from advertiser programs; a "Price Comparison" promotional space exists per site. | **Applications complete (7 of 7 filed 2026-11-21).** Vatrer (119703) **joined / auto-accepted** — tracking link issued. Approvals landed 2026-11: BLUETTI US (59271, tiered 5–10%) approved 2026-11-24 and LiTime US (82429) approved 2026-11-23 — both flipped to `joined` in `config/affiliate_links.json` on 2026-11-30, deep links live and redirect-verified. EcoFlow (59181, 5–8%) was approved by email 2026-11-29 and verified Joined inside Awin on 2026-11-30, but its links were OFFLINE at the advertiser level until the **2026-12-05 weekly check verified them Online** (dashboard Joined list + deep link 302s to ecoflow.com with `awc`) — flipped to `joined` that day. **Redodo Power (97969, 5–8%) was accepted 2026-12-02** and flipped to `joined` on 2026-12-05; **Redodo: 13 products live in the catalog as of 2026-12-05** (full lineup added to `config/manual_products.json` from live redodopower.com pulls — 8 on the 12V site, 4 on the 24V site, 1 on the 48V site), so its `awinmid=97969` deep links now serve on live product pages. **BougeRV (52765, 6–10%) was accepted 2026-12-24** (Awin Activity Stream, verified in the dashboard Joined list with Link Status Online + deep-link 302 with `awc` at the 2026-12-28 weekly check) and flipped to `joined` in `config/affiliate_links.json` that day. **BougeRV: 3 products live in the catalog as of 2026-12-28** (added to `config/manual_products.json` from live bougerv.com pulls — the full bare-LiFePO4 lineup is three 12V 100Ah models, all on the 12V site; the Group 24 is in stock at $269.99, the standard and self-heating models are sold out at the store and recorded `available: false`), so its `awinmid=52765` deep links now serve on live product pages. Still pending advertiser approval: Dakota Lithium (79634, 7% commission), Jackery US (59183), Eco-Worthy (73461), Powerurus (79302). Sun Gold Power (66184) was rejected 2026-12-07. Still open: Awin domain verification for the 4 promotional spaces, and Jay-only W-9/tax + bank payout setup (blocks payouts, not applications). **Since 2026-11-24, outbound links come from `config/affiliate_links.json`:** Vatrer, BLUETTI, LiTime, EcoFlow and Redodo are live on Awin deep links; every other product routes to Amazon under the link policy below. On any approval, flip that advertiser's `status` to `"joined"` (catalog `url`s stay unchanged — they are product identity) AND test-fire one deep link first: it must 302 to the merchant with an `awc` parameter, not to `closedMerchant.html`. Vatrer prices can auto-refresh from the Awin feed once the `AWIN_VATRER_FEED_URL` Actions secret is set (`pipeline/awin_feed.py`; no-op until then). | All 4 sites |
| **Amazon Associates** | Affiliate commissions on Amazon product links. | **Live:** tag `jacobgiebel-20` (Jay's personal Associates account) configured in `config/affiliate_links.json` since 2026-11-24. Since 2026-12-05 it is also the default outbound route for every product whose brand has no joined affiliate program (see Link policy below) — search links only, no Amazon prices shown. | All 4 sites |
| **Directory.stack** (directory listing) | Free directory listing / discovery referral. | Submitted 2026-11-21 for all 4 sites — **pending human review**. | All 4 sites |
| **Google Search Console + Bing Webmaster Tools** | Search indexing, sitemap monitoring. | **Live — all 4 properties verified 2026-11-21, sitemaps reading Success** in both consoles (per-site GSC meta tag + shared Bing tag ship in each homepage via the builder). | All 4 sites |

## Link policy

Link policy (Jay, 2026-12-05): outbound links go only to joined affiliate partners; everything else routes to Amazon with tag jacobgiebel-20. When a pending brand approves, the weekly Awin check flips it to joined and its pages automatically return to tracked maker deep links.

Implemented in `pipeline/build_sites.py` (`out()`): a joined program's Awin deep link when one matches the product's host, otherwise the Amazon search link for the model. Products stay in the catalog and price tables regardless — only the rendered Buy/View href changes; the catalog `url` field never changes. At the 2026-12-05 build, 61 distinct catalog products switched from plain maker links to Amazon links (by site pool: 39 of 101 on 12V, 5 of 23 on 24V, 17 of 39 on 48V incl. the rack pool, 9 of 14 on server rack).

## Where the full record lives

- Application-by-application log: `AFFILIATE-APPLICATIONS.md` in this repo
- Program tracker (payout terms, affiliate IDs, what's needed from Jay):
  Notion — "Affiliate Program Signups" tracker + Battery EMD Portfolio page
- Build/launch history: `~/workspace/battery-per-wh/` (research + pipeline notes)

— Wally, 2026-12-05
