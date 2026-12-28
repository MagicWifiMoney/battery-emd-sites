# Affiliate applications — battery EMD sites (prepped 2026-11-20)

## Live sites (use these in every application)
- https://48vlifepo4battery.com — 48V LiFePO4 battery price tracker
- https://12vlifepo4battery.com — 12V LiFePO4 battery price tracker
- https://24vlifepo4battery.com — 24V LiFePO4 battery price tracker (added 2026-11-21)
- https://serverrackbatteries.com — server rack battery price tracker

## Application status — 2026-11-21

### Impact — COMPLETE
- Account 8279972 (Quiet Coyote LLC, login magicwifimoney@gmail.com).
- All four sites added as properties and verified "Connected" (24V property ID 9204903, verified 2026-11-21).
- Marketplace application declined earlier (does not block direct brand partnerships).
- Payout setup (bank, tax, identity verification, email-verify click) is Jay-only and still open — blocks payouts, not applications.

### Awin — applications COMPLETE 2026-11-21
- Existing publisher account 3113529 (login jake.giebel@gmail.com; approved 2026-10-03). Password reset by Jay 2026-11-21.
- Promotional spaces added for all four battery sites (sectors: DIY, Green (Eco friendly), Home & Garden).
- Brand applications (Advertisers → Join Programs), each with a tailored message naming all four trackers:
  - Dakota Lithium (79634) — SUBMITTED, pending approval. 7% / 30-day cookie, ~$1,000 AOV, no product feed. Contact bjohnson@dakotalithium.com.
  - Vatrer (119703) — JOINED (auto-accepted on application). Tracking link: https://www.awin1.com/cread.php?awinmid=119703&awinaffid=3113529 (deep links append &ued=<url-encoded target>). Product feed = Yes — future path to automate Vatrer prices instead of manual re-pulls.
  - BLUETTI US (59271) — APPROVED 2026-11-24 (Awin welcome email). Tiered 5–10%, 30-day cookie, data feed. Terms bar TM bidding (consistent with our no-brand-bidding stance). Deep links LIVE in `config/affiliate_links.json` (status `joined`) since 2026-11-30, redirect-verified with Awin tracking (awc) attached.
  - EcoFlow (59181) — APPROVED by email 2026-11-29; VERIFIED in Awin 2026-11-30: membership is Joined BUT the program's Link status is OFFLINE at the advertiser level (no creatives), so deep links redirect to `awin1.com/closedMerchant.html?mid=59181`. Held at `pending` in `config/affiliate_links.json` until Awin shows links Online; fallback route is EcoFlow on Impact. 5–8% (Awin shows a 7-day cookie), covers the US store. **UPDATE 2026-12-05: links are now ONLINE — dashboard Joined list confirmed + test deep link 302s to ecoflow.com with `awc`; flipped to `joined` in `config/affiliate_links.json` (joined date 2026-12-05 = links-online date).**
  - Jackery US (59183) — SUBMITTED, pending approval.
  - Redodo Power (97969) — **APPROVED 2026-12-02** (Awin Activity Stream: "Redodo Power accepted MN Cannabis Hub on to the Redodo Power programme"); verified in the dashboard Joined list 2026-12-05 + deep link 302s to redodopower.com with `awc`; flipped to `joined` in `config/affiliate_links.json`. 5–8%, 30-day cookie. **Full lineup added to the catalog 2026-12-05: 13 products live** (8 on the 12V site, 4 on 24V, 1 on 48V; the 12V 300Ah is recorded available=false — Redodo lists it sold out / being phased out), so live pages now serve its `awinmid=97969` deep links.
  - Eco-Worthy (73461) — SUBMITTED, pending approval. Product feed = Yes.
- Join-dialog note: the Promotion dropdown cannot be set via automation; applications were filed under the default "Content" with the four sites named in the message.
- Payout setup (W-9/tax, bank) is Jay-only and still open.
- Not applied (spotted in directory, candidates only): Powerurus, YOSE POWER US.

