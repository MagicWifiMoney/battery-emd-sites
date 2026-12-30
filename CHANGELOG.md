2026-12-10 20:28 CST [Codex] rack guide — Explain module and bundle capacity in the winter guide using current catalog examples.
2026-12-11 02:48 CST [Codex] 24V buyer paths — Label manufacturer links and Amazon search separately on the 24V homepage.

2026-12-11 07:33 CST [Codex] 12V comparison — Corrected the nominal energy explanation for the 100Ah-class listings.

2026-12-11 11:02 CST [Codex] search — Added a source-checked guide index for Server Rack Batteries with nine existing destinations.

2026-12-11 12:16 CST [Codex] 48V offers — Separate the LiTime ComFlex inverter package from standalone rankings and route its former buy links to package details.

2026-12-11 17:40 CST [Codex] shopping links — Label 24V battery product, guide and comparison links by their real shopping destination.

2026-12-11 18:16 CST [Codex] shopping links — Named the Amazon search and maker destinations on the 12V buyer pages.

2026-12-11 18:47 CST [Codex] shopping links — Named actual Amazon search and maker destinations on 48V buyer pages.

2026-12-11 18:52 CST [Codex] shopping links — Named actual Amazon search and maker destinations on rack battery pages.

2026-12-11 19:29 CST [Codex] battery guide UX — Omit links to missing brand hubs in the LiTime, Redodo and BLUETTI alternatives guides.

2026-12-11 20:50 CST [Codex] citation — Add a 24V guide index with verified links to live prices and methodology.
2026-12-11 22:03 CST [Codex] content — Corrected the PowerMega 314 capacity display while preserving product URLs and affiliate destinations.

2026-12-12 06:55 CST [Claude Code] 12V guide — Added /add-different-capacity-lifepo4-battery/ (mixing capacities in a bank: maker guidance with sources, series vs parallel, four ways to expand) and linked it from the series/parallel FAQ; pages render on the next refresh build.

2026-12-12 10:23 CST [Codex] affiliate disclosure — Add a plain-language commission notice beside shopping links on two 24V pages.

2026-12-12 11:32 CST [Codex] affiliate disclosure — Show the commission notice beside shopping links on the 48V homepage.

2026-12-12 11:53 CST [Codex] affiliate disclosure — Add the commission notice on the 12V homepage and match the verified sitemap count.

2026-12-12 11:55 CST [Codex] affiliate disclosure — Show the commission notice beside the server rack battery homepage shopping links.
2026-12-12 14:40 CST [Claude Code] 12V tool — Added /battery-runtime-calculator/ (first interactive tool on the battery EMDs: runtime on 100/200/314Ah and Ah needed, same 85% usable method as the fridge and CPAP guides) and linked it from the fridge, CPAP, van-life and how-to-choose pages; renders on the next refresh build.

2026-12-12 23:46 CST [Codex] 12V calculator — Keep the runtime comparison and remove the shopping recommendation when energy demand is zero.

2026-12-13 01:20 CST [Claude Code] 12V runtime pages — Added /how-long-will-a-12v-lifepo4-battery-run/ hub plus 23 templated "how long will a 12V 100/200/314Ah battery run a <load>" pages (fridge, CPAP, Starlink Mini, laptop, diesel heater, LED lights, 30lb trolling motor, ham radio) in pipeline/content_runtime_matrix.py, same 85%-usable method as the calculator; matrix pages stay off the homepage list ("card": False); renders on the next refresh build.
2026-12-13 18:07 CST [Codex] comparison FAQ — separate brand and alternative counts and describe title mentions accurately.
2026-12-13 19:37 CST [codex] battery guide copy — label full bundle offers on three alternatives guides and preserve prices and destinations.

2026-12-13 23:25 CST [Codex] 48V price guide — Explained price per watt-hour in the introduction and preserved the ranking table.

