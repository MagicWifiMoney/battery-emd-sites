# Research — EMD strategy, keywords, programs landscape

## The play
Four exact-match domains, one per battery class (12V / 24V / 48V /
server rack), each a built-out $/Wh price-comparison site over
manufacturer-store prices. No redirects between them, ever (see
gotchas). The angle competitors missed: ranking by price per
watt-hour instead of sticker price.

## Keyword research
- Rule (Jay, 2026-11-22): a target keyword must have some search
  volume AND keyword difficulty / competition under 40. Mix service
  + industry keywords, or service alone.
- Headline finding (cluster map, Semrush measured 2026-11-19, live
  SERP checks 2026-11-20): no $/Wh comparison site ranks top-5 on
  any of 10 core phrases — the whitespace is real.
- Canonical research files (local, not in this repo):
  `~/workspace/battery-per-wh/research/` — `cluster-map-2026-11-20.md`
  (pillar/cluster architecture), `topical-maps-2026-11-21/`,
  `competitor-site-maps-2026-11-21.md`, `semrush-2026-11-21/`,
  `expansion-plan-2026-11-21.md`, `product-pages-spec-2026-11-21.md`,
  `price-data-stack-2026-11-19.md`, `self-sustaining-plan-2026-11-19.md`,
  `backlink-targets-2026-11-21.md`, `emd-sweep-2026-11-19.md`.
- GSC real-query content briefs were scheduled to start ~Dec 4,
  2026 (Gate 1, by design) once query data accumulated.

## Catalog research
- 469 products (2026-11-24) from maker Shopify feeds: EcoFlow,
  BLUETTI, Jackery, LiTime, Eco-Worthy, Renogy, SunGoldPower.
  Per-store endpoint test results (which stores expose
  `/products.json`, and the BLUETTI shop-domain workaround) are in
  `../README.md`.
- Anker SOLIX cannot be scraped (no public feed; prices are
  JS-loaded) — the fallback is a network catalog feed if one is
  ever joined.

## Affiliate program landscape
Status detail is canonical in `../PROGRAMS.md` +
`../AFFILIATE-APPLICATIONS.md`; this is the shape of the field:
- **Awin** is the main network for this catalog. Joined: Vatrer,
  BLUETTI, LiTime, EcoFlow, Redodo. Pending: Dakota Lithium,
  Jackery US, Eco-Worthy, Powerurus, BougeRV, SunGoldPower.
- **Impact**: all 4 sites are Connected media properties; the
  Marketplace application was declined, but direct brand sign-ups
  still work. It is also the fallback route for brands whose Awin
  links are offline.
- **No Awin program exists** for: Renogy, Anker SOLIX, Battle Born,
  Rich Solar, WindyNation, HQST, Goal Zero, Victron, Ruixu, EG4.
  Their programs, where they exist, live off-Awin.
- Routing economics (from the application log): direct network
  links (Awin/Impact) are preferred over Amazon — blended ~$27.40
  vs ~$17.97 per $599 sale.
- Amazon Associates: sites link to Amazon only as a no-price
  "Check price" button. See the open discrepancy note in gotchas.

## Parasite / indexing research (battery test, 2026-12-05)
- Jay authorized a BATTERY-ONLY Charles Floate parasite test on
  these four disposable EMDs (free platforms first, $0): cron
  `parasite-battery-charles-test` every 6h; review 2026-12-19 or
  at 20 new battery assets. The all-15-EMD parasite loop stays
  paused; data/brokerage assets are NOT in this test's scope.
- Indexing is run as a measured experiment, not a push: the old
  fleet's record was 81 P3-linked targets with ZERO indexed; only
  Dev.to winner articles have confirmed indexing. Each new asset
  gets ONE primary discovery route (A: battery social set /
  B: profile link-of-the-week rotation / C: Pinterest + X /
  D: owned hubs), measured at 48h and 7d; routes are promoted or
  demoted on evidence at the Dec 19 review. First cohort: assets
  281 (A), 282 (C), 283 (B); 284+ dealt in rotation.
- Full playbook: `~/workspace/parasite-loop/INDEXING-EXPERIMENT.md`.
