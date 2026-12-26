# battery-emd-sites

Four exact-match LiFePO4 price comparison sites built from `data/products.json` by `pipeline/`. Pushing to main deploys all four. Repo facts: `README.md` and `docs/` (start with `docs/gotchas.md`).

## Merge tiers (draft for Jake's yes, 2026-12-23)
Jake does not review routine PRs. Put every PR in a tier, and never split or relabel work to move it down a tier. A stricter rule elsewhere in this file wins over this section.
- **Tier 1, merge it yourself once every required check is green, then verify live:** content and copy (`pipeline/build_sites.py` copy and templates), page text and meta, new pages, internal links, redirects inside the site, sitemap entries, styling that touches no checkout, sign-in or pricing screen, docs, and tests you add or fix (never weaken, skip or loosen one).
- **Tier 2, open the PR, label it `needs-jake` and put it on his daily ask list with your recommendation:** money (prices, checkout, billing, coupons, ad spend), sending (email, SMS or social code, lists, sequences), sign-ins and accounts (auth, roles, API keys, env vars, secrets), deletes (pages that get Search Console clicks, data, migrations), deploy settings (`sites/*/vercel.json`, `.github/workflows/**`), and the guardrails (`.claude/**`, hooks, CI, test thresholds, this section). Split a PR that mixes tiers and merge the Tier 1 part.
- **Done means live:** the deployed commit is the merge commit, and each changed URL returns 200 logged out and shows the change. Report the live link. A broken live page gets a `git revert` through the normal path (never a CLI deploy or a Vercel rollback), then a fix.
- **Stricter here:** no redirects on these sites except www to apex (`docs/gotchas.md`), so a redirect is never Tier 1. Prices come only from the pipeline, never typed. The scheduled price refresh commits straight to main; leave it alone.