### Awin — battery-leftover sweep, 2026-11-21 evening (Jay's ask)
- Directory searched for every catalog brand + adjacent brands (battery, solar, Renogy, LiTime, Anker, Battle Born, BougeRV, Rich Solar, WindyNation, HQST, SunGoldPower, Goal Zero, Victron, Ruixu, EG4).
- NEW applications filed, all SUBMITTED / pending approval:
  - LiTime (82429, US) — APPROVED 2026-11-23 (Awin: "You are now approved onto the LiTime Affiliate program"). Directory: 12.21% conv, 86.27% approval, USD 1.28 EPC, 72-day payment, product feed = No. Deep links LIVE in `config/affiliate_links.json` (status `joined`) since 2026-11-30, redirect-verified with Awin tracking (awc) attached. Contact aptshopmkt02@amperetime.com. (A second "litime" program for another region, feed = Yes, also exists.)
  - Powerurus (79302) — 7% / 30-day cookie, product feed = Yes, 50% conv, 100% approval, USD 13.30 EPC. Not in the catalog yet; application offered to add its lineup via the feed.
  - BougeRV (52765) — **APPROVED 2026-12-24** (Awin Activity Stream: "Bougerv accepted MN Cannabis Hub on to the BougeRV programme"); verified in the dashboard Joined list + Link Status Online + deep link 302s to bougerv.com with `awc` at the 2026-12-28 weekly check; flipped to `joined` in `config/affiliate_links.json`. 6–10% / 30-day cookie, ~$500 AOV, product feed = Yes, 2.48% conv, USD 0.53 EPC. In the catalog since 2026-12-28 (3 products, all 12V site; see the BougeRV catalog note below). RV/trolling-motor fit. Contact affiliate@bougerv.com.
  - Sun Gold Power Co.,Ltd (66184) — **DECLINED 2026-12-07** (Awin Activity Stream, ~13h before the 2026-12-07 weekly check: "Sun Gold Power Co.,Ltd has rejected your invitation", advertiser note "No URL given"; dashboard Rejected tab confirms, sole entry). 6%, ~$1,000 AOV, product feed = No, 2.12% conv, USD 2.20 EPC. Already in the catalog (SG48200T); its links stay on the Amazon fallback per the link policy. No reapplication without Jay's word (Awin notes reapply may be possible 30 days after a rejection).
- Candidates only (not applied): YOSE POWER US (launched 2026-11-11, stats n/a, e-bike battery focus), Shop Solar (kit retailer, no feed, USD 0.30 EPC), Better Battery Co. (consumer battery subscription, USD 0.10 EPC — not LiFePO4).
- NO Awin program exists for: Renogy, Anker/Anker SOLIX, Battle Born, Rich Solar, WindyNation, HQST, Goal Zero, Victron, Ruixu, EG4. Their programs (where they exist) live off-Awin.
- Session note: the Awin web session expires within hours; Chrome's saved password on oldie (Jay's reset password) signs back in cleanly in one attempt.

### Amazon Associates — blocked on Jay
- magicwifimoney@gmail.com has no Amazon account; Jay must create it himself, then the Associates application runs from oldie. Stop at the tax interview and bank details.

## Link policy + Redodo catalog (2026-12-05)