2026-12-14 00:44 CST [Codex] 48V comparison — enabled keyboard sorting and announced direction on the price-per-watt-hour table.

2026-12-14 00:55 CST [Codex] 12V homepage — enabled desktop keyboard sorting and announced sort direction.

2026-12-14 00:59 CST [Codex] 24V and server-rack homepages — enabled desktop keyboard sorting with announced sort direction.

2026-12-14 01:51 CST [Codex] alternatives guides — clarified lowest cost per watt-hour in 20 guides and FAQ entries while preserving price data and ranking.

2026-12-14 02:39 CST [Codex] 48V homepage — enabled keyboard sorting and accessible sort announcements while preserving the complete table and other pages.

2026-12-14 14:45 CST [Codex] 12V comparison — disclose when the lowest-price offer was not listed as available in the last catalog snapshot.

2026-12-14 17:34 CST [Claude Code] 48V calculator: added /48v-battery-bank-calculator/ (how many 48V batteries, daily kWh x days / 0.8, live $/Wh cost) with links from the homepage, off-grid guide and solar storage page.

2026-12-14 [codex] Replace CPAP runtime and buying claims with model-specific power and verification guidance on both voltage guides.

2026-12-15 00:32 CST [Claude Code] server-rack guides — added /where-to-install-server-rack-battery/ (model-code placement rules: 40/80kWh area caps, 20kWh unit cap, 3 ft rules, garage barriers + heat alarm, inspector questions, dated sources), linked from the UL listing guide.

2026-12-15 12:10 CST [Claude] redesign: new shared look on all 4 sites (page headers, top picks first on homepages, product buy box, mobile card table, readable guide tables, AA-contrast buttons). Same URLs, titles, headings, schema and links.

