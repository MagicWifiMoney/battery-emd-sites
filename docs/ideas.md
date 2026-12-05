# Ideas & open items — battery EMD sites

Status as of 2026-12-05. Each item names its trigger so a future
session can pick it up cold. Program status detail: `../PROGRAMS.md`.

## Pending affiliate approvals (flip on landing)
Six battery Awin programs are still pending advertiser approval:
Dakota Lithium (7%), Jackery US, Eco-Worthy, Powerurus, BougeRV,
SunGoldPower. A weekly check (`battery-awin-status-check`, Mondays)
reads the Awin dashboard and flips approvals live as they land.
- On ANY approval: flip the entry to `joined` in
  `config/affiliate_links.json` (dashboard membership read + the
  deep-link test in gotchas — both, not either).
- **Dakota Lithium approval also ungates** the comparison pages
  that were gated on missing Dakota brand data.
- Awin domain verification for the 4 promotional spaces is still
  open (per PROGRAMS.md).

## Catalog / content
- **Redodo onboarding:** joined Awin 2026-12-02, but it has no
  products in the catalog yet, so no live page serves its links.
  Add its 12V/24V lineup to the fetcher.
- **Vatrer feed automation: turn on its Awin product feed
  (the workflow already has the step; it activates when the feed
  URL is provided to the workflow) to retire the manual browser
  pulls in `config/manual_products.json`.
- **Gated comparison pages:** 3 comparison pages were gated on
  missing brand data (Dakota / EG4 / Ruixu) as of 2026-11-22.
  Dakota ungates on its Awin approval; EG4 has no scrapeable price
  and Ruixu has no Awin program — those two need another data
  route or stay gated.
- **Deals pages:** they launched in an honest "tracking started"
  state; the first real edition was gated on ≥7 days / ≥24 price
  snapshots (expected ~Nov 28–29, 2026). Whether the first edition
  has published is not recorded in the sources behind these docs.

## Indexing experiment — Dec 19 review
- The battery Charles Floate parasite test (see research.md) is
  running on a 6h cron; its assets are dealt indexing routes
  A/B/C/D at publish. The review lands **2026-12-19** (or at 20
  new battery assets): rank routes by % indexed at 7d and fastest
  first-index; the best route becomes the default first move for
  every new asset; routes at 0% across ≥4 assets are demoted.
- A first-ever social-linked target indexing is a milestone —
  report it in the owning loop's chat when it happens.

## Jay-only blockers (payouts, not operations)
- Awin: W-9 / tax + bank details (floor $20, paid 1st & 15th).
- Impact: Finance/tax steps + the Verify Email click.
- Amazon Associates: account creation for the portfolio login on
  Jay's machine — and first reconcile the record conflict in
  gotchas (a personal-account tag is already in the config).

## Waiting on third parties
- Directory.stack: all 4 sites submitted 2026-11-21, pending
  human review.
