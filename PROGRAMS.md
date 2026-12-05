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
| **Awin** (affiliate network; publisher ID 3113529, under jake.giebel@gmail.com) | Affiliate commissions from advertiser programs; a "Price Comparison" promotional space exists per site. | **Applications complete (7 of 7 filed 2026-11-21).** Vatrer (119703) **joined / auto-accepted** — tracking link issued. Approvals landed 2026-11: BLUETTI US (59271, tiered 5–10%) approved 2026-11-24 and LiTime US (82429) approved 2026-11-23 — both flipped to `joined` in `config/affiliate_links.json` on 2026-11-30, deep links live and redirect-verified. EcoFlow (59181, 5–8%) was approved by email 2026-11-29 and verified Joined inside Awin on 2026-11-30, but its links were OFFLINE at the advertiser level until the **2026-12-05 weekly check verified them Online** (dashboard Joined list + deep link 302s to ecoflow.com with `awc`) — flipped to `joined` that day. **Redodo Power (97969, 5–8%) was accepted 2026-12-02** and flipped to `joined` on 2026-12-05 (no catalog products yet, so no live page serves its links yet). Still pending advertiser approval: Dakota Lithium (79634, 7% commission), Jackery US (59183), Eco-Worthy (73461), Powerurus (79302), BougeRV (52765), Sun Gold Power (66184). Still open: Awin domain verification for the 4 promotional spaces, and Jay-only W-9/tax + bank payout setup (blocks payouts, not applications). **Since 2026-11-24, outbound links come from `config/affiliate_links.json`:** Vatrer, BLUETTI, LiTime and (from 2026-12-05) EcoFlow are live on Awin deep links; Redodo is `joined` in config but has no catalog products yet; on any approval, flip that advertiser's `status` to `"joined"` (catalog `url`s stay unchanged — they are product identity) AND test-fire one deep link first: it must 302 to the merchant with an `awc` parameter, not to `closedMerchant.html`. Vatrer prices can auto-refresh from the Awin feed once the `AWIN_VATRER_FEED_URL` Actions secret is set (`pipeline/awin_feed.py`; no-op until then). | All 4 sites |
| **Amazon Associates** | Affiliate commissions on Amazon product links. | **Not started — Jay-gated:** waits on Jay personally creating the Amazon account (magicwifimoney@gmail.com) on his own machine. Sites currently link to Amazon only as a no-price "Check price" search button with **no affiliate tag**. | All 4 sites (planned) |
| **Directory.stack** (directory listing) | Free directory listing / discovery referral. | Submitted 2026-11-21 for all 4 sites — **pending human review**. | All 4 sites |
| **Google Search Console + Bing Webmaster Tools** | Search indexing, sitemap monitoring. | **Live — all 4 properties verified 2026-11-21, sitemaps reading Success** in both consoles (per-site GSC meta tag + shared Bing tag ship in each homepage via the builder). | All 4 sites |

## Where the full record lives

- Application-by-application log: `AFFILIATE-APPLICATIONS.md` in this repo
- Program tracker (payout terms, affiliate IDs, what's needed from Jay):
  Notion — "Affiliate Program Signups" tracker + Battery EMD Portfolio page
- Build/launch history: `~/workspace/battery-per-wh/` (research + pipeline notes)

— Wally, 2026-12-05