2026-12-15 15:20 CST [Claude Code] 48V golf cart calculator: added /golf-cart-lithium-battery-calculator/ (lead-acid set to lithium Ah by the forum 1/3 rule and an energy match, range from your own Wh/mile or two cited forum reports, continuous discharge vs controller amps, cheapest in-stock matching packs read from the live table) with links from /golf-cart-batteries/ and the conversion-mistakes guide.
2026-12-15 15:40 CST [Claude Code] 48V guides: added /repairable-48v-lifepo4-battery/ (bolted vs welded cells, swappable BMS, Seplos Mason and NKON ESS Pro reference builds with dated sources, the 10kWh cell-size problem, modular bank route), linked from the parallel and off-grid guides; source only, the next refresh run builds it.
2026-12-15 20:15 CST [Claude Code] 12V guides: added /lifepo4-cold-weather-charging/ (charge vs discharge vs storage limits with Battle Born's published figures, per-maker low-temp cutoffs, why MPPT/converter seem to stop when the BMS blocks charge, three fixes, RV winter storage, live self-heating table via new 'heated' filter), linked from the charging guide and RV page; source only, the next refresh run builds it.
2026-12-15 22:45 CST [Claude Code] server-rack guides: /inverter-compatibility/ is now a full troubleshooting guide (6-step comms checklist: port, pinout, DIP before power-on, lithium + protocol settings, battery protocol, firmware; EG4 6000XP/3000EHV and Growatt SPF error codes from their manuals; per-brand named-inverter table from each maker's page, dated; open-loop fallback; 5 FAQs). The builder now skips a cluster page whose slug a guide owns; source only, the next refresh run builds it.

2026-12-15 23:55 CST [Claude Code] 24V tool — Added /24v-trolling-motor-battery-runtime-calculator/ (motor thrust or measured amps, pace, Ah -> hours and Ah needed; Minn Kota max-draw figures sourced and dated) with links from the trolling, how-to-choose and 200Ah pages; renders on the next refresh build.

2026-12-16 03:45 CST [Claude Code] server-rack tool — /how-many-server-rack-batteries/ is now a home backup calculator (loads x outage hours or daily kWh x days -> 48V 100Ah module count; 0.8 usable, optional 0.85 inverter, same rule as the 48V bank calculator; batteries-only cost at live floor/median $/Wh, hidden when data is over 72h old; 40/80kWh placement-cap notes; worked examples, 5 FAQs). Replaces the short cluster page; source only, the next refresh run builds it.

2026-12-16 11:45 CST [Claude Code] 12V guides: added /are-cheap-lifepo4-batteries-safe/ (two reported 2026 fires, four budget-100Ah teardowns in a sourced table, what UL 1973 and UN 38.3 do and do not prove, 7-point buyer check, 5 FAQs, live 100Ah-class $/Wh table); linked from the cheapest-12V and fusing guides. Source only, the next refresh run builds it.

2026-12-16 23:20 CST [Claude Code] 12V guide — Added /lifepo4-battery-wont-charge-bms/ (0V reading, why smart chargers ignore a pack in BMS protection, makers' wake-up steps with sources, when it is really dead) and linked it from the charger and cold-weather guides; renders on the next refresh build.

2026-12-17 05:30 CST [Claude Code] 12V guide: added /lifepo4-cell-imbalance/ (why one cell runs ahead and the BMS stops charging at 13.8-14.2V, each maker's published balancing threshold, a step-by-step balance procedure, imbalance vs defective-cell test, 5 FAQs, sourced owner quotes); linked from the wake-BMS, 12V charging and series/parallel guides. Source only, the next refresh run builds it.

2026-12-17 09:00 CST [Claude] accessibility + font loading: screen reader labels on homepage search and brand filter, size-matched fallback fonts and display font preload (from closed PR #7). No content or link changes.

2026-12-17 10:10 CST [Claude Code] 12V guide: added /starlink-mini-12v-battery/ (why the Mini drops out on 12V with the 15 m cable, three fixes: short heavy cable, 100W USB-C PD, 12-to-24V boost; 12V vs 20V draw; overnight Ah for 100/200/314Ah). Inbound links from /van-life-battery-sizing/ and the three Starlink Mini runtime pages.

2026-12-17 15:20 CST [Claude Code] 12V guide: added /lifepo4-state-of-charge-wrong/ (why LiFePO4 percentages drift, the four causes of a big app-vs-shunt gap, Victron SmartShunt/BMV sync settings with defaults, SOK/Renogy/LiTime app recalibration, which reading to trust, 5 FAQs, dated owner quotes); linked from the voltage chart, charging and series/parallel guides. Source only, the next refresh run builds it.

2026-12-17 16:20 CST [Claude Code] 12V guide: added /what-size-dc-dc-charger/ (input-current math: a 40A charger pulls ~46-50A; alternator spare-capacity rule with a sizing table for 90A-220A alternators; battery max charge and stacked sources; 7-pin trailer limit; Victron/Renogy fuse and cable tables; driving hours per 100/200/314Ah; 5 FAQs, dated owner quotes). Linked from /lifepo4-battery-charger/ and /van-life-battery-sizing/. Source only, the next refresh run builds it.

2026-12-18 05:10 CST [Claude] clean display names in tables/cards, share previews (OG + Twitter, /og.jpg) on all 4 sites, breadcrumbs + BreadcrumbList on inner pages. Titles, meta, canonicals, headings and existing schema unchanged.

2026-12-18 17:32 CST [Claude Code] 48V golf cart: rebuilt /golf-cart-batteries/ as a full guide (same slug and PR #50 title; per-pack $/kWh table with maker-stated continuous discharge, charger and warranty; price range by pack size; cart voltage and Ah-to-range tables from LiTime and Vatrer; range factors; 4 FAQs) and added /golf-cart-battery-cost/ (live lithium ranges by size, lithium vs lead-acid per usable kWh against two retailers' dated 6x8V set prices, costs the price leaves out). golf_ctx() in build_sites.py computes every price from the live golf rows.

2026-12-18 20:40 CST [Claude Code] Runtime calculator: rebuilt 12vlifepo4battery.com/battery-runtime-calculator/ in place (same URL) as the network's one LiFePO4 runtime and sizing calculator: 12V/24V/48V, a list of loads, solar refill check, shareable result links, a link/cite box, live $/Wh per voltage (hidden after 72h). Folds in PR #22's 72-hour price guard for the 48V bank calculator. Contextual links added from two 24V guides, two 48V guides and the server rack off-grid guide.

2026-12-18 21:30 CST [Claude] price alert sign-ups on 258 pages (was 33): homepages, cluster and hub pages (floor alert scoped to the page's rows) and one per product page (alert on a cut of $25 and 5%, same rule as /deals/); all post to the same FormSubmit inbox. Quick filter chips on each homepage table (capacity bands, on sale, Bluetooth, self-heating; only chips that match 2+ rows). 12V homepage shows 30 of 101 rows until "Show all" (all rows stay in the HTML; filters and search cover every row) and slimmer table rows (one buy link per row, stale text swapped by script). Sticky buy bar on product pages on phones once the main buy button scrolls away. Titles, meta, canonicals, headings and schema unchanged; no links removed.

2026-12-21 13:15 CST [claude-code] Claude Code guards: the Vercel MCP deploy shortcuts and held steps the guard hook already refuses are now also deny rules in .claude/settings.json, so Claude Code refuses them itself and auto mode sees them (2.1.352/2.1.353). The hook stays as the fail-closed backup and still handles Stripe/Autumn test-mode. Nothing newly blocked. .claude/settings.json, .claude/hooks/guard-mcp.mjs (comment).

2026-12-22 12:00 CST [Claude Code] redesign v2: flat spec-sheet look on all 4 sites. $/Wh dot plot, value bars in tables, one "which to buy" list, spec tables and price-history charts on product pages, "On this page" on guides, compact phone rows, voltage switcher in the header. Same URLs, titles, descriptions, canonicals; no new pages. Adds /prices.csv + Dataset markup, crawlable favicons, heading anchors.

2026-12-22 15:32 CST [Claude Code] guide titles: year fills itself — 9 guide titles with a typed "(2026)" now use ({year}), filled with the current Chicago year at build time, so they turn to 2027 on the first refresh of January. No title changes today. Check: python3 -m unittest discover -s pipeline -p "test_*.py". pipeline/content_guides.py, pipeline/test_title_year.py

2026-12-22 05:50 CST [Claude Code] charts and motion — Dark brand-colour homepage hero with a price chart that can rearrange by battery size; "What $100 buys" battery meters; price history charts with the recorded low marked; small charts of the biggest price moves; a state-of-charge slider on the voltage charts; icons and bars in runtime tables; rows glide on sort and filter. Fixed two history errors: a "held steady" sentence on prices that had moved, and 24V pages showing a 12V battery's price history where both share one store URL.
2026-12-22 15:10 CST [Claude Code] guides — Folded four sourced buyer answers into existing guides instead of new pages (indexing gate): cart fit on the 48V golf cart hub, Battle Born vs LiTime/SOK/Redodo on the 12V alternatives page, 80 lb motor amp limits on the 24V runtime calculator, EG4 vs SOK/RUiXU on the rack alternatives page. Source only; built by the next refresh.

2026-12-22 15:10 CST [Claude Code] 48V charging guide — Added the charge, float, cold-charging and cell-count figures five makers publish, and a 15-cell vs 16-cell check (Renogy's 48V 50Ah charges at 54V, not 58.4V). Existing page only; no new URL.

2026-12-22 15:45 CST [Claude Code] rack guides: /what-is-a-server-rack-battery/ now answers "can you split a 48V server rack battery into 12V or 24V?" (cell groups, bolted vs welded, BMS, warranty, no mid-pack taps, converter or 12V/24V pack instead) with 2 FAQs, linked from the used battery guide. Existing pages only (publishing gate). Source only, the next refresh run builds it.

2026-12-22 18:30 CST [Claude Code] 12V internal links — the ice fishing guide (one of four indexed 12V pages) now links in its copy to the cold-weather charging, heated, compact, 50Ah and storage voltage pages, none of which Google has indexed. Existing pages only; no new URLs, claims or prices.

2026-12-22 21:21 CST [Claude Code] 24V 230Ah page — Google shows the indexed solar page for "24v 230ah" searches while the 230Ah page itself is not indexed. The 230Ah page now says what differs between LiTime's five same-size listings (heater, stock, and our own recorded prices: the self-heating RV listing cost $209 more than the truck one Nov 28 to Dec 1), prices one 230Ah pack against two 100Ah packs, and has 2 computed FAQs. Everything recomputes on each refresh. Removed an unsupported "heated models sell out first" line and corrected the 48V rack comparison. The solar and RV pages link to it in their copy. Existing pages only. pipeline/build_sites.py, pipeline/test_same_size_listings.py

2026-12-27 [Cursor] tiered internal links: added 140 approved contextual links across the four battery sites (35 per site). Each link stays on its source page, points only sideways or upward in the tier map, and sits in editorial body copy. Alert boxes, navigation, disclosures and affiliate destinations are unchanged. Source only; the next refresh run builds the pages. pipeline/internal_link_batch.py, pipeline/build_sites.py, pipeline/test_internal_link_batch.py

2026-12-28 05:30 CST [Claude Code] comparison pages + sitemap cleanup - Added `pipeline/content_compare.py`: 11 comparison pages (LiTime vs Redodo, Battle Born, best 12V, kayak, 80 lb motor, 24V vs 36V motors, best 48V, 36V vs 48V carts, EG4 vs SOK vs Ruixu vs Eco-Worthy, Vatrer vs Eco-Worthy, rack vs wall mount), live comparison tables on 19 existing pages, and sitemap rules that take template and duplicate pages out of the four sitemaps (341 URLs to 230, new pages included). Nothing was deleted, redirected or noindexed. Re-read Vatrer and Redodo prices by hand (nine had moved since December 5); tables now print when they were last checked.

2026-12-28 05:55 CST [Claude Code] sitemap - The one product page listed per battery is now the listing that names the most features, so the pages our picks link to are the ones in the sitemap. Counts unchanged.

2026-12-27 23:58 CST [Claude] second read of the comparison pages. "Cheapest" in copy, stats and FAQs now means in stock on every page. Picks say when a cheaper battery is sold out, the 24V motor guides start at 60Ah, golf cart pages no longer warn about inverters, and pages with Amazon search links say the price can differ.
2026-12-28 15:55 CST [claude-code] agent rules: how much testing is enough for small edits (run what changed once, full suite once at the end; risky changes and required checks unchanged). .claude/rules/testing.md
2026-12-28 22:15 CST [Claude Code] Tier 1 tables, batch 1. 48V /golf-cart-lithium-battery-calculator/: new true-cost table, four 12V 100Ah in series vs native 48V packs. Batteries priced live from the catalog. Cables, balancer and 58.4V charger are LiTime store prices, read by hand Dec 28. Also covers the one-battery BMS limit, usable capacity after drift (an owner report) and the verdict (content_compare.py SERIES_*). 12V /add-different-capacity-lifepo4-battery/: eight-brand mixing policy matrix (LiTime, Redodo, Eco-Worthy, Power Queen, WattCycle, Renogy, Battle Born, Victron), each cell from the maker's own manual, FAQ or product page, checked Dec 28. The checklist now says 0.10V and adds the shunt reset. Source only; the next refresh run builds it.
2026-12-29 00:30 CST [Claude Code] Tier 1 tables, batch 2. 12V /12v-lifepo4-charging-guide/: device settings cards (Victron SmartSolar MPPT, Victron Blue Smart, Renogy Rover, Renogy Wanderer), WFCO and Progressive Dynamics converter cards, an RV converter symptom/test/fix table (WFCO Auto-Detect included) and a DC-DC sizing table from Renogy, Sterling and Victron (content_compare.py CHARGE_*). 48V /how-to-charge-48v-lifepo4-battery/: EG4 and Growatt inverter-charger cards and 48V controller values. 24V charging guide: pointer section to both. Rack /inverter-compatibility/: the one-sided brand table is replaced by a two-sided matrix (6 rack batteries x 8 inverter brands, each cell cited) and a protocol and cable notes table; error codes re-read in the current EG4 and Growatt manuals (content_guides.py MX_*). Every value from the maker's own document, read Dec 28; unknowns say so. Source only; the next refresh run builds it.
2026-12-29 01:30 CST [Claude Code] Tier 2 tables, batch 3, all on the 12V site (content_compare.py, Tier 2 block). /12v-battery-for-cpap/: AirSense 10 Wh per night by humidifier and heated-tube setting, derived from ResMed's battery-guide amps (A x 12V x 8h), and nights on 100/200/280/314Ah through the DC converter and through an inverter; AirSense 11, AirMini and Philips DreamStation listed as not stated; page stays editorial-only. /marine-trolling-motor-batteries/: runtime grid for 30 to 112 lb (Minn Kota max draw, MotorGuide Xi5 where listed, half speed as a labelled assumption) with a BMS check column. /battery-runtime-calculator/: runtime matrix, five loads x 100 to 400Ah, with the current each load pulls. /lifepo4-vs-lead-acid-cost/: lead-acid replacement table (Trojan 20-hour Ah, 50% DoD convention, one-third rule vs energy match vs buy). /12v-lifepo4-voltage-chart/: the Renogy-only chart is replaced in place by eight makers' resting-voltage charts side by side with the range per row, a shunt caveat banner and a charging/resting/under-load table. /lifepo4-battery-wont-charge-bms/: five-protection symptom, check, recovery and stop-line table; Battle Born wake-up window corrected to its current manual's 24 hours. Sources read Dec 29. Source only; the next refresh run builds it.

2026-12-29 00:56 CST [claude-code] comparison pages: re-read makers' pages. SOK SK48V100N has no UL 1973, Cubix100 $890, both EG4 racks UL 9540 with 18kPV, 24V 50Ah packs 60A for 30 min, SOK 100H ~30 lb, dead SOK link fixed. Source only; next refresh builds. Closes out #49.
2026-12-29 01:30 CST [Claude Code] Tier 3 data products, batch 4. Product pages: a dated price-history table under the chart (earliest on record, lowest and highest with the date first seen, latest, number of changes; the 35-day record limit is stated). Every homepage: prices.csv gains nominal_volts, compare_at_usd, price_source, last_updated and six cold/BMS columns (the first ten columns are unchanged), the download link states the licence (free to use with attribution), and links the two new data pages. 12V /lifepo4-price-index/: weekly median and floor $/Wh for 12V 100Ah, 12V 280-314Ah, 24V, 48V 100Ah and rack 100Ah, by brand where a class has 3+ models, from data/price_history.json, only weeks the snapshots cover; plus a market behaviour section (days open for orders, price changes, whole-window "was" price flag) from data/market_behaviour.json, which pipeline/market_history.py derives from the committed refresh snapshots in git (Nov 20 to Dec 29, 261 snapshots). 12V /cheapest-way-to-buy-kwh/: cheapest route to 2.5, 5 and 10 kWh at 12V, 24V, 48V and rack, priced live with parallel cables, maker parallel limits and BMS rating against a 3,000W load. Main price tables: a cold and BMS column (charge cutoff, resume, heater, continuous and peak discharge with window) and a BMS 200A+ filter, from COLD_SPECS (content_data.py), read on the makers' own pages and manuals Dec 29; unpublished values print a dash. Source only; the next refresh run builds it.
2026-12-29 02:30 CST [Claude Code] Tier 3 data products, batch 5, all on the 12V site (content_compare.py, Tier 3 block). New page /lifepo4-tested-vs-rated-capacity/: four published capacity results by named testers (Cleversolarpower, Charged Reviews, Will Prowse) for batteries we track, with rated and measured Ah, tester, date, method and link next to today's price, rated $/Wh and $/Wh on measured capacity; one-sample caveat at the top and on every row; every tester source checked and not used is listed with the reason. /lifepo4-battery-warranty/: warranty-adjusted value tables for the 12V, 24V, 48V and rack pools ($/Wh per warranty year; price per rated lifetime kWh with the DoD basis), formulas printed, unread or unpublished figures excluded, never estimated. /lifepo4-cell-imbalance/: balance current by brand from 19 makers' manuals (4 publish a current; none of the brands we price does for a 12V battery). Homepages on all four sites link both views under the main table. Sources read Dec 29. Source only; the next refresh run builds it.
2026-12-29 03:10 CST [Claude Code] 12V /lifepo4-price-index/ Method section links to the warranty-adjusted value section on /lifepo4-battery-warranty/ (new stable anchor #warranty-adjusted on that section). Source only; the next refresh run builds it.
2026-12-29 23:56 CST [claude-code] 24V, 48V and rack: drafts #86 to #90 combined. Look-alike 24V listings explain how they differ, 5 24V guides and 10 48V guides get their own priced tables, rack guides rewritten. #86's block is now called by the build. No pages added. Source only.
2026-12-30 00:17 CST [claude-code] 48V, 24V and rack tables: banks hold the full size and stay within each maker's parallel limit, Powerwall shown with two sourced prices, look-alike prices compared exactly, sold-out blocks say so and are named in the build log.
2026-12-30 00:42 CST [claude-code] 24V, 48V and rack: tables cut back after review. 24V inverter sizing uses a nearly empty battery (22V), banks use only models with their own published parallel limit, the Powerwall page no longer states a saving, maker specs re-read, five older errors fixed.
2026-12-30 01:24 CST [claude-code] 24V, 48V and rack: preorders and backorders are marked with what the maker's page says, pack claims cover only listings we track, Vatrer's four rack models get their 10-battery limit, 24V loads round up, Tesla's warranty terms linked. Tests added.
2026-12-30 02:14 CST [claude-code] 24V, 48V and rack: SunGoldPower's SG48100M wall battery is compared, pages say "you can order" where a maker ships later, a preorder note becomes "ask the maker" after its date, empty tables say prices are unavailable. 12V unchanged.
2026-12-30 02:40 CST [claude-code] 24V, 48V and rack: quoted prices link to the maker's own listing, golf calculator reads the live table again, golf pages price only packs you can order, floor prices no longer read as a module price, no "best" badge when all are sold out. 12V unchanged.
2026-12-30 02:50 CST [claude-code] 24V, 48V and rack: prices in the text hide with the tables after 72 hours, pages with nothing to order say so first, golf pages price only full packs you can order, the golf calculator suggests nothing for other voltages or old prices. 12V unchanged.
2026-12-30 03:14 CST [claude-code] 24V, 48V and rack: the golf calculator sizes the pack and names none, every sentence with a dollar figure hides after 72 hours, the lead-acid comparison uses one Trojan set read again at two shops, a pair of modules is called an estimate. 12V unchanged.
2026-12-30 03:40 CST [claude-code] 24V, 48V and rack: old data now hides only the dollar figures, so links and advice stay; the golf calculator page recommends no pack and rounds amps up; 30Ah GC2 packs are described by LiTime's own ratings; about pages date their example. 12V unchanged.
2026-12-30 03:49 CST [claude-code] 48V golf pages: the calculator asks for the controller's battery current limit, not the amps printed on it; GC2 packs or one higher-rated pack for a higher sustained draw; about pages say which prices and when they were read. 12V unchanged.