- **Link policy (Jay, 2026-12-05):** outbound links go only to joined affiliate partners; everything else routes to Amazon with tag jacobgiebel-20. When a pending brand approves, the weekly Awin check flips it to joined and its pages automatically return to tracked maker deep links. Implemented in `pipeline/build_sites.py` (`out()`); 61 distinct catalog products switched to Amazon links at the first policy build. Full text in `PROGRAMS.md` → Link policy.
- **Redodo catalog add (2026-12-05):** 13 products added to `config/manual_products.json` from live redodopower.com `.js` pulls (prices re-pulled at build time; the draft's Self-Heating price was stale — live $251.99, not $279.99). 12V ×8, 24V ×4, 48V ×1 (the 51.2V 100Ah is an ABS drop-in, typed bare-battery so it lands on the 48V site, not server rack).
- **BougeRV catalog add (2026-12-28):** 3 products added to `config/manual_products.json` from live bougerv.com pulls (products.json + product pages, verified 2026-12-28). BougeRV's full bare-LiFePO4 lineup is three 12V 100Ah models — no 24V/48V/200Ah+ bare batteries are listed — all land on the 12V site: 12V 100Ah Group 24 ($269.99, in stock), 12V 1280Wh/100Ah ($259.99, sold out at the store, `available: false`), 12V 1280Wh/100Ah Self-Heating ($439.99, sold out at the store, `available: false`). Product pages serve Awin deep links with `awinmid=52765`.

## Awin status check log (weekly check, Jay-approved 2026-12-05)

- **2026-12-28 (weekly check):** Signed into Awin on oldie (publisher 3113529) and read My Programs (Joined/Pending/Rejected/Suspended/Closed), the Activity Stream, and Advertiser Performance reports. **FLIP: BougeRV (52765) pending → joined.** Activity Stream: "Bougerv accepted MN Cannabis Hub on to the BougeRV programme" (grouped "4 days ago" = 2026-12-24); dashboard Joined list confirms BougeRV with Link Status Online (green), and a test deep link 302s to bougerv.com with an `awc` parameter — approval is live, so flipped to `joined` (joined date 2026-12-24) in `config/affiliate_links.json` this run. BougeRV has NO products in the catalog yet, so no live product pages serve its links yet; the flip takes effect automatically when BougeRV products are added. Terms: 6–10% / 30-day cookie, product feed = Yes. **Joined (6 battery): Vatrer, BLUETTI US, EcoFlow, Redodo Power, LiTime, BougeRV (NEW)** — all six show Link Status Online in the Joined list; EcoFlow still Online (Impact fallback check not required). **Still pending (4 battery): Dakota Lithium, Jackery US, Eco-Worthy, Powerurus.** **Rejected (2, unchanged): Sun Gold Power Co.,Ltd (66184)** (already reported 2026-12-07; reapply only from 2027-01-07 on Jay's word) **+ OUPES** (non-battery, unchanged). Suspended (0), Closed (0). **Duplicate litime 71451: still Joined, 0 clicks** — no links routed through it per policy; keep-or-withdraw remains Jay's open decision. **Performance:** Lifetime 231 clicks, 0 sales, $0.00 commission (prior run 2026-12-21: 180 clicks, 0 sales, $0 — delta +51 clicks, 0 sales). Last 7 days (2026-12-22 to 2026-12-28): 50 clicks, 0 sales, $0.00. By program lifetime clicks: LiTime 82429 = 140 (+34 vs 106), Vatrer 119703 = 45 (+10 vs 35), Redodo 97969 = 24 (+4 vs 20), BLUETTI 59271 = 15 (+2 vs 13), EcoFlow 59181 = 7 (+1 vs 6), BougeRV 52765 = 0, litime 71451 = 0. By program last 7 days: LiTime 33, Vatrer 10, Redodo 4, BLUETTI 2, EcoFlow 1, BougeRV 0.
- **2026-12-21 (weekly check):** Signed into Awin on oldie (publisher 3113529) and read My Programs (Joined/Pending/Rejected/Suspended/Closed), EcoFlow profile, and Advertiser Performance reports. **No battery status flips.** **Joined (5 battery, unchanged): Vatrer, BLUETTI US, EcoFlow, Redodo Power, LiTime** — EcoFlow profile confirms "Link status: Online" (Impact fallback check not required). **Still pending (5 battery): Dakota Lithium, Jackery US, Eco-Worthy, Powerurus, BougeRV.** **Rejected: Sun Gold Power Co.,Ltd (66184) unchanged** (already reported 2026-12-07; reapply only from 2027-01-07 on Jay's word). Rejected tab now shows 2 entries total on the shared account — the second is OUPES, not a tracked battery program in this repo (no prior record here; origin unverified). **Duplicate litime 71451: now shows Joined** (was Applied 2026-12-14, verified 2026-12-15 as applied with 0 clicks) — 0 clicks still, no links routed through it per policy; keep-or-withdraw remains Jay's open decision. No config flips, no new battery declines. **Performance:** Lifetime 180 clicks, 0 sales, $0.00 commission (baseline 2026-12-15: 109 clicks, 0 sales, $0 — delta +71 clicks, 0 sales). Last 7 days (2026-12-14 to 2026-12-21): 79 clicks, 0 sales, $0.00. By program lifetime clicks: LiTime 82429 = 106 (+41 vs 65), Vatrer 119703 = 35 (+12 vs 23), Redodo 97969 = 20 (+11 vs 9), BLUETTI 59271 = 13 (+5 vs 8), EcoFlow 59181 = 6 (+2 vs 4), litime 71451 = 0. By program last 7 days: LiTime 44, Vatrer 14, Redodo 12, BLUETTI 5, EcoFlow 4.
- **2026-12-14 (weekly check):** Signed into Awin on oldie (publisher 3113529) and read My Programs directly. **No changes.** **Joined (5, unchanged): Vatrer, BLUETTI US, EcoFlow, Redodo Power, LiTime** — EcoFlow still in the Joined list and a test deep link still 302s to ecoflow.com with `awc` (links Online; Impact fallback check not required). **Still pending (5 battery): Dakota Lithium, Jackery US, Eco-Worthy, Powerurus, BougeRV** (+ ZenBusiness, non-battery; 6 pending total). **Rejected (1, unchanged): Sun Gold Power Co.,Ltd** — sole entry, already reported 2026-12-07. No config flips, no declines, nothing to flip live.
- **2026-12-07 (weekly check):** Signed into Awin on oldie (publisher 3113529) and read My Programs directly. **Joined (5, unchanged): Vatrer, BLUETTI US, EcoFlow, Redodo Power, LiTime** — EcoFlow still in the Joined list (links-online status carried from the 2026-12-05 verification; Impact fallback check not required). **Still pending (5 battery): Dakota Lithium, Jackery US, Eco-Worthy, Powerurus, BougeRV** (+ ZenBusiness, non-battery; 6 pending total). **DECLINED: Sun Gold Power Co.,Ltd (66184)** — Rejected tab (sole entry) + Activity Stream entry dated today (~13 hours ago): "Sun Gold Power Co.,Ltd has rejected your invitation", note "No URL given". No config flip (decline procedure); its catalog product stays on Amazon links. No other changes.
- **2026-12-05 (baseline run; last prior verified read 2026-11-30):** Signed into Awin on oldie (publisher 3113529) and read My Programs directly. **Joined (5): Vatrer, BLUETTI US, LiTime, Redodo Power (NEW — accepted 2026-12-02), EcoFlow.** EcoFlow's links, OFFLINE on 2026-11-30, are now Online (test deep link 302s to ecoflow.com with `awc`). Both flips applied to `config/affiliate_links.json` this run. **Still pending (6 battery): Dakota Lithium, Jackery US, Eco-Worthy, Powerurus, BougeRV, Sun Gold Power** (+ ZenBusiness, a non-battery program on the shared publisher account). No declines. Caution logged: Eco-Worthy, BougeRV and Sun Gold Power deep links ALSO redirect to the merchant with `awc` while their membership is still Pending in the dashboard — a live deep link alone is NOT proof of approval; the dashboard membership read governs flips. EcoFlow-on-Impact fallback check skipped (only required while EcoFlow-Awin is offline; it no longer is).

## Promotional method (paste-ready)
"Price-comparison / price-tracking websites. We collect prices directly from
manufacturers' own online stores several times a day and rank LiFePO4 batteries
by price per watt-hour ($/Wh) in sortable tables with buying guides. Traffic is
organic search (SEO) on exact-match domains. No paid search on brand terms, no
coupon/deal aggregation, no email marketing to purchased lists, no incentivized
clicks. Affiliate links are disclosed on every page."

## Applicant entity
Quiet Coyote LLC (per project plan). Note: domains are registered to
Jacob Giebel / SBFX LLC — if a network asks for site ownership proof, the
Vercel domain dashboard + this repo are the evidence. Jay confirms entity at signup.

## Order of applications
1. **Awin** (one account unlocks most of the catalog) — join at awin.com as a
   Publisher, type "Comparison / Price Comparison". $1 refundable verification
   deposit. Then apply inside Awin to: Dakota Lithium (7%/30d), BLUETTI (5–10%),
   EcoFlow (5–8%), Jackery (5%), Redodo (5–8%), Eco-Worthy.
   JAY-ONLY: W-9 (payment details) — payout floor $20, paid 1st & 15th.
2. **Impact** — BLUETTI, Jackery, Eco-Worthy backups + Walmart/Home Depot (low
   priority). JAY-ONLY: tax document. Payout floor $10.
3. **Amazon Associates** — links render as no-price "Check price on Amazon"
   buttons until Creators API unlocks (needs final Associates acceptance +
   10 qualifying sales in trailing 30 days). JAY-ONLY: tax interview + bank info.
   Mandatory disclosure line: "As an Amazon Associate I earn from qualifying purchases."

## After approval (agent does this)
- Map each brand's product URLs to network deep links in the fetcher config
  (single swap point — product `url` field), rebuild, redeploy.
- Direct-first routing: Awin/Impact links preferred over Amazon (blended
  ~$27.40 vs $17.97 per $599 sale).
