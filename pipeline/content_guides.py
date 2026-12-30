# content_guides.py - guide / comparison / blog pages for the battery EMD sites.
#
# Consumed by build_sites.py: every entry is rendered by the build (never
# hand-edit sites/ HTML), registered in the sitemap, and linked from the
# homepage "Guides & explainers" section. Queue + topical maps:
# ~/workspace/battery-per-wh/research/topical-maps-2026-11-21/
#
# Entry fields:
#   slug, title, desc, h1, blurb - page identity (title/desc may use {placeholders};
#     write ({year}) in an evergreen title, never a literal year - filled below at import)
#   lede    - answer-first intro, raw HTML, placeholders allowed
#   filter  - None (no table) | a FILTERS key | "brand:A+B" | "brand:A+B@filterkey"
#   table_heading - heading above the live product table
#   sections - [(h2, [raw-HTML blocks])] - placeholders allowed in blocks
#   faqs    - [(q, a)] page-specific; falls back to the site's FAQs
#   related - slugs (clusters or guides on the same site) for cross-links
#
# Placeholders (computed live from the page's own table rows at build time):
#   {n} {minppw} {medppw} {maxppw} {minprice} {maxprice} {date}
#   {cheap_title} {cheap_brand} {cheap_price} {cheap_ppw} {cheap_cap}
#   {low5k} {med5k} {low10k} {med10k}  - cost of 5.12/10.24kWh at the low/median $/Wh
#   per brand present in the rows: {brand_n} {brand_min_price} {brand_min_ppw}
#   {brand_cheap_title}  (brand key = lowercase, non-alphanumerics -> _)
#
# House rules: no invented ratings or prices (numbers come from the catalog via
# placeholders, or are dated external context labeled as such); no "best/#1"
# editorial crowning - verdicts are the $/Wh sort, a stated method.

from datetime import datetime
from zoneinfo import ZoneInfo


def title_year(now=None):
    """Year shown in evergreen titles: the current year in Chicago at build time."""
    return str((now or datetime.now(ZoneInfo("America/Chicago")))
               .astimezone(ZoneInfo("America/Chicago")).year)


GUIDES = {
"48vlifepo4battery.com": [
    {
        "slug": "home-battery-system",
        "updated": "2026-12-29",
        "title": "Home Battery System Cost: DIY 48V vs Installed, Priced per kWh",
        "desc": "What a home battery system actually costs in {date}: a DIY 48V LiFePO4 build priced live per kWh from makers' stores, vs installed-system quotes of $10,000–$25,000.",
        "h1": "Home Battery System Costs: The DIY 48V Build vs the Installed Quote",
        "blurb": "The sleeper comparison: what 10–20kWh of home storage costs built from 48V batteries at live $/kWh, vs a $10K–$25K installed system.",
        "lede": "A home battery system has two price tags depending on how you buy it. Installed brands (a wall battery fitted by a solar company) are quoted at <b>$10,000–$25,000 installed</b> in current buying guides. Buy the batteries yourself and the median 48V price is <b>${medppw}/Wh, or about {med10k} for 10.24kWh</b>, before the inverter and fitting. This page prices both paths: what a 5, 10 and 20kWh set of batteries costs today, what the inverter adds, and what an installer's quote covers that a DIY build doesn't.",
        "filter": "picks:home-battery-system",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "Each maker's cheapest home battery",
        "sections": [
            ("The two ways to buy the same kWh", [
                "<p>Every home battery system is three things: battery cells in a box, an inverter that speaks to the grid and your panels, and the labor/permits to connect them. Installed brands bundle all three into one quote, which is why their per-kWh price is high: roundups of installed systems in 2026 cite <b>$10,000–$25,000 all-in</b> for roughly 10–13.5kWh of storage - about $750–$1,900 per kWh installed.</p>",
                "<p>The DIY path unbundles it. You buy the batteries, add a hybrid inverter (a planning estimate of $900–$2,500 for a 5–8kW unit, not a price we track), plus rack, cable and an electrician's day if you don't self-install. At today's median of ${medppw}/Wh, the battery portion of a 10.24kWh system is {med10k} - the single biggest line item is also the one with the live price on it. The unit behind every figure here is broken down on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page.</p>",
            ]),
            ("Hardware cost vs installed cost: the two layers, separated", [
                "<p>Most arguments about home battery pricing are really arguments about which layer a number belongs to, so here are the two layers stated separately. <b>The hardware layer</b> is batteries and nothing else. At the median price of ${medppw}/Wh across the {n} 48V models we track ({date}), 10.24kWh costs <b>{med10k}</b>. The table above shows the cheapest set you can order today, which is lower. Either way, the hardware figure buys stored energy only.</p>",
                "<table><thead><tr><th>Layer</th><th>What it covers</th><th>In the hardware figure?</th></tr></thead><tbody>"
                "<tr><td>Hardware</td><td>10.24kWh of batteries at today's median price</td><td class='num'>{med10k}</td></tr>"
                "<tr><td>Installed layer</td><td>Hybrid inverter, transfer switch or critical-loads panel, labour, permits and inspection</td><td>Excluded - none of it</td></tr>"
                "</tbody></table>",
                "<p><b>The installed layer</b> is everything the hardware figure deliberately excludes: a hybrid inverter (a planning estimate of $900–$2,500 for a 5–8kW unit, not a price we track), the transfer equipment that connects the bank to the house, the labour to fit it, and the permits and inspection a grid-tied system needs. An installed quote bundles both layers into one number - current buying guides cite $10,000–$25,000 all-in for roughly 10–13.5kWh - which is why it cannot be compared against a battery-only price directly. Compare like with like: either strip an installed quote down to its battery line, or add the four installed-layer items to the hardware figure above before judging the gap.</p>",
            ]),
            ("What the extra money buys in an installed system", [
                "<ul><li><b>Permits and inspection</b> handled by the installer - required for grid-tied systems in most US jurisdictions either way.</li><li><b>One warranty throat to choke</b>: a single 10-year warranty vs separate battery/inverter warranties.</li><li><b>Whole-home automatic transfer</b> with a fitted panel, vs the critical-loads sub-panel most DIY builds use.</li><li><b>No homework</b>: no inverter-compatibility lists, no cable sizing, no settings.</li></ul>",
                "<p>None of that changes the storage math. A kWh from a rack module stores the same energy as a kWh in a $1,000/kWh installed box; the difference is labor, integration and warranty structure.</p>",
            ]),
            ("How much system does a house actually need?", [
                "<table><thead><tr><th>Goal</th><th>Storage</th><th>Battery cost at today's prices</th></tr></thead><tbody>"
                "<tr><td>Essentials through the night (fridge, lights, internet, phones)</td><td>5.12kWh (1 module)</td><td class='num'>about {med5k} at the median</td></tr>"
                "<tr><td>Essentials + furnace blower + a few outlets, ~15h</td><td>10.24kWh (2 modules)</td><td class='num'>about {med10k} at the median</td></tr>"
                "<tr><td>Whole-home posture: well pump, mini-split, most circuits</td><td>20.48kWh (4 modules)</td><td class='num'>2× the 10kWh row</td></tr>"
                "</tbody></table>",
                "<p>Battery cost is only the storage line - add the inverter estimate above and, for grid-tied work, an electrician. Our <a href=\"/10kwh-battery/\">10kWh battery page</a> breaks the most common target down by build path, and the <a href=\"/home-battery-backup/\">home battery backup page</a> shows how many hours each bank size runs. The first row of that sizing table - a single 5.12kWh module - is priced on its own on the <a href=\"/5kwh-battery/\">5kWh battery page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("How much does a home battery system cost in 2026?",
             "Installed systems are quoted at $10,000–$25,000 in current buying guides for about 10–13.5kWh. A DIY system built from 48V LiFePO4 batteries prices its storage live on this page - recently a median of ${medppw}/Wh, so {med10k} for 10.24kWh of batteries - plus a hybrid inverter (roughly $900–$2,500) and any electrical labor."),
            ("Is a DIY home battery system legal to grid-tie?",
             "Grid-tied systems generally need permits, listed equipment and inspection wherever you live - the DIY/installed distinction is about who does the paperwork, not whether it exists. Off-grid and backup-only systems behind a transfer switch face fewer requirements in many areas, but local code always wins; check before you build."),
            ("How long will a 10kWh home battery system run a house?",
             "It depends entirely on what stays on. Essentials (fridge, lights, internet, ~300W average) run roughly 30 hours on 10.24kWh. Add a furnace blower and usage climbs; run an electric range or AC and the same bank lasts a few hours. Size from loads, not from the house's square footage."),
        ],
        "related": ["10kwh-battery", "home-battery-backup", "solar-storage-batteries"],
    },
    {
        "slug": "10kwh-battery",
        "updated": "2026-12-29",
        "title": "10kWh Battery: Four Ways to Build It, Priced Live by $/Wh",
        "desc": "Four ways to get a 10kWh battery: one 48V 200Ah unit, or two 100Ah batteries in a rack, on a wall or in plain sealed cases. Priced from the makers' own stores, refreshed {date}.",
        "h1": "A 10kWh Battery, Four Ways, Priced from Live Listings",
        "blurb": "One big unit, or two smaller ones in a rack, on a wall or in plain cases: what 10kWh costs today.",
        "lede": "There is no single product called a '10kWh battery'. You can buy one 200Ah battery, some of which hang on the wall, or wire two 100Ah batteries together: in a rack, on the wall or in plain sealed cases. The first table prices the ones you can order today. For scale, 10.24kWh at the median 48V price (${medppw}/Wh) would be <b>{med10k}</b>.",
        "filter": "picks:10kwh-battery",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "The batteries to choose from, path by path",
        "sections": [
            ("Path 1 - one 48V 200Ah battery (10.24kWh in a single case)", [
                "<p>A 48V 200Ah battery stores 51.2V × 200Ah = 10,240Wh by itself. It is the simplest install: one box, one set of cables, one BMS. The trade-offs are weight, a single point of failure, and very little choice: few makers sell a 200Ah battery on its own, as the <a href=\"/48v-200ah-lifepo4-battery/\">48V 200Ah page</a> explains.</p>",
            ]),
            ("Path 2 - two server rack modules (2 × 5.12kWh)", [
                "<p>The path built to grow: two standard 48V 100Ah rack modules in parallel. Several makers sell nearly the same module, and most carry a CAN or RS485 link that lets the inverter read the battery. The bank grows one module at a time: start at 10.24kWh, add a third module for 15.36kWh, up to the number the maker allows. Our sister tracker <a href=\"https://serverrackbatteries.com/10kwh-battery-bank/\">prices this exact build</a> on rack modules only.</p>",
            ]),
            ("Path 3 - a wall-mounted 10kWh unit", [
                "<p>Wall-mount 48V batteries come as one 200Ah case or as a pair of 100Ah ones. They need no rack cabinet and take no floor space. This path suits garages and utility rooms where the install has to look finished.</p>",
            ]),
            ("Which path should you take?", [
                "<ul><li><b>You plan to expand:</b> Path 2, rack modules.</li><li><b>You want the simplest wiring:</b> Path 1, a single 200Ah unit.</li><li><b>You are short on floor space:</b> Path 3, a wall-mount.</li><li><b>You are buying on price:</b> the first table shows what each one costs today, with two plain sealed cases in the running too. Those often have no data link to the inverter.</li></ul>",
                "<p>Whichever path: the inverter must be a 48V model whose battery list (or voltage-based settings) covers your pick, and 10kWh of backup is a loads question before it is a shopping question - see the runtime framing on our <a href=\"/home-battery-system/\">home battery system page</a>. Every figure on this page is ranked in the unit explained on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page, and the rung below this one - a single module - is priced on the <a href=\"/5kwh-battery/\">5kWh battery page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("How much does a 10kWh battery cost?",
             "About {med10k} at today's median 48V price of ${medppw}/Wh, for the batteries only. The first table on this page shows cheaper sets you can order now. The inverter, wiring and any installer are extra."),
            ("How many 48V 100Ah batteries make 10kWh?",
             "Two. Each 48V 100Ah module stores 5.12kWh (51.2V × 100Ah), so two in parallel give 10.24kWh. Four give 20.48kWh. Modules must be the same brand and model, and the bank must stay within the model's parallel limit."),
            ("What will a 10kWh battery run?",
             "Roughly: a fridge, lights, internet and phones for about a day and a half; a typical critical-loads panel (adding a furnace blower) for about a day; or heavy loads like electric cooking and AC for a few hours. Runtime = 10,240Wh ÷ your average load in watts, minus ~10–15% inverter losses."),
        ],
        "related": ["home-battery-system", "server-rack-batteries", "home-battery-backup"],
    },
    {
        "slug": "48v-200ah-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "48V 200Ah LiFePO4 Battery Prices: The Single-Case ~10kWh Class by $/Wh",
        "desc": "The 48V 200Ah LiFePO4 class priced live by $/Wh: exactly one direct maker listing today, the variant-selector reality behind the label, and the 9.6 vs 10.24kWh trap. Refreshed {date}.",
        "h1": "48V 200Ah LiFePO4 Batteries: ~10kWh in One Case, Priced per Watt-Hour",
        "blurb": "The single-case way to buy 10kWh - and the surprise: only one maker sells it as a standalone product. Priced live.",
        "lede": "A 48V 200Ah LiFePO4 battery should be the single-case way to buy roughly 10kWh - no rack, no paralleled modules, one BMS. Here is what the maker stores actually hold today: <b>exactly {n} standalone 200Ah listing - {cheap_title} at {cheap_price} (${cheap_ppw}/Wh)</b>. Everything else wearing the 200Ah label is a variant on a shared product page or a multi-unit kit. This page shows the one real listing, explains the label, and prices the two-module alternative everyone actually buys.",
        "filter": "ah180_230",
        "stats": False,
        "table_heading": "48V 200Ah batteries sold as single units, ranked by $/Wh",
        "sections": [
            ("Why this table has one row", [
                "<p>It is not a tracking gap - it is the market. Makers sell '48V 200Ah' three ways, and only one of them is a standalone product:</p>",
                "<ul><li><b>A true single-case unit</b> - the wall-mounted listing in the table below is the only one in the maker stores we track today.</li><li><b>A variant selector:</b> Renogy's 51.2V battery is one product page covering both 100Ah and 200Ah configurations (a single URL, four feed variants). This tracker lists each maker URL once, in its 100Ah configuration - so that 200Ah option lives on our <a href=\"/48v-100ah-lifepo4-battery/\">100Ah table</a>, not here.</li><li><b>A multi-unit kit:</b> at least one '200Ah-class' offer is four 50Ah units bundled as a 9.6kWh bank - a bank wearing a single battery's label.</li></ul>",
                "<p>The demand the phrase represents is real (it is searched every month); the standalone product mostly is not. Buyers who go looking for one case almost always end up with two 100Ah modules instead - the rest of this page is about making that call with live numbers.</p>",
            ]),
            ("The 9.6kWh vs 10.24kWh trap", [
                "<p>Both numbers come from the same multiplication with different voltages. Lead-acid-era math uses the nominal system voltage: 48V × 200Ah = <b>9,600Wh</b>. LiFePO4 math uses the pack's real nominal voltage: 51.2V × 200Ah = <b>10,240Wh</b>. Makers use both - the one direct listing below is a true 10,240Wh unit, while the kit configuration mentioned above is rated 9,600Wh for the same '200Ah' label.</p>",
                "<p>The trap costs real money: a 9,600Wh unit has to be about 6% cheaper than a 10,240Wh unit just to tie on value. Sticker prices hide that; $/Wh cannot. Sort the table by $/Wh (it already is) and the honest ranking falls out - this is the entire reason this site ranks by watt-hours instead of amp-hours. The <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page works the method end to end on live listings.</p>",
            ]),
            ("What the class looks like today", [
                "<p>The one direct listing is the <b>{cheap_title}</b> at {cheap_price} (${cheap_ppw}/Wh) - a wall-mounted unit, which suits the format: a single-case 200Ah battery fits a slim wall box in a garage or utility room better than a floor footprint. What the class lacks is choice. The big value brands pour their volume into 100Ah modules instead, so a shopper cross-shopping '200Ah in one case' against '200Ah as two modules' will find a one-row table here and a long one on the <a href=\"/48v-100ah-lifepo4-battery/\">100Ah page</a>.</p>",
                "<p>That thinness is itself the buying signal: if the exact 200Ah unit you want is out of stock or priced at a premium, the two-module build is not a compromise - it is the mainstream product, with the deeper discounting. Our <a href=\"/10kwh-battery/\">10kWh page</a> prices both paths side by side from the full catalog.</p>",
            ]),
            ("One 200Ah unit vs two 100Ah modules", [
                "<table><thead><tr><th></th><th>1 × 200Ah</th><th>2 × 100Ah modules</th></tr></thead><tbody>"
                "<tr><td>Energy</td><td>9.6–10.24kWh (check the Wh)</td><td>10.24kWh</td></tr>"
                "<tr><td>Install</td><td>One wall/floor unit, one cable pair</td><td>Rack or shelf, busbar + two cable pairs</td></tr>"
                "<tr><td>Inverter comms</td><td>Varies - check the model</td><td>CAN/RS485 is standard on rack modules</td></tr>"
                "<tr><td>Expansion step</td><td>Another ~10kWh unit</td><td>One 5.12kWh module at a time</td></tr>"
                "<tr><td>If one unit fails</td><td>Bank is down</td><td>Half capacity remains</td></tr>"
                "</tbody></table>",
                "<p>Neither column wins outright. The single unit wins on install simplicity and footprint; the modules win on price depth, communications and graceful failure. The $/Wh columns on this page and the 100Ah page are the tiebreaker - compare them on the same day, because both refresh several times a day.</p>",
            ]),
            ("Who should skip the 200Ah class", [
                "<ul><li><b>Incremental builders:</b> the first step is the whole ~10kWh. Modules let you start at 5.12kWh and grow.</li><li><b>$/Wh-first buyers:</b> the module market is deeper and usually keener - verify on the linked tables before paying a single-case premium.</li><li><b>Anyone who needs closed-loop inverter comms:</b> confirm the specific 200Ah model speaks your inverter's protocol; rack modules publish compatibility lists more consistently.</li></ul>",
            ]),
        ],
        "faqs": [
            ("How much does a 48V 200Ah LiFePO4 battery cost?",
             "There is exactly {n} standalone listing in the maker stores we track today: {cheap_price} (${cheap_ppw}/Wh) for the wall-mounted unit in the table. The other route to the label - the 200Ah configuration of a shared 100/200Ah product page - was feed-priced at $2,599.99 for its 10kWh configuration in the {date} catalog pull. Two 100Ah modules usually undercut both; that table is live on the 100Ah page."),
            ("How many kWh is a 48V 200Ah battery?",
             "It depends on the maker's math: 48V × 200Ah = 9.6kWh, while a true 51.2V LiFePO4 pack × 200Ah = 10.24kWh. Both are sold as '48V 200Ah'. Check the watt-hour figure - the table on this page shows it for every listing."),
            ("Is one 48V 200Ah battery cheaper than two 100Ah modules?",
             "Usually not on $/Wh - the 100Ah module market is larger and more competitive, and rack modules are routinely the cheapest stored energy in the 48V catalog. The 200Ah unit buys install simplicity instead. Both tables are live; compare them the same day."),
            ("Can I connect 48V 200Ah batteries in parallel?",
             "Most models in this class support parallel connection to grow the bank (limits vary, commonly 4–16 units). Match brand and model, and confirm the limit and communications wiring on the product page before ordering."),
        ],
        "related": ["48v-100ah-lifepo4-battery", "10kwh-battery", "48v-314ah-lifepo4-battery"],
    },
    {
        "slug": "5kwh-battery",
        "updated": "2026-12-29",
        "title": "5kWh Battery Cost: The First Step of the Ladder, Priced Live by $/Wh",
        "desc": "A 5kWh battery in 48V LiFePO4 terms is one 100Ah module (5.12kWh). What it costs by type of case, what it runs, and what the next steps up cost. Prices refreshed {date}.",
        "h1": "The 5kWh Battery: One Module, Priced Live - and the Ladder Above It",
        "blurb": "In 48V terms, 5kWh is a single 100Ah module. What it costs, what it runs, and what 10–20kWh steps cost from the same shelf.",
        "lede": "Search for a '5kWh battery' and the 48V world answers with a single object: <b>one 48V 100Ah module, storing 5.12kWh</b>. We track <b>{n} of them today, from ${minppw}/Wh</b>. This page compares the types of case they come in and prices the ladder above them, because 5kWh is rarely the final size: it is the first module of a bank that grows in identical 5.12kWh steps. Start here, and the expansion math is already done.",
        "filter": "picks:5kwh-battery",
        "ctx_filter": "wh4800_5600",
        "stats": False,
        "table_heading": "The two cheapest 5kWh batteries of each type",
        "sections": [
            ("The ladder: what each step costs", [
                "<table><thead><tr><th>Bank size</th><th>Build</th><th>Battery cost at today's $/Wh</th></tr></thead><tbody>"
                "<tr><td>5.12kWh</td><td>1 module</td><td class='num'>{low5k}–{med5k}</td></tr>"
                "<tr><td>10.24kWh</td><td>2 modules</td><td class='num'>{low10k}–{med10k}</td></tr>"
                "<tr><td>15.36kWh</td><td>3 modules</td><td class='num'>1.5× the 10kWh row</td></tr>"
                "<tr><td>20.48kWh</td><td>4 modules</td><td class='num'>2× the 10kWh row</td></tr>"
                "</tbody></table>",
                "<p>The low end of each range is today's cheapest tracked $/Wh (${minppw}); the high end is the median (${medppw}). Because the steps are the same module in parallel, climbing the ladder later costs the same per kWh as climbing it today - there is no starter-size penalty and nothing to replace. The <a href=\"/10kwh-battery/\">10kWh page</a> breaks the most common target down by build path. The unit those ranges are built from - and why it beats sticker price - is explained on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page.</p>",
            ]),
            ("What 5.12kWh actually runs", [
                "<table><thead><tr><th>Load set</th><th>Average draw</th><th>Runtime on 5.12kWh</th></tr></thead><tbody>"
                "<tr><td>Fridge, lights, internet, phones</td><td>~300W</td><td>~15 hours</td></tr>"
                "<tr><td>Above + furnace blower (gas heat)</td><td>~600W</td><td>~7–8 hours</td></tr>"
                "<tr><td>Above + home office (PC, monitors)</td><td>~800W</td><td>~5–6 hours</td></tr>"
                "<tr><td>Space heater or window AC, alone</td><td>~1,200W</td><td>~3–4 hours</td></tr>"
                "</tbody></table>",
                "<p>Runtimes assume about 12% inverter losses and typical duty cycles. The honest summary: one module carries a home's essentials through the night or a workday outage, and pairs naturally with solar - a modest array refills 5kWh by early afternoon, which is why this size is the standard first step for off-grid cabins and RV-adjacent builds too.</p>",
            ]),
            ("'5kWh battery' can mean three different products", [
                "<ul><li><b>One 48V 100Ah module (this page):</b> bare storage - needs a 48V inverter, wins on $/Wh, expands in matching steps.</li><li><b>A wall-mounted 5kWh unit:</b> the same 5.12kWh in a slim finished case (several are in the table below); tidier, usually a small $/Wh premium.</li><li><b>A ~5kWh portable power station:</b> battery, inverter and outlets in one box. A different purchase - the convenience is priced into its $/Wh, and it does not parallel into a home bank the way modules do. This tracker prices the module class; compare a station's $/Wh against the table before assuming it is the simpler buy.</li></ul>",
                "<p>Nearly every 5kWh battery is a 100Ah battery in a different case, so pick the case before the brand. For every 100Ah model ranked in one list, use the <a href=\"/48v-100ah-lifepo4-battery/\">48V 100Ah page</a>. For rack modules on their own, our sister site prices a <a href=\"https://serverrackbatteries.com/10kwh-battery-bank/\">10kWh bank from two of them</a>.</p>",
            ]),
            ("When 5kWh is enough - and the day it isn't", [
                "<p><b>Enough:</b> overnight essentials backup, a cabin or workshop on solar, a home office that cannot go down, the first module of a planned bank. <b>Not enough:</b> multi-day outages without recharge, electric heating or cooking as backup loads, or a well pump plus everything else at once - those start at 10kWh and usually land at 20.</p>",
                "<p>Expanding later is a wiring job, not a replacement: same brand and model, in parallel, within the model's parallel limit (commonly up to 16). The <a href=\"/48v-lifepo4-series-parallel-guide/\">series &amp; parallel guide</a> covers the rules, and the <a href=\"/home-battery-system/\">home battery system page</a> compares the grown bank against installed-system quotes.</p>",
            ]),
        ],
        "faqs": [
            ("How much does a 5kWh battery cost?",
             "In the 48V module class, 5.12kWh of storage currently runs {low5k} at the cheapest tracked $/Wh to {med5k} at the median. The {n} listings we track at this size run from {minprice} to {maxprice} each, for the battery only."),
            ("Is a 5kWh battery the same as a 48V 100Ah battery?",
             "Yes, in this class: 51.2V × 100Ah = 5,120Wh = 5.12kWh. The names are used for the same products. This page compares the types of case and what one battery runs. The 100Ah page ranks every model."),
            ("How long will a 5kWh battery power a house?",
             "Essentials only (fridge, lights, internet, ~300W average): roughly 15 hours. Add a furnace blower and it is about 7–8 hours. It will not carry electric heating, cooking or AC for long - those loads need a 10–20kWh bank."),
            ("Can I start with 5kWh and add more later?",
             "Yes - that is the design. Modules of the same brand and model connect in parallel up to the model's limit, so a bank grows 5.12kWh at a time without replacing the first module. Buy the second module from the same model line while it is current."),
        ],
        "related": ["10kwh-battery", "48v-100ah-lifepo4-battery", "home-battery-system"],
    },
    {
        "slug": "price-per-watt-hour",
        "updated": "2026-12-29",
        "title": "Price per Watt-Hour: The Only Fair Way to Compare Battery Prices",
        "desc": "Why $/Wh beats sticker price and amp-hours when comparing batteries - the method behind every table on this site, with worked examples from live listings.",
        "h1": "Price per Watt-Hour, Explained with Live Numbers",
        "blurb": "The method behind every ranking on this site: why a $449 battery can be cheaper than a $300 one.",
        "lede": "Compare battery prices by dividing the listed price by the rated watt-hours. <b>Price per watt-hour ($/Wh)</b> puts packs of different sizes on the same scale. Across {n} tracked 48V listings, the listed prices currently range from <b>${minppw}/Wh to ${maxppw}/Wh</b>.",
        "filter": "picks:price-per-watt-hour",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "The lowest price per Wh at each 48V size",
        "sections": [
            ("The worked example (today's live cheapest)", [
                "<p>The current $/Wh leader in the table below is the <b>{cheap_title}</b> at {cheap_price}. Its capacity is {cheap_cap}, so the math is {cheap_price} ÷ its watt-hours = <b>${cheap_ppw}/Wh</b>. Do the same division for any battery - price ÷ (volts × amp-hours) - and every product in this category lands on one comparable scale, whatever its size or shape.</p>",
            ]),
            ("Why amp-hours mislead", [
                "<p>A 12V 100Ah battery and a 48V 100Ah battery share a number and nothing else: the 48V one stores four times the energy. Amp-hours mean little until you multiply them by volts. Within one voltage, larger batteries usually cost less per Wh, because one case and one BMS are shared by more cells.</p>",
            ]),
            ("When $/Wh is not the whole story", [
                "<ul><li><b>Features cost money:</b> self-heating, Bluetooth monitoring and inverter communications raise $/Wh - sometimes worth it (a frozen battery that can't charge is worth $0/Wh).</li><li><b>Form factor:</b> rack modules are cheap per Wh but need a rack and a 48V inverter; a drop-in 12V costs more per Wh and installs in minutes.</li><li><b>Warranty and support:</b> a premium brand at $0.30/Wh with a 10-year US warranty can be the rational buy over a $0.15/Wh no-name - $/Wh ranks price, not risk.</li></ul>",
                "<p>Our tables therefore sort by $/Wh and show the brand, capacity and price alongside - the sort is the method, the row is the context. The full method, including how prices are gathered and how stale data is hidden, is on the <a href=\"/about/\">about page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("How do I calculate price per watt-hour?",
             "Divide the price by the battery's watt-hours. Watt-hours = nominal volts × amp-hours (a 51.2V 100Ah battery = 5,120Wh). A $860 battery at 5,120Wh costs $0.168/Wh. Multiply by 1,000 for $/kWh ($168/kWh)."),
            ("What is a good price per watt-hour for LiFePO4?",
             "It moves with the market, which is why this site tracks it live: the 48V table currently spans ${minppw}–${maxppw}/Wh with a ${medppw} median. As a orientation, bare batteries and rack modules sit at the low end; small, feature-heavy and premium-brand packs sit at the high end."),
            ("Why don't manufacturers advertise $/Wh?",
             "Because it makes premium pricing visible. A brand whose battery costs twice the $/Wh of a competitor's prefers to sell capacity stories, cycle counts and features. A price-per-unit table is the one comparison no single maker will publish against the whole market - so we do."),
        ],
        "related": ["48v-100ah-lifepo4-battery", "how-to-choose", "home-battery-system"],
    },
    {
        "slug": "whole-home-battery-backup",
        "updated": "2026-12-29",
        "title": "Whole-Home Battery Backup: How Much Storage a House Really Needs",
        "desc": "Whole-home backup is a loads problem, not a product: runtime math for 10, 20 and 30kWh banks, what stays on, and what the batteries cost at live $/Wh.",
        "h1": "Whole-Home Battery Backup, Priced and Sized Honestly",
        "blurb": "What 'whole-home' really takes: the load table, the 20kWh reality, and live battery costs.",
        "lede": "How big a battery backs up a whole house depends on what you refuse to switch off. A 10.24kWh bank runs a fridge, lights and internet for about a day. Adding a furnace blower and a well pump, about 800W on average in all, takes <b>about 22kWh for a full day, or five 100Ah batteries</b>. At the median 48V price that is about {med10k} for every 10.24kWh. Below: hours for each set of loads, then the cheapest batteries that carry each one through a full day.",
        "filter": "picks:whole-home-battery-backup",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "The biggest 48V batteries, and the sets priced above",
        "sections": [
            ("The load table nobody shows you", [
                "<table><thead><tr><th>Load</th><th>Draw</th><th>On 10.24kWh</th><th>On 20.48kWh</th></tr></thead><tbody>"
                "<tr><td>Fridge + lights + internet + phones</td><td>~300W avg</td><td>~30 hrs</td><td>~60 hrs</td></tr>"
                "<tr><td>Above + furnace blower (gas heat)</td><td>~600W avg</td><td>~15 hrs</td><td>~30 hrs</td></tr>"
                "<tr><td>Above + well pump cycling</td><td>~800W avg</td><td>~11 hrs</td><td>~23 hrs</td></tr>"
                "<tr><td>Above + mini-split AC (cycling)</td><td>~1,400W avg</td><td>~6 hrs</td><td>~13 hrs</td></tr>"
                "<tr><td>Electric range / dryer / EV charging</td><td>3,000W+</td><td>under 3 hrs</td><td>under 6 hrs</td></tr>"
                "</tbody></table>",
                "<p>Averages assume typical duty cycles and ~12% inverter losses; your furnace blower and pump will differ. The pattern is the point: each comfort load roughly halves runtime, and cooking/EV loads end the conversation - whole-home systems shed them by design, via a critical-loads panel or smart load management.</p>",
            ]),
            ("Critical loads vs true whole-home", [
                "<p>Most 'whole-home' installs are actually <b>critical-loads systems with a big bank</b>: a sub-panel carries the circuits that matter, and the 240V luxuries stay dark. True whole-home (a 200A service backed up wholesale) needs a high-power inverter stack and usually 30kWh+. For most houses the sensible middle is 20kWh, a critical-loads panel, and a generator inlet for the multi-day outage.</p>",
                "<p>Sizing steps: (1) list the loads from the table you refuse to lose; (2) multiply their average watts by your target hours; (3) divide by 0.88 for what the inverter loses; (4) divide by 5,120Wh per module and round up; (5) check the answer against the full-day table on this page. Our <a href=\"/home-battery-system/\">home battery system page</a> compares the DIY total against installed quotes.</p>",
            ]),
        ],
        "faqs": [
            ("How many kWh do I need for whole-home battery backup?",
             "For essentials-plus-comfort (fridge, lights, internet, furnace blower, well pump) through a full day, count on about 800W. At an 800W average and 88% inverter efficiency, allow 21.82kWh nameplate, or five 5.12kWh modules. Ten kWh covers the same loads for roughly half a day. True whole-service backup including electric cooking and AC starts around 30kWh and a much larger inverter."),
            ("Can a battery bank run my well pump and furnace?",
             "Yes - both are standard critical loads. A well pump's startup surge (often 2–3× its running watts) is the sizing constraint: the inverter must cover the surge, and the battery's discharge rating must feed it. That is an inverter spec check, not a storage problem."),
            ("What does a 20kWh DIY bank cost in batteries?",
             "At today's median 48V price, 10.24kWh costs about {med10k}, so 20.48kWh is roughly double that before the inverter, rack and electrical work. The full-day table on this page shows the cheapest set you can order at each size."),
        ],
        "related": ["home-battery-backup", "home-battery-system", "10kwh-battery"],
    },
    {
        "slug": "48v-314ah-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "48V 314Ah LiFePO4 Batteries: 16kWh in One Case, Priced by $/Wh",
        "desc": "The 314Ah class stores ~16kWh in a single 48V battery and usually has the lowest price per Wh on this site. Live prices for every 48V 280Ah to 330Ah model.",
        "h1": "48V 314Ah LiFePO4: The Biggest Single-Case Value in 48V",
        "blurb": "One case, ~16kWh, and the lowest $/Wh in the 48V catalog - the 314Ah class compared live.",
        "lede": "A 48V 314Ah battery stores about <b>16,000Wh in one case</b> - as much as three standard 100Ah modules - and because one case and one BMS carry all of it, the class holds the lowest $/Wh in this catalog: the current leader is <b>{cheap_price} (${cheap_ppw}/Wh)</b>. Only {n} models are tracked in this class today, so the table is short; the comparison math below is where the decision lives.",
        "filter": "ah280_330",
        "table_heading": "48V 314Ah-class batteries, ranked by $/Wh",
        "sections": [
            ("One 314Ah vs three 100Ah modules", [
                "<table><thead><tr><th></th><th>1 × 314Ah</th><th>3 × 100Ah</th></tr></thead><tbody>"
                "<tr><td>Energy</td><td>~16.0kWh</td><td>15.36kWh</td></tr>"
                "<tr><td>Cases / BMS units</td><td>1</td><td>3</td></tr>"
                "<tr><td>Wiring</td><td>One pair of cables</td><td>Busbar + 3 pairs, balanced leads</td></tr>"
                "<tr><td>Failure mode</td><td>Whole bank down</td><td>One module down, 2/3 capacity remains</td></tr>"
                "<tr><td>Expansion</td><td>Parallel a second 314Ah (32kWh)</td><td>Add modules one 5.12kWh step at a time</td></tr>"
                "</tbody></table>",
                "<p>The $/Wh column in the table prices the first option; the <a href=\"/48v-100ah-lifepo4-battery/\">100Ah table</a> prices the second. Neither is universally right: single-case wins on cost and simplicity, modules win on redundancy and incremental growth. How the $/Wh column itself is calculated is set out on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page.</p>",
            ]),
            ("Who should not buy one", [
                "<ul><li><b>Anyone who can't move it:</b> a 314Ah 48V battery is a ~300 lb class object. Plan the install location before the purchase.</li><li><b>Anyone building incrementally on a budget:</b> the first step is the whole 16kWh; modules let you start at 5.12kWh.</li><li><b>Anyone whose inverter caps battery current low:</b> one BMS must supply the full discharge - check its continuous rating against your inverter's draw.</li></ul>",
            ]),
        ],
        "faqs": [
            ("How many kWh is a 48V 314Ah battery?",
             "51.2V × 314Ah ≈ 16.1kWh nominal; makers rate these units at about 16kWh. That equals roughly three 48V 100Ah modules (15.36kWh) in a single case."),
            ("Why is the 314Ah class cheaper per Wh?",
             "Fixed costs - case, BMS, terminals, shipping - are spread over 16kWh instead of 5.12kWh, and the cells themselves are the high-volume 314Ah format the industry standardized on. The table shows the result: this class holds the catalog's lowest $/Wh."),
            ("Can I parallel two 48V 314Ah batteries?",
             "Generally yes - most models in this class support parallel connection (commonly up to 4–16 units). Match brand and model, and confirm the limit and the communications wiring on the product page before ordering."),
        ],
        "related": ["48v-100ah-lifepo4-battery", "10kwh-battery", "solar-storage-batteries"],
    },
    {
        "slug": "off-grid-48v-battery-bank",
        "updated": "2026-12-29",
        "title": "Off-Grid 48V Battery Bank Sizing: Daily Cycles, Autonomy Days, Live Costs",
        "desc": "Off-grid banks are sized to daily consumption and cloudy-day autonomy, not outage hours. The method, a sizing table, and live 48V prices - refreshed {date}.",
        "h1": "Building an Off-Grid 48V Battery Bank That Survives November",
        "blurb": "Daily-cycle sizing for cabins and homesteads: consumption first, autonomy second, modules third.",
        "lede": "An off-grid bank is not a backup battery - it is the power company. Sizing flips accordingly: you start from <b>daily consumption</b> (not outage loads) and multiply by <b>autonomy days</b> (how many sunless days the bank must bridge). A frugal cabin that takes 5kWh a day from the battery needs 10kWh usable for 2 days of autonomy, or 12.5kWh of nameplate, while a full homestead at 20kWh/day needs four times that. Below: the sizing table, then what each size costs today with batteries you can order.",
        "filter": "picks:off-grid-48v-battery-bank",
        "stats": False,
        "table_heading": "The batteries priced above, and heated ones for a cold building",
        "sections": [
            ("The sizing table (nameplate, before you shop)", [
                "<table><thead><tr><th>Lifestyle</th><th>Daily use, at the battery</th><th>2 days autonomy</th><th>Modules (5.12kWh)</th></tr></thead><tbody>"
                "<tr><td>Weekend cabin (lights, fridge, devices)</td><td>~3kWh</td><td>~7.5kWh nameplate</td><td>2</td></tr>"
                "<tr><td>Frugal full-time (efficient home, gas heat/cooking)</td><td>~8kWh</td><td>~20kWh nameplate</td><td>4</td></tr>"
                "<tr><td>Typical homestead (well pump, workshop, laundry)</td><td>~15kWh</td><td>~37kWh nameplate</td><td>8</td></tr>"
                "<tr><td>Comfort off-grid (mini-splits, EV top-ups)</td><td>25kWh+</td><td>62.5kWh+ nameplate</td><td>13+</td></tr>"
                "</tbody></table>",
                "<p>Daily use here is what leaves the battery. If your number comes from a plug-in meter or the loads themselves, divide it by 0.88 first, because the inverter loses about 12%.</p>",
                "<p>Nameplate includes the two off-grid realities: you plan to use ~80% of rated capacity day-to-day (LiFePO4 allows it, but headroom extends life), and autonomy is calculated on usable energy. The other half of the design is generation: the array must refill a day's use in a winter day's sun, or the biggest bank only delays the generator. To run the same rule on your own daily kWh, the <a href=\"/48v-battery-bank-calculator/\">48V battery bank calculator</a> returns the count of 100Ah, 200Ah or 314Ah batteries and a live cost. For a cabin or van-scale system built up from individual appliances, the <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">LiFePO4 runtime and sizing calculator</a> adds loads one by one and checks the solar needed to refill them.</p>",
            ]),
            ("Why 48V is the off-grid default", [
                "<ul><li><b>Current stays sane:</b> a 5kW load draws ~100A at 48V vs ~400A at 12V - thinner cables, smaller breakers, less heat.</li><li><b>Inverter selection:</b> the serious off-grid inverter-chargers (and every hybrid worth its warranty) are 48V machines.</li><li><b>Daily cycling economics:</b> at one cycle a day, 6,000 cycles is about 16 years of use on paper. Batteries also age with time and heat, so read the warranty years too. Daily use is why the $/Wh you pay matters more off-grid than anywhere else. The <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page shows the calculation behind it.</li></ul>",
                "<p>For the grid-tied cousin of this math - sizing against outages instead of seasons - see the <a href=\"/whole-home-battery-backup/\">whole-home backup guide</a>; for the solar-first framing, the <a href=\"/solar-storage-batteries/\">solar storage table</a>. Far from a service center, it also pays to think about repairs before you buy: the <a href=\"/repairable-48v-lifepo4-battery/\">repairable 48V battery guide</a> covers packs with replaceable cells and BMS, and why a bank of several modules keeps an off-grid home running when one fails.</p>",
            ]),
        ],
        "faqs": [
            ("How big should an off-grid battery bank be?",
             "Daily use × autonomy days ÷ 0.88 (inverter losses) ÷ 0.8 (usable share). A home that uses 10kWh a day and wants 2 sunless days needs about 28.4kWh nameplate, or six 5.12kWh modules. If the 10kWh is already measured at the battery, skip the 0.88: that is 25kWh, or five. Measure daily kWh first, because everything else multiplies it."),
            ("How long does an off-grid LiFePO4 bank last?",
             "At one cycle per day, a bank rated 4,000–6,000 cycles reaches its cycle rating in 11–16 years, and LiFePO4 typically continues at reduced capacity beyond it. Calendar aging, heat and chronic undercharging from an undersized array are the usual real-world limiters."),
            ("Can I add modules to an off-grid bank later?",
             "Yes, within the model's parallel limit and ideally within the first year or two, matching brand and model. Off-grid banks commonly grow in stages - array first, bank second, or the reverse - as budget allows."),
        ],
        "related": ["solar-storage-batteries", "whole-home-battery-backup", "48v-314ah-lifepo4-battery"],
    },
    {
        "slug": "how-to-charge-48v-lifepo4-battery",
        "updated": "2026-12-22",
        "title": "48V Lithium Battery Charger Settings: How to Charge a 48V LiFePO4 at 58.4V",
        "desc": "48V LiFePO4 charger settings: 58.4V for a 16-cell pack, 54V for a 15-cell one, no equalization, plus the charge, float and cold limits five makers publish.",
        "h1": "Charging a 48V LiFePO4 Battery: The 58.4V Rule",
        "blurb": "One voltage to remember, three ways to deliver it, and the lead-acid settings to never use.",
        "lede": "Most '48V' LiFePO4 batteries are 51.2V packs with 16 cells, and they charge at up to <b>58.4V absorption</b> (16 × 3.65V) with <b>no equalization, ever</b>. Two exceptions matter: a true 48.0V pack has 15 cells and stops lower (Renogy's 48V 50Ah charges at <b>54V</b>), and some makers set a lower target than 58.4V. Whether the voltage comes from an inverter-charger, a solar controller or a bench charger matters less than the profile being a lithium one. Below: the settings table, what each maker publishes, how to tell 15 cells from 16, and the failure modes.",
        "filter": None,
        "sections": [
            ("The settings (for voltage-based charging)", [
                "<table><thead><tr><th>Parameter</th><th>48V LiFePO4 (51.2V pack)</th><th>Notes</th></tr></thead><tbody>"
                "<tr><td>Absorption / bulk target</td><td>56.8–58.4V; 58.4V is the ceiling (some makers go lower, see below)</td><td>Hold briefly; LiFePO4 needs no long absorption soak</td></tr>"
                "<tr><td>Float</td><td>54.0–54.4V, or float off</td><td>For standby systems; cyclic systems can skip float</td></tr>"
                "<tr><td>Equalization</td><td><b>OFF - never</b></td><td>Equalize voltages (60V+) trip or damage the BMS</td></tr>"
                "<tr><td>Low-temp charge cutoff</td><td>0°C / 32°F</td><td>The BMS should enforce it; the charger setting is the second lock</td></tr>"
                "<tr><td>Charge current</td><td>0.2–0.5C typical (20–50A per 100Ah)</td><td>Check the model's max; slower is gentler</td></tr>"
                "</tbody></table>",
                "<p>If your battery talks to your inverter (CAN/RS485 closed-loop), the BMS sets these values itself and the table becomes a cross-check rather than an input - one reason rack modules, which almost all have comms, are forgiving in inverter systems. The <a href=\"/server-rack-batteries/\">rack-format page</a> covers that class.</p>",
                "<p>To check a charge from the meter, compare against the <a href=\"/48v-lifepo4-voltage-chart/\">48V LiFePO4 voltage chart</a>: it lists full charge, absorption and float alongside the rested voltage at every 10% of charge, so you can tell a pack sitting at 58.4V on the charger from one resting full at about 54V.</p>",
            ]),
            ("What each maker actually specifies", [
                "<p>The table above is the general profile. Makers do not all publish the same numbers, so this one uses only their own manuals, spec sheets and product pages, checked December 22, 2026. Where we found no figure, the cell says so. Your model's manual wins over both tables.</p>",
                "<table><thead><tr><th>Maker and model</th><th>Charge / absorption</th><th>Float</th><th>Cold charging</th><th>Cells in series</th></tr></thead><tbody>"
                "<tr><td><a href=\"/brand/eco-worthy/\">Eco-Worthy</a> 48V 100Ah rack (51.2V)</td><td>58.4V maximum; 56.8–58.4V absorption for 60–120 minutes</td><td>56.0–56.8V</td><td>Blocked below 32°F / 0°C, resumes above 41°F / 5°C</td><td>Not stated</td></tr>"
                "<tr><td><a href=\"/brand/litime/\">LiTime</a> 51.2V 100Ah</td><td>57.6V ±0.8V (56.8–58.4V)</td><td>Not stated</td><td>Blocked below 32°F / 0°C, resumes above 41°F / 5°C</td><td>16</td></tr>"
                "<tr><td><a href=\"/brand/renogy/\">Renogy</a> 51.2V 105Ah golf cart</td><td>58.4V (its dedicated charger)</td><td>Not stated</td><td>Blocked at 32°F / 0°C, resumes at 37.4°F / 3°C</td><td>16</td></tr>"
                "<tr><td><a href=\"/brand/renogy/\">Renogy</a> 48V 50Ah self-heating (48.0V)</td><td><b>54V</b> ±0.2V</td><td>Allowed; no separate voltage clearly stated</td><td>Blocked at 32°F / 0°C, resumes at 41°F / 5°C; heater starts below 32°F</td><td><b>15</b></td></tr>"
                "<tr><td><a href=\"/brand/sungoldpower/\">SunGoldPower</a> SG48100P rack (51.2V)</td><td>54.5V recommended; 57.6V maximum</td><td>Not stated</td><td>Charging range starts at 32°F / 0°C</td><td>Not stated</td></tr>"
                "<tr><td><a href=\"/brand/sungoldpower/\">SunGoldPower</a> SGH48100T self-heating rack (51.2V)</td><td>56.0V</td><td>54.6V</td><td>Charging range starts at 14°F / -10°C; heater runs below 41°F / 5°C</td><td>Not stated</td></tr>"
                "<tr><td><a href=\"/brand/vatrer/\">Vatrer</a> 51.2V 100Ah rack</td><td>58.4V (56.8–58.4V)</td><td>Prolonged float prohibited</td><td>Blocked near 32°F / 0°C (±7.2°F)</td><td>16</td></tr>"
                "</tbody></table>",
                "<p>Three things stand out. <b>SunGoldPower sits well under 58.4V:</b> its SG48100P manual puts the battery's own overcharge warning at 57.6V, so a generic 58.4V setting is too high for it. <b>Float is where makers disagree most</b>, from 56.0–56.8V at Eco-Worthy to a ban on prolonged float at Vatrer. <b>And one Renogy pack is not a 51.2V battery at all.</b></p>",
                "<p><b>Sources, checked December 22, 2026:</b> Eco-Worthy Cubix 100 manual and product page, and ECO-LFP48100 datasheet; LiTime 51.2V 100Ah user manual and ComFlex product page; Renogy RBT48105LFP-GC-G1 manual (April 2025) and RBT4850LFPSH manual (September 2024); SunGoldPower SG48100P and SGH48100T manuals; Vatrer 51.2V 100Ah rack product page and user guide. We read these documents; we did not test the batteries.</p>",
            ]),
            ("15 cells or 16? Check before you set 58.4V", [
                "<p>'48V' is a class name, and two different packs share it. The nominal voltage on the label tells you which one you own, because each LiFePO4 cell is 3.2V.</p>",
                "<table><thead><tr><th>Label says</th><th>Cells in series</th><th>Full charge at 3.65V per cell</th></tr></thead><tbody>"
                "<tr><td>51.2V</td><td>16 (16S)</td><td>58.4V</td></tr>"
                "<tr><td>48.0V</td><td>15 (15S)</td><td>54.75V</td></tr>"
                "</tbody></table>",
                "<p>Most packs tracked here are 51.2V. The exception to know is Renogy's 48V 50Ah self-heating battery: its manual lists 15 cells, a 54V charge voltage and an overvoltage disconnect of 56.3V. A charger set to 58.4V would run past that limit.</p>",
                "<p>The mistake runs the other way too. A 16-cell pack on a 54V charger stays under most makers' absorption range, so it may stop short of full. Do not parallel a 15-cell pack with a 16-cell one: their full voltages are about 3.65V apart.</p>",
            ]),
            ("The three charging mistakes that actually hurt", [
                "<ul><li><b>The lead-acid charger with equalization:</b> a 48V golf-cart or forklift charger that runs an automatic equalize cycle will push the pack over-voltage until the BMS disconnects - repeatedly, every charge. If the charger can't disable equalization, it can't charge lithium.</li><li><b>Charging below freezing:</b> lithium plates permanently when charged under 0°C. Unheated garage installs need a BMS with low-temp cutoff (verify it - not all have it) or a self-heating model.</li><li><b>Bank charging with mixed states of charge:</b> paralleling a full module with an empty one creates a large equalizing current between them. Bring modules to a similar voltage before connecting, and charge the bank as one battery thereafter.</li></ul>",
                "<p>Charging from solar follows the same profile through the MPPT's lithium setting; charging from the grid or a generator is the inverter-charger's job. Either way the battery only cares about the voltage curve and the temperature - see the batteries themselves, ranked by $/Wh, on the <a href=\"/\">48V table</a>.</p>",
            ]),
        ],
        "faqs": [
            ("What is the full charge voltage of a 48V LiFePO4 battery?",
             "58.4V while it is on the charger, for the usual 51.2V pack: 16 cells at 3.65V each, which is the same number as the absorption voltage setting. Once it rests off the charger, a full pack reads about 54.4V (3.40V per cell, from Renogy's published chart). The <a href=\"/48v-lifepo4-voltage-chart/\">48V voltage chart</a> lists every step down to empty."),
            ("What voltage should I charge a 48V LiFePO4 battery to?",
             "Up to 58.4V for a 51.2V (16-cell) pack; most makers publish 56.8–58.4V, and SunGoldPower goes lower (54.5V or 56.0V by model). A 48.0V (15-cell) pack stops lower: Renogy's 48V 50Ah charges at 54V. The manual for your model wins. Never use a charger whose profile exceeds 58.4V or runs an equalization stage."),
            ("Is my 48V LiFePO4 battery 15S or 16S?",
             "Read the nominal voltage on the label. 51.2V means 16 cells in series (16S), full at 58.4V. 48.0V means 15 cells (15S), full at 54.75V. If the label only says 48V, look for the charge voltage in the manual: about 54V usually points to 15 cells, and 56.8–58.4V to 16."),
            ("Can I use my 48V lead-acid golf cart charger on LiFePO4?",
             "Only if it has a lithium profile or its equalization can be fully disabled and its output capped at 58.4V. Most basic lead-acid cart chargers fail one of those tests; a LiFePO4-profile 58.4V charger is the correct replacement."),
            ("How long does a 48V 100Ah battery take to charge?",
             "At a 50A charge rate, about 2 hours from empty plus a short absorption tail; at 20A, about 5 hours. In inverter systems the practical limit is usually the inverter-charger's charge rating or the solar array, not the battery."),
        ],
        "related": ["golf-cart-batteries", "solar-storage-batteries", "how-to-choose"],
    },
    {
        "slug": "eco-worthy-vs-litime-48v",
        "updated": "2026-12-08",
        "title": "Eco-Worthy vs LiTime 48V LiFePO4: Rack, Golf Cart and 16kWh, Live $/Wh",
        "desc": "Two different 48V catalogs: Eco-Worthy's {eco_worthy_n} tracked models (rack module, 16kWh floor battery, backup kit) vs LiTime's {litime_n} across golf cart, floor and rack - live $/Wh, refreshed {date}.",
        "h1": "Eco-Worthy vs LiTime 48V: Concentrated vs Everywhere",
        "blurb": "Eco-Worthy bets on a rack module and one huge floor battery; LiTime covers golf carts to rack. Live $/Wh sorts out the overlap.",
        "lede": "At 48V these brands barely overlap - and that is the comparison. Eco-Worthy's tracked catalog is <b>{eco_worthy_n} models</b>: a server rack module, a 16kWh-class floor battery, and a battery-plus-inverter backup kit. LiTime's is <b>{litime_n} models</b>, from 30Ah golf-cart packs to 100Ah floor and rack units. Where they do meet, the numbers are close: the cheapest stored energy across both catalogs is <b>${minppw}/Wh</b>, and the current leader is the <b>{cheap_title}</b> at {cheap_price}. Pick your job first below; then let the table price it.",
        "filter": "brand:Eco-Worthy+LiTime",
        "table_heading": "Eco-Worthy and LiTime 48V batteries, ranked by $/Wh",
        "sections": [
            ("The job decides the brand before price does", [
                "<table><thead><tr><th>Job</th><th>Eco-Worthy</th><th>LiTime</th></tr></thead><tbody>"
                "<tr><td>Home storage in a rack</td><td>Cubix100 100Ah rack module - its home-storage bet</td><td>ComFlex 100Ah rack module, plus a shelf of 100Ah floor units</td></tr>"
                "<tr><td>Big single-case storage (~16kWh)</td><td>314Ah-class floor battery - the $/Wh leader on this page</td><td>No 314Ah rival tracked; its big end is a 150Ah golf/UTV pack</td></tr>"
                "<tr><td>Golf cart conversion</td><td>Not its fight in this catalog</td><td>30Ah/60Ah GC2-format packs, 100Ah cart batteries and a full conversion kit</td></tr>"
                "<tr><td>One-box home backup</td><td>A 5.12kWh battery + 3.5kW inverter kit, priced as one row in the table</td><td>Batteries only - the inverter is a separate purchase</td></tr>"
                "</tbody></table>",
                "<p>That table is the honest summary: if your job is a golf cart, this head-to-head is over before price enters it, and the <a href=\"/golf-cart-batteries/\">golf cart table</a> is the right page. If your job is home storage, both brands are live options and the $/Wh column below is the arbiter.</p>",
            ]),
            ("Where they meet: the 100Ah / 5.12kWh class", [
                "<p>The overlap class is 48V 100Ah - 5,120Wh, the standard storage brick. Eco-Worthy fields it as a single rack module with inverter communications. LiTime fields it nine ways in this catalog: rack, floor, marine, Bluetooth and Victron-ready variants at several price tiers. Same stored energy in every one of those rows, so the spread between them is the price of format and features, stated in $/Wh instead of adjectives.</p>",
                "<ul><li><b>Rack format</b> buys CAN/RS485 closed-loop inverter pairing and one-module-at-a-time expansion - the home-storage default.</li><li><b>Floor format</b> buys simpler placement where no rack exists, often at a small $/Wh premium.</li><li><b>The 314Ah outlier:</b> Eco-Worthy's big floor battery undercuts every 100Ah row on $/Wh because one case and one BMS carry ~16kWh - the trade is a very heavy install and an all-or-nothing failure mode, detailed on the <a href=\"/48v-314ah-lifepo4-battery/\">314Ah page</a>.</li></ul>",
                "<p>One caution on the kit row: Eco-Worthy's home-backup bundle prices a battery <i>and</i> an inverter together, so its $/Wh reads high against bare batteries. It is in the table because the maker sells it that way - compare it against a battery-plus-inverter total, not against bare-battery rows.</p>",
            ]),
        ],
        "faqs": [
            ("Is Eco-Worthy or LiTime cheaper at 48V?",
             "By $/Wh, the current leader across both catalogs is the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh). In the shared 100Ah class the brands sit within a few cents per watt-hour of each other and maker sales move the lead - the live table, refreshed several times a day, is the standing answer."),
            ("Which brand is better for a 48V golf cart conversion?",
             "In the catalogs tracked here, LiTime is the golf-cart brand: it fields GC2-format 30Ah/60Ah packs, cart-specific 100Ah units and a complete conversion kit, while Eco-Worthy's tracked 48V line is storage-focused. Whichever pack you choose, its continuous discharge rating must cover your controller's draw, and it needs a 58.4V LiFePO4-profile charger."),
            ("Can I parallel Eco-Worthy and LiTime 48V batteries together?",
             "Makers advise against it: match brand, model and age in a parallel bank, and closed-loop inverter communication needs one BMS protocol in charge. Build the bank from a single model - the per-module $/Wh saving compounds with every module you add."),
        ],
        "related": ["48v-100ah-lifepo4-battery", "48v-314ah-lifepo4-battery", "golf-cart-batteries"],
    },
    {
        "slug": "48v-lifepo4-series-parallel-guide",
        "updated": "2026-12-08",
        "title": "48V LiFePO4 in Series & Parallel: Why Parallel Is the Only Move",
        "desc": "Series-wiring 48V LiFePO4 would make a 102.4V battery almost no inverter accepts - and most makers prohibit it. Parallel is the scaling path: bank sizes priced live, busbar current math, and the expansion rules.",
        "h1": "48V LiFePO4 in Series and Parallel: Parallel Is the Whole Game",
        "blurb": "At 48V the series door is closed and parallel does all the scaling: bank sizes, current math, and adding modules without unbalancing the bank.",
        "lede": "At 12V, series and parallel are both tools. At 48V the answer flips: <b>series is effectively closed</b> - two 51.2V packs in series make a 102.4V battery that mainstream inverters cannot use and most makers explicitly prohibit - while <b>parallel is the designed scaling path</b>, commonly rated for <b>4–16 modules</b> depending on the model. Every bank this site prices, from a 10.24kWh backup to a 20kWh whole-home build, is a parallel story. The tracked 48V catalog ({n} models) currently starts at <b>${minppw}/Wh</b>; this guide is the parallel math that turns those rows into a bank.",
        "filter": None,
        "sections": [
            ("Why series stops at 48V", [
                "<table><thead><tr><th>Wiring two 48V 100Ah packs</th><th>Result</th><th>Verdict</th></tr></thead><tbody>"
                "<tr><td>In series</td><td>102.4V nominal · 100Ah · 10.24kWh, charging near 116.8V</td><td><b>Not a supported system voltage</b> - no mainstream 48V inverter accepts it, and the packs' BMS hardware is built for 51.2V-class service</td></tr>"
                "<tr><td>In parallel</td><td>51.2V · 200Ah · 10.24kWh</td><td>The standard bank step - same voltage, double the energy and double the available discharge current</td></tr>"
                "</tbody></table>",
                "<p>Higher-voltage storage does exist, but as a different product category: factory-matched high-voltage stacks with their own inverters, not loose 48V packs wired nose-to-tail. Within this category the rule is simple - <b>if a model's documentation does not explicitly rate it for series use, series is prohibited</b>, and in this catalog that documentation essentially never does. Treat any 'just wire two for 96V' forum advice as a warranty-voiding experiment: the first BMS to trip in a series string absorbs voltage it was never built for.</p>",
            ]),
            ("Parallel bank sizes, priced at today's $/Wh", [
                "<table><thead><tr><th>Modules in parallel (100Ah each)</th><th>Bank size</th><th>That much storage at the cheapest tracked $/Wh</th><th>At the median $/Wh</th></tr></thead><tbody>"
                "<tr><td>1</td><td>5.12kWh</td><td class='num'>{low5k}</td><td class='num'>{med5k}</td></tr>"
                "<tr><td>2</td><td>10.24kWh</td><td class='num'>{low10k}</td><td class='num'>{med10k}</td></tr>"
                "<tr><td>4</td><td>20.48kWh</td><td class='num'>2× the 10.24kWh row</td><td class='num'>2× the 10.24kWh row</td></tr>"
                "<tr><td>8</td><td>40.96kWh</td><td class='num'>4× the 10.24kWh row</td><td class='num'>4× the 10.24kWh row</td></tr>"
                "</tbody></table>",
                "<p>Costs are the battery line only, computed from the live $/Wh figures in the lede - rack, busbar, inverter and electrical work are separate, and the <a href=\"/10kwh-battery/\">10kWh page</a> works the most common target in full. Module size changes the step, not the method: a 314Ah floor battery is ~16kWh in a single case, so one unit parallels the way three 100Ah modules do - the <a href=\"/48v-314ah-lifepo4-battery/\">314Ah page</a> covers that class. What never changes is the ceiling: stay inside the model's stated parallel limit, however generous the bank table looks.</p>",
            ]),
            ("Current is the real design constraint", [
                "<p>Parallel wiring adds more than capacity - it adds discharge current, because each module's BMS contributes its rating to the bank. It also concentrates that current in your cabling. Size the copper from the inverter, not from the batteries:</p>",
                "<table><thead><tr><th>Inverter size</th><th>DC draw at 51.2V (approx.)</th><th>Wiring implication</th></tr></thead><tbody>"
                "<tr><td>3kW</td><td>~60A</td><td>One module can feed it; standard interconnects cope</td></tr>"
                "<tr><td>5kW</td><td>~100A</td><td>Two modules' BMS headroom; busbar territory begins</td></tr>"
                "<tr><td>8kW</td><td>~160A</td><td>Busbar with equal-length module leads - daisy-chained cables starve the far modules</td></tr>"
                "<tr><td>12kW</td><td>~235A</td><td>Serious copper and a main fuse rated for the full bank; professional design territory</td></tr>"
                "</tbody></table>",
                "<ul><li><b>Busbar over daisy-chain</b> once you pass two modules: every module gets its own equal-length pair to a common busbar, so current (and wear) shares evenly instead of favoring the module nearest the inverter.</li><li><b>Fuse the bank, not just the inverter:</b> a fuse or breaker per module string plus a main disconnect is the standard defensive layout for multi-module banks.</li><li><b>Communications are part of parallel wiring:</b> in an inverter system one module is the master - set the address/DIP switches per the manual and daisy-chain the CAN/RS485 link module to module, then master to inverter. A bank whose modules cannot agree on state of charge will charge unevenly no matter how good the copper is.</li></ul>",
            ]),
            ("Adding modules later, without unbalancing the bank", [
                "<ol><li><b>Same brand, same model.</b> A bank is one product repeated; a different model's BMS will not share current or communicate as an equal.</li><li><b>Sooner beats later.</b> Add within the first year or two where you can - a fresh module paralleled with a heavily cycled one will be dragged toward the older bank's behavior.</li><li><b>Match voltage before you connect.</b> Charge (or discharge) the new module until its resting voltage sits within a few tenths of a volt of the bank's, then connect. Skipping this dumps a large equalizing current through the interconnects the moment the terminals meet.</li><li><b>Re-commission the communications.</b> New module gets the next address, the master re-reads the bank, and the inverter's battery capacity setting goes up by 5.12kWh per module.</li><li><b>Re-check the ceiling.</b> The model's parallel limit and the inverter's maximum charge/discharge current both still apply to the enlarged bank.</li></ol>",
                "<p>Planned from the start, expansion is the format's whole advantage - it is why the <a href=\"/off-grid-48v-battery-bank/\">off-grid bank guide</a> and the <a href=\"/server-rack-batteries/\">rack-format page</a> both build their sizing around parallel steps rather than one heroic battery. It is also the practical answer to repairability: a module that fails can be pulled while the rest keep running, and the <a href=\"/repairable-48v-lifepo4-battery/\">repairable 48V battery guide</a> compares that route with packs whose cells and BMS you can replace yourself.</p>",
            ]),
        ],
        "faqs": [
            ("Can I connect 48V LiFePO4 batteries in series?",
             "Assume no. Two 51.2V packs in series produce 102.4V nominal - beyond the ratings of 48V-class BMS hardware and outside the battery input range of mainstream 48V inverters - and most makers prohibit it outright. Unless a model's documentation explicitly rates it for series use (rare in this class), series wiring risks BMS damage and voids the warranty. Higher-voltage systems exist as factory-matched stacks, a different product category."),
            ("How many 48V LiFePO4 batteries can I put in parallel?",
             "Commonly 4–16 units, depending on the model - rack modules often sit at the generous end because parallel expansion is their design brief. The exact limit is stated on the product page, and the bank must also respect the inverter's maximum battery current and capacity settings."),
            ("Can I parallel a rack battery with a floor battery?",
             "Electrically both are 51.2V, but makers advise one brand and model per bank: BMS behavior differs, current shares unevenly, and closed-loop inverter communication needs a single protocol in charge - a mixed bank usually falls back to voltage-based charging and loses the smart features you paid for. The tables on this site price single-model banks; the saving from mixing rarely survives the compromises."),
        ],
        "related": ["48v-100ah-lifepo4-battery", "server-rack-batteries", "off-grid-48v-battery-bank"],
    },
    {
        "slug": "golf-cart-lithium-conversion-mistakes",
        "updated": "2026-12-15",
        "title": "Golf Cart Lithium Conversion Mistakes: The 7 That Cost Money",
        "desc": "Most failed 48V golf cart lithium conversions are not battery failures - they are charger, current-rating and wiring mistakes made before the pack ever turns a wheel. The seven, priced against live packs.",
        "h1": "Golf Cart Lithium Conversion Mistakes: The Pack Is Rarely the Problem",
        "blurb": "Seven conversion mistakes - the wrong charger, an undersized discharge rating, reused corroded cables - and the checklist that avoids all of them.",
        "lede": "A 48V lithium conversion looks like a battery swap and behaves like a small electrical project. The packs themselves are the reliable part - the {n} golf-cart models in the live table below start at <b>${minppw}/Wh</b> (cheapest today: <b>{cheap_title}</b> at {cheap_price}) - while the failures cluster around everything the pack connects to: the charger it inherits, the controller current it must feed, and wiring that was already tired under lead-acid. These are the seven mistakes that turn a good pack into a bad conversion, in the order they usually bite.",
        "filter": "golf",
        "table_heading": "The 48V golf cart packs this guide is priced against, ranked by $/Wh",
        "sections": [
            ("Mistakes 1–3: the electrical mismatches", [
                "<p><b>1. Keeping the lead-acid charger.</b> The single most common conversion failure. A 48V lead-acid cart charger is built to push a finishing voltage lead-acid likes and, on many models, to run an automatic equalization stage - voltages a LiFePO4 pack's BMS will (correctly) refuse by disconnecting, mid-charge, every charge. If the old charger has no lithium profile and cannot cap output at <b>58.4V</b> with equalization fully off, it is not a charger for your new pack; it is a recurring fault. Budget the LiFePO4-profile charger as part of the conversion, not as an accessory - the full settings table is in the <a href=\"/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>.</p>",
                "<p><b>2. Buying amp-hours and ignoring discharge current.</b> A cart controller does not sip: acceleration and hills ask for short, heavy current draws, and the pack's <i>continuous discharge rating</i> (set by its cells and BMS) is the number that decides whether the cart pulls cleanly or sags and cuts out under load. This is where the table's small rows mislead the unwary: LiTime rates its single 30Ah GC2-format packs at 60A or 80A continuous, with a separate limit of 2,000W or 3,000W for a cart (about 39A or 59A at 51.2V), and a forum figure for a stock cart is up to about 150 to 160A on a hard start, without saying for how long. Match the continuous rating of the pack (or paralleled set) to the most your controller can draw from the battery first, and stay within the pack's power limit as well when its page gives one; the $/Wh column only gets a vote after the current math passes. The <a href=\"/golf-cart-lithium-battery-calculator/\">golf cart lithium battery calculator</a> works out both numbers from your old lead-acid set and the most your controller can draw from the battery.</p>",
                "<p><b>3. Forgetting the cart's own charge gatekeeper.</b> Some carts - Club Car's onboard computer is the famous case - route charging through electronics programmed around lead-acid behavior, and a lithium pack behind them charges erratically or not at all until the conversion addresses it (a bypass or a kit designed for the cart). It is also why complete conversion kits exist as a category: one row in the table below is a battery-plus-hardware kit priced as a single product. Before ordering any pack, search your exact cart model plus 'OBC' and 'lithium conversion' - ten minutes of reading beats a weekend of troubleshooting.</p>",
            ]),
            ("Mistakes 4–7: the physical and system oversights", [
                "<p><b>4. Reusing tired cables and skipping the fuse.</b> Conversion day reveals cables that were 'fine' for years: green corrosion at the lugs, insulation rubbed thin, a main cable one gauge optimistic. Lead-acid's internal resistance forgave some of that; lithium's low resistance delivers fault current far faster, which makes a proper main fuse or breaker and clean, correctly gauged cables more important after the swap, not less. If a cable looks questionable next to the old pack, it does not get promoted to the new one.</p>",
                "<p><b>5. Being surprised by the missing 250 pounds.</b> A six-battery 48V lead-acid set typically weighs in the region of 350–400 lb; a single 100Ah lithium pack is roughly a quarter of that (typical class figures, not tracked prices). The cart will ride higher, handle lighter and stop differently, and weight that used to sit low and central is simply gone. None of this is a reason to stay with lead - the acceleration and hill-climbing gains are the point of converting - but check the pack is properly secured in the tray (an unsecured 100 lb pack in a cart that now corners lighter is its own mistake), and expect to re-learn the cart's braking feel on the first drives.</p>",
                "<p><b>6. Mixing chemistries or models 'temporarily'.</b> One old lead-acid left in the string, or a second lithium pack of a different model paralleled in later, unbalances everything: the odd unit charges and discharges on a different curve, ages fast, and drags the bank with it. A conversion is all one chemistry, one brand, one model - and if range anxiety is the worry, the honest fix is the next capacity step in the table, not a hybrid string.</p>",
                "<p><b>7. No plan for a cold garage.</b> Carts live in unheated sheds, and a LiFePO4 pack must not be <i>charged</i> below freezing (0°C / 32°F) - discharging in the cold is fine, charging plates lithium and permanently costs capacity. If your cart charges outdoors through a northern winter, low-temperature charge protection on the pack's BMS is not a premium feature, it is the feature - verify it on the product page of any row below, or make 'charge it in the warm' a hard household rule. If the cart sits for the season, the <a href=\"/golf-cart-lithium-winter-storage/\">lithium golf cart winter storage</a> guide covers charge level, the charger question and the parasitic drain that flattens packs while you are away.</p>",
            ]),
            ("The pre-flight checklist (run it before you pay)", [
                "<table><thead><tr><th>Check</th><th>Pass looks like</th></tr></thead><tbody>"
                "<tr><td>Charger</td><td>LiFePO4 profile, 58.4V cap, equalization off or absent - bought or verified, not assumed</td></tr>"
                "<tr><td>Discharge rating</td><td>Pack (or paralleled GC2 set) continuous rating covers the most your controller draws from the battery, hills included</td></tr>"
                "<tr><td>Cart electronics</td><td>Your model's onboard-computer / charging path checked for a lithium path or bypass</td></tr>"
                "<tr><td>Cables & protection</td><td>Clean lugs, correct gauge, main fuse/breaker fitted, pack physically secured</td></tr>"
                "<tr><td>One chemistry</td><td>All lead-acid out; bank is a single brand and model</td></tr>"
                "<tr><td>Cold plan</td><td>Low-temp charge protection verified, or charging happens somewhere above freezing</td></tr>"
                "</tbody></table>",
                "<p>Run those six and the remaining decision is the pleasant one: which row of the table. The <a href=\"/golf-cart-batteries/\">48V LiFePO4 golf cart batteries</a> page carries the same packs with the full buying notes and a <a href=\"/golf-cart-batteries/#will-it-fit-a-club-car-ezgo-or-yamaha\">Club Car, EZGO and Yamaha fit table</a>, and the <a href=\"/eco-worthy-vs-litime-48v/\">Eco-Worthy vs LiTime 48V comparison</a> covers the two brands that dominate this catalog if your cart build grows into a storage build.</p>",
            ]),
        ],
        "faqs": [
            ("What is the most common golf cart lithium conversion mistake?",
             "Keeping the lead-acid charger. Its finishing and equalization voltages exceed what a 51.2V LiFePO4 pack accepts (58.4V cap), so the pack's BMS disconnects mid-charge, repeatedly. A LiFePO4-profile 58.4V charger - or an old charger verifiably set to one - is part of the conversion cost."),
            ("How big a lithium battery does a 48V golf cart need?",
             "Most conversions land on a single 100Ah-class pack (5.12kWh) - the cheapest of them in the live table is the {cheap_title} at {cheap_price}. Smaller GC2-format packs have lower limits: LiTime gives its 30Ah ones 60A or 80A continuous, and separately 2,000W or 3,000W in a cart (about 39A or 59A at 51.2V). One pack or a parallel set has to meet both limits. If a page seems to contradict itself, ask LiTime before you size it. A cart with a higher sustained draw from the battery needs one pack with a higher continuous rating, or several GC2 packs of one model in parallel. Whatever the capacity, the pack's continuous discharge rating must cover the most the controller can draw from the battery; capacity alone does not make a pack suitable."),
            ("Can I mix one lithium battery with my remaining lead-acid batteries?",
             "No. The two chemistries charge and discharge on different curves and at different voltages per unit, so a mixed string unbalances immediately: the lithium unit is overworked, the lead-acid units are undercharged, and both age fast. Convert the whole string at once."),
        ],
        "related": ["golf-cart-batteries", "golf-cart-battery-cost", "how-to-charge-48v-lifepo4-battery", "eco-worthy-vs-litime-48v"],
    },
    {
        "slug": "48v-vs-12v-for-solar",
        "updated": "2026-12-29",
        "title": "48V vs 12V for Solar: Current, Cable Loss and Inverter Classes Decide It",
        "desc": "For solar, voltage is a current decision: the same 3,000W load draws about 234A at 12.8V and 59A at 51.2V, before losses. The cable-loss math, the size thresholds, and live 48V prices - refreshed {date}.",
        "h1": "48V vs 12V for Solar: The Same Watts, a Quarter of the Current",
        "blurb": "12V wins small and mobile; 48V wins everything stationary above ~2kW. The current table and loss math that draw the line.",
        "lede": "This is not a chemistry fight - both sides are the same LiFePO4 cells. It is a <b>current</b> fight. Power is volts × amps, so moving a given load at 48V instead of 12V needs <b>one quarter of the amps</b>, and cable losses fall with the <i>square</i> of current. That single fact sorts the solar world: 12V serves small, mobile, low-power systems well, and 48V takes over as soon as an inverter passes roughly <b>2kW</b> or a bank passes roughly <b>5kWh</b>. Below: the current table, then what it costs today to reach the same storage target at each voltage.",
        "filter": "picks:48v-vs-12v-for-solar",
        "stats": False,
        "table_heading": "48V batteries sold for solar, the cheapest from each maker",
        "sections": [
            ("The current table (memorize this, not the marketing)", [
                "<table><thead><tr><th>Inverter / load</th><th>Draw at 12.8V</th><th>Draw at 51.2V</th><th>What that means for cable</th></tr></thead><tbody>"
                "<tr><td>1,000W</td><td>~78A</td><td>~20A</td><td>Both easy; 12V still in ordinary cable sizes</td></tr>"
                "<tr><td>2,000W</td><td>~156A</td><td>~39A</td><td>12V needs heavy, short, expensive runs; 48V is routine</td></tr>"
                "<tr><td>3,000W</td><td>~234A</td><td>~59A</td><td>12V is specialist territory; 48V still unremarkable</td></tr>"
                "<tr><td>5,000W</td><td>~391A</td><td>~98A</td><td>Effectively 48V-only for a sane install</td></tr>"
                "</tbody></table>",
                "<p>Draws are watts ÷ nominal pack voltage, before inverter inefficiency - real draws run roughly 10% higher, which only widens the gap. Cable loss is I²R: at four times the current, the <i>same</i> cable wastes sixteen times the power as heat, and the voltage drop (four times larger in volts, on a system voltage four times smaller) is sixteen times worse in percentage terms. You can buy your way out at 12V with very thick, very short copper - past 2kW you are mostly paying to postpone the conclusion.</p>",
            ]),
            ("Where 12V genuinely wins", [
                "<ul><li><b>Vehicles and boats:</b> the alternator, starter, lights and most accessories already speak 12V. A van or RV house bank at 12V charges from the engine through a DC-DC charger and runs native 12V loads with no conversion - the whole reason our sister site's <a href=\"https://12vlifepo4battery.com/van-life-battery-sizing/\">van-life sizing guide</a> stays at 12V.</li><li><b>Small solar:</b> a cabin or shed system under ~1kW of inverter and a battery or two has no current problem to solve, and 12V gear is the cheapest and most available in the category.</li><li><b>One-battery simplicity:</b> a single drop-in 12V pack plus a small inverter is an afternoon install; a 48V system is an inverter-charger, a bank plan and a wiring standard.</li></ul>",
                "<p>The 12V catalog is also deeper and its small packs are cheaper in absolute dollars - compare it live on <a href=\"https://12vlifepo4battery.com/\">12vlifepo4battery.com</a>, ranked by the same $/Wh method. What 12V cannot do is repeal the current table above. Not sure which side of the line your loads fall on? The <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">LiFePO4 runtime and sizing calculator</a> sizes the same load list at 12V, 24V and 48V.</p>",
            ]),
            ("Where 48V takes over - and the trap in between", [
                "<ul><li><b>Whole-home and off-grid solar:</b> hybrid inverter-chargers in the 3–12kW class are 48V machines, rack modules with closed-loop BMS communication are a 48V format, and banks of 10–40kWh wire in parallel without heroic copper. This site's <a href=\"/solar-storage-batteries/\">solar storage table</a> and <a href=\"/off-grid-48v-battery-bank/\">off-grid bank guide</a> are this world.</li><li><b>The in-between trap is 24V thinking applied at 48V scale:</b> builders sometimes series two or four 12V packs to reach a higher voltage instead of buying native 48V units. Series strings of drop-ins carry per-pack BMS limits and balancing headaches detailed in the <a href=\"/48v-lifepo4-series-parallel-guide/\">series-parallel guide</a> - if the system is 48V, buy 48V batteries.</li><li><b>Expansion economics:</b> at 48V the next 5.12kWh is one rack module on a busbar. At 12V, banks past ~5kWh mean paralleling many packs, each with its own BMS and leads, and current-sharing gets fussier with every addition.</li></ul>",
                "<table><thead><tr><th>Your system</th><th>Verdict</th></tr></thead><tbody>"
                "<tr><td>Van, RV, boat, &lt;1kW inverter</td><td>12V - native loads, alternator charging, deepest small-pack catalog</td></tr>"
                "<tr><td>Cabin / shed solar, 1–2kW, 1–2 batteries</td><td>Either - decide by whether it will ever grow; growth argues 48V now</td></tr>"
                "<tr><td>Home backup or off-grid, 3kW+, 10kWh+</td><td>48V - current, inverter class and rack format all point the same way</td></tr>"
                "</tbody></table>",
            ]),
        ],
        "faqs": [
            ("Is 48V better than 12V for solar?",
             "For stationary systems above roughly 2kW of inverter or 5kWh of storage, yes - a quarter of the current, a sixteenth of the cable loss on the same copper, and access to the mainstream hybrid inverter-chargers and rack modules. Below that, or in a vehicle, 12V's native loads, alternator charging and deeper small-pack catalog make it the practical choice."),
            ("Can I series four 12V batteries to make a 48V solar bank?",
             "Some 12V models permit 4-in-series use and some prohibit it - the model's stated series limit decides, and each pack's BMS must be rated for the full string voltage. Even when permitted, a series string balances worse and fails less gracefully than native 48V units, which is why this site prices native 48V batteries for 48V systems."),
            ("Does 48V save money, or just cable?",
             "Mostly the wiring. Large 12V batteries can cost less per kWh than 48V ones, and the table on this page shows which is cheaper today at each size. What 48V cuts is the current, so you buy thinner cable, smaller fuses and one charge controller where a 12V system may need several. The bigger the inverter, the more that matters."),
        ],
        "related": ["solar-storage-batteries", "off-grid-48v-battery-bank", "48v-lifepo4-series-parallel-guide"],
    },
],
"12vlifepo4battery.com": [
    {
        "slug": "100ah-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "100Ah LiFePO4 Battery: 12V, 24V and 48V Compared by $/Wh",
        "desc": "A 100Ah LiFePO4 battery is three different products depending on voltage - 1,280Wh, 2,560Wh or 5,120Wh. Live 12V prices ranked by $/Wh, refreshed {date}.",
        "h1": "100Ah LiFePO4 Batteries: Voltage Changes Everything",
        "blurb": "The voltage-free phrase, decoded: what 100Ah means at 12V, 24V and 48V - and the live 12V table.",
        "lede": "Search for a '100Ah LiFePO4 battery' and every top result is a 12V product - because at 100Ah, voltage is the whole story. A 12V 100Ah battery stores <b>1,280Wh</b>; a 48V 100Ah stores <b>5,120Wh</b>, four times the energy behind the same '100Ah' label. This page compares all three voltages honestly, then ranks the 12V models - the ones most buyers actually want - by live $/Wh: {n} models, from <b>${minppw}/Wh</b>.",
        "filter": "ah90_115",
        "table_heading": "12V 100Ah LiFePO4 batteries, ranked by $/Wh",
        "sections": [
            ("Same 100Ah, three different batteries", [
                "<table><thead><tr><th>Voltage</th><th>Energy at 100Ah</th><th>Typical job</th><th>Where it lives</th></tr></thead><tbody>"
                "<tr><td>12V (12.8V nominal)</td><td>1,280Wh</td><td>RVs, boats, trolling motors, small solar</td><td>This page's table</td></tr>"
                "<tr><td>24V (25.6V nominal)</td><td>2,560Wh</td><td>Large trolling motors, trucks, mid-size off-grid</td><td>Thinner market - fewer makers, less price competition</td></tr>"
                "<tr><td>48V (51.2V nominal)</td><td>5,120Wh</td><td>Home storage, golf carts, server racks</td><td><a href=\"https://48vlifepo4battery.com/48v-100ah-lifepo4-battery/\">48V 100Ah table</a> on our sister site</td></tr>"
                "</tbody></table>",
                "<p>Amp-hours measure charge, not energy. Comparing a 12V 100Ah at $200 against a 48V 100Ah at $900 by sticker - or by 'cost per Ah' - gets the answer backwards: the 48V battery holds 4× the energy. The only fair cross-voltage unit is $/Wh, which is how every table here is sorted.</p>",
            ]),
            ("Buying the 12V version: the three checks that matter", [
                "<ul><li><b>Group size:</b> Group 24 and Group 31 are the common cases; measure your battery box before ordering - a 100Ah label says nothing about dimensions.</li><li><b>Low-temperature protection:</b> a BMS that blocks charging below freezing is essential for RV, marine and ice-season use; not every budget 100Ah has it.</li><li><b>Series rating:</b> if you might wire two for 24V later, the model must be series-rated (many are 4S-capable; some budget packs are parallel-only).</li></ul>",
                "<p>The 12V comparison table includes nearby capacities. Use the Wh column to compare nominal energy and $/Wh to compare the cost of that energy. A 100Ah battery rated at 12.8V has 1,280Wh of nominal energy. The dedicated <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah page</a> goes deeper on this class; the <a href=\"/how-to-choose/\">buying guide</a> covers the rest of the checklist. Within the 12V class, the two brands that set the price floor are compared in <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime</a>.</p>",
            ]),
        ],
        "faqs": [
            ("How many watt-hours is a 100Ah LiFePO4 battery?",
             "It depends on voltage: 12V × 100Ah = 1,280Wh (at 12.8V nominal), 24V = 2,560Wh, 48V = 5,120Wh. Always convert to watt-hours before comparing prices across voltages."),
            ("How long will a 12V 100Ah LiFePO4 battery run a fridge?",
             "A modern fridge draws roughly 1–1.5kWh per day. A 12V 100Ah battery holds 1,280Wh, of which about 1,090Wh is usable through an inverter - so expect most of a day to a full day for the fridge alone, longer for efficient 12V compressor fridges that skip the inverter."),
            ("Is a 100Ah LiFePO4 better than two 50Ah?",
             "Usually, on price: one 100Ah pack has one BMS and one case, so its $/Wh is typically lower, and wiring is simpler. Two smaller packs give redundancy and fit split battery boxes. The table's $/Wh column settles the price side for the models tracked here."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-200ah-lifepo4-battery", "how-to-choose"],
    },
    {
        "slug": "litime-vs-renogy-12v-100ah",
        "updated": "2026-12-28",
        "title": "LiTime vs Renogy 12V 100Ah: Live Prices, Lineup Depth, $/Wh",
        "desc": "The two deepest 12V catalogs head to head in the 100Ah class - live $/Wh, cheapest models and lineup depth from maker-store prices, refreshed {date}.",
        "h1": "LiTime vs Renogy: The 12V 100Ah Price Fight, Live",
        "blurb": "The two brands with the most 100Ah models, settled with live prices, not review scores.",
        "lede": "In the 12V 100Ah class, LiTime and Renogy are the two catalogs with real depth - <b>{litime_n} LiTime models and {renogy_n} Renogy models</b> are tracked in the table below. The live numbers frame the rivalry: LiTime's cheapest 100Ah-class model in stock is <b>{litime_min_price} (${litime_min_ppw}/Wh)</b>; Renogy's is <b>{renogy_min_price} (${renogy_min_ppw}/Wh)</b>. Everything else is positioning - here is what the positioning is worth.",
        "filter": "brand:LiTime+Renogy@ah90_115",
        "table_heading": "LiTime and Renogy 12V 100Ah-class batteries, ranked by $/Wh",
        "sections": [
            ("Two different bets on the same battery", [
                "<p><b>LiTime's bet is range.</b> Its 100Ah line runs from bare-bones packs through Bluetooth, low-temperature and self-heating versions, so there's a LiTime at nearly every feature level. Its lowest-priced models sell out at times, so check which rows are in stock before you call it the cheaper brand.</p>",
                "<p><b>Renogy's bet is the system around the battery.</b> Renogy sells panels, charge controllers, inverters and monitoring as one ecosystem, and its Pro and smart lines add self-heating and app monitoring, and its retail presence (including marketplace storefronts) is broader. Buyers already inside the Renogy ecosystem get one support door and matched components.</p>",
            ]),
            ("Reading the table like a buyer", [
                "<ul><li><b>Same energy, every row:</b> all models here are ~1,280Wh, so $/Wh is a pure price comparison - no capacity excuses.</li><li><b>Feature tiers explain the spread:</b> within each brand, the jump from the cheapest row buys Bluetooth, low-temp protection or self-heating. Decide which features you need before comparing stickers across brands.</li><li><b>Depth is a tiebreaker:</b> {litime_n} vs {renogy_n} tracked models means both brands will have a variant that fits your box and your charger; neither leaves you stranded on sizing.</li></ul>",
                "<p>For the full class - including the budget brands undercutting both - see the complete <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah table</a>. If you're down to these two brands, the two cheapest rows of each brand in the table above are the honest shortlist. Eco-Worthy is the other value brand in this class - its fight with LiTime is the <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime comparison</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Is LiTime or Renogy cheaper for 12V 100Ah?",
             "On live maker-store prices, LiTime's cheapest 100Ah-class model in stock is {litime_min_price} (${litime_min_ppw}/Wh) against Renogy's {renogy_min_price} (${renogy_min_ppw}/Wh). The lead changes with sales and stock, so go by the table and not by reputation."),
            ("Are LiTime and Renogy batteries the same capacity?",
             "In this class, yes: both brands' 100Ah models store 1,280Wh (12.8V × 100Ah). Differences are BMS features (Bluetooth, low-temperature protection, self-heating), case size, warranty terms and price - not energy."),
            ("Can I mix LiTime and Renogy batteries in one bank?",
             "Manufacturers advise against mixing brands, models or ages in a series/parallel bank - BMS behaviors differ and the weakest unit limits the string. Pick one brand per bank; the price difference is rarely worth the imbalance risk."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "100ah-lifepo4-battery", "12v-200ah-lifepo4-battery"],
    },
    {
        "slug": "12v-lifepo4-battery-for-solar",
        "updated": "2026-12-08",
        "title": "12V LiFePO4 Batteries for Solar: Panel-to-Battery Sizing, Live Prices",
        "desc": "Which 12V LiFePO4 batteries makers sell for solar, how much panel a 100Ah battery can absorb, and live $/Wh prices - refreshed {date}.",
        "h1": "12V LiFePO4 for Solar: Sized Right, Priced by $/Wh",
        "blurb": "Solar-marketed 12V packs, the panel-to-battery ratios that keep them full, ranked live.",
        "lede": "A solar battery's job is different from an RV battery's: it cycles daily, sits at partial charge, and must drink everything the panels make by mid-afternoon. The {n} models below are the 12V LiFePO4 batteries makers position for solar and off-grid use, ranked by $/Wh from <b>${minppw}</b>. The sizing ratios come first, because the wrong ratio wastes panels or starves the bank.",
        "filter": "solar_kw",
        "table_heading": "12V LiFePO4 batteries sold for solar, ranked by $/Wh",
        "sections": [
            ("Panel-to-battery ratios that work", [
                "<table><thead><tr><th>Battery</th><th>Energy</th><th>Sensible panel range</th><th>Full charge from empty*</th></tr></thead><tbody>"
                "<tr><td>12V 100Ah</td><td>1,280Wh</td><td>200–400W</td><td>~4–5 sun-hours at 300W</td></tr>"
                "<tr><td>12V 200Ah</td><td>2,560Wh</td><td>400–800W</td><td>~4–5 sun-hours at 600W</td></tr>"
                "<tr><td>12V 314Ah</td><td>4,019Wh</td><td>600–1,200W</td><td>~4–5 sun-hours at 900W</td></tr>"
                "</tbody></table>",
                "<p>*After controller losses, on a clear day, with the battery as the only load. Undersize the panels and a big bank never fills (a LiFePO4 tolerates that, but you paid for capacity you can't fill); oversize them and a small bank is full by 10am while harvest is thrown away. Daily cycling is also where LiFePO4's cycle life pays: at one cycle a day, a 4,000-cycle rating is a decade of service - the arithmetic is priced against lead-acid in the <a href=\"/lifepo4-vs-lead-acid-cost/\">cost-per-delivered-kWh comparison</a>. Multi-pack banks behind those panels follow the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide's</a> matching rules, and the load most solar banks are sized around is the fridge, whose <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">runtime guide</a> works the duty-cycle math.</p>",
            ]),
            ("Solar-specific checks", [
                "<ul><li><b>Charge controller profile:</b> your MPPT must have a lithium/LiFePO4 profile (14.2–14.6V absorption, no equalization). A lead-acid-only controller undercharges and can damage the BMS over time.</li><li><b>Low-temp protection:</b> an unheated shed or cabin install needs a BMS that blocks sub-freezing charging - solar charges whenever the sun shines, including at -5°F.</li><li><b>Idle draw:</b> a battery that sits in a cabin system all winter should have a true off state or very low self-discharge; LiFePO4's ~1–3%/month is one of its quiet advantages over lead-acid.</li></ul>",
                "<p>For loads-first sizing (what the bank must run, not what the panels make), the <a href=\"/how-to-choose/\">12V buying guide</a> starts from watt-hours of demand; the <a href=\"/rv-batteries/\">RV page</a> covers the same batteries in a vehicle context. The same packs power winter ice houses and sonar - the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a> works that cold-weather day math - and the off-grid cabin's overnight load is often a CPAP, whose <a href=\"/12v-battery-for-cpap/\">nights-per-charge math</a> is worked separately. In a vehicle, the <a href=\"/van-life-battery-sizing/\">van-life sizing guide</a> sizes the roof array alongside the tank, and the two value catalogs that dominate the table below are compared head to head in <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime</a>.</p>",
            ]),
        ],
        "faqs": [
            ("How many solar panels do I need for a 12V 100Ah LiFePO4 battery?",
             "Roughly 200–400W of panel. At 300W and 4–5 good sun-hours, you harvest about 1.2–1.5kWh on a clear day - enough to refill a 1,280Wh battery from empty while covering light daytime loads. More panel helps in winter and cloudy climates."),
            ("Can a 12V LiFePO4 battery sit at partial charge?",
             "Yes - unlike lead-acid, LiFePO4 is comfortable at partial state of charge and does not sulfate. Storing it around 50–80% and cycling daily is normal solar service; avoid only the extremes of sitting at 100% for months in high heat."),
            ("Do I need a special charge controller for LiFePO4 solar?",
             "You need one with a LiFePO4/lithium profile: 14.2–14.6V absorption, no equalization stage, and ideally a low-temperature charge cutoff paired with the battery's own BMS protection. Most modern MPPT controllers include the profile."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-314ah-lifepo4-battery", "how-to-choose"],
    },
    {
        "slug": "how-long-will-12v-100ah-run-a-fridge",
        "updated": "2026-12-08",
        "title": "How Long Will a 12V 100Ah Battery Run a Fridge? The Honest Math",
        "desc": "Runtime depends on the fridge, not the battery: duty-cycle math for home fridges, 12V compressor fridges and mini fridges on 1,280Wh - plus the batteries, priced live.",
        "h1": "How Long a 12V 100Ah Battery Runs a Fridge (It's the Fridge's Fault)",
        "blurb": "One battery, three fridges, three very different answers - the duty-cycle math, done openly.",
        "lede": "The battery is the constant - <b>1,280Wh</b>, of which about <b>925Wh reaches a home fridge</b> after the usable fraction and inverter losses in the single method below. The fridge is the variable: a modern full-size fridge eats 1.0–1.5kWh a day (answer: <b>most of a day</b>), while a 12V compressor fridge sips 0.35–0.6kWh a day (answer: <b>2–3 days</b>). The tables below show the arithmetic for each fridge class, and the live table under them prices the batteries.",
        "filter": "ah90_115",
        "table_heading": "The 12V 100Ah batteries this math runs on",
        "sections": [
            ("Runtime by fridge class", [
                "<table><thead><tr><th>Fridge</th><th>Daily energy</th><th>Runtime on 1 × 100Ah</th><th>Runtime on 2 × 100Ah</th></tr></thead><tbody>"
                "<tr><td>12V compressor fridge/freezer (35–55L)</td><td>0.35–0.6kWh</td><td>~2–3 days (no inverter)</td><td>~4–6.5 days</td></tr>"
                "<tr><td>Modern full-size home fridge</td><td>1.0–1.5kWh</td><td>~16–23 hrs</td><td>~1.3–2 days</td></tr>"
                "<tr><td>Older / garage fridge</td><td>1.5–2.5kWh</td><td>~9–15 hrs</td><td>~1–1.3 days</td></tr>"
                "<tr><td>Mini fridge</td><td>0.7–1.0kWh</td><td>~1–1.4 days</td><td>~2–3 days</td></tr>"
                "</tbody></table>",
                "<p>Daily-energy figures are typical consumption ranges, not measurements of your fridge - the next section shows how to get your number. Home-fridge runtimes assume a pure-sine inverter at ~85% efficiency and a battery used to ~90% depth, which LiFePO4 tolerates daily. The usable-capacity gap behind those runtimes is also what decides the <a href=\"/lifepo4-vs-lead-acid-cost/\">LiFePO4 vs lead-acid cost comparison</a>: lead-acid's 50% rule halves the same nameplate before the duty cycle even starts.</p>",
            ]),
            ("One method, applied to every row (the usable-Wh table)", [
                "<p><b>The method, stated once and applied to every row:</b> usable energy = nameplate 1,280Wh × one usable fraction of <b>85%</b> = <b>1,088Wh usable</b>. Loads fed through an AC inverter lose a further 15% (85% inverter efficiency), so a home fridge is fed from <b>925Wh delivered</b>; a 12V compressor fridge runs on DC and keeps the full 1,088Wh. Runtime = delivered Wh ÷ (compressor draw × duty cycle), and each row names its duty cycle at a stated ambient temperature. No other publisher's runtime figures are used - every row below is this method and nothing else.</p>",
                "<table><thead><tr><th>Fridge</th><th>Compressor draw</th><th>Duty cycle (at stated ambient)</th><th>Average draw</th><th>Delivered energy</th><th>Runtime on 1 × 100Ah</th></tr></thead><tbody>"
                "<tr><td>12V compressor fridge/freezer (35–55L)</td><td>45W</td><td>40% at 21°C / 70°F ambient</td><td>18W</td><td>1,088Wh (DC, no inverter)</td><td>~60 hrs (~2.5 days)</td></tr>"
                "<tr><td>12V compressor fridge/freezer, hot day</td><td>45W</td><td>65% at 32°C / 90°F ambient</td><td>29W</td><td>1,088Wh (DC, no inverter)</td><td>~37 hrs (~1.6 days)</td></tr>"
                "<tr><td>Modern full-size home fridge</td><td>150W</td><td>35% at 21°C / 70°F ambient</td><td>53W</td><td>925Wh (through inverter)</td><td>~17.5 hrs</td></tr>"
                "<tr><td>Modern full-size home fridge, hot garage</td><td>150W</td><td>60% at 35°C / 95°F ambient</td><td>90W</td><td>925Wh (through inverter)</td><td>~10.3 hrs</td></tr>"
                "<tr><td>Older / garage fridge</td><td>200W</td><td>50% at 21°C / 70°F ambient</td><td>100W</td><td>925Wh (through inverter)</td><td>~9.3 hrs</td></tr>"
                "<tr><td>Mini fridge</td><td>90W</td><td>40% at 21°C / 70°F ambient</td><td>36W</td><td>925Wh (through inverter)</td><td>~25.7 hrs (~1.1 days)</td></tr>"
                "</tbody></table>",
                "<p>Read the two home-fridge rows together: the battery does not change, the room does - moving the same fridge from a 21°C kitchen to a 35°C garage cuts its runtime by roughly 40%, because the duty cycle, not the draw, is what heat changes. The same single method sizes the <a href=\"/12v-battery-for-cpap/\">CPAP runtime table</a>: one usable fraction, one conversion loss, assumptions named per row.</p>",
            ]),
            ("Why the nameplate watts lie (duty cycle)", [
                "<p>A fridge rated '150W' does not draw 150W all day - its compressor cycles, typically running 30–50% of the time in a cool room and 60%+ in a hot garage. Runtime math must use <b>average</b> watts: nameplate × duty cycle. 150W × 40% = 60W average = 1.44kWh/day, which is why the home-fridge row above lands where it does. The reliable way to know yours: a plug-in energy meter (Kill A Watt style) over 48 hours gives you the exact kWh/day - a $20 measurement that replaces every estimate on this page. Enter that average into the <a href=\"/battery-runtime-calculator/\">battery runtime calculator</a> and it returns the hours on a 100Ah, 200Ah or 314Ah pack with the same 85% and inverter figures. The checks that apply to the battery itself - group size, low-temperature protection, series rating - are the <a href=\"/how-to-choose/\">buying guide's</a> checklist.</p>",
                "<p>Two levers extend runtime more than any battery upgrade: keep the fridge out of the heat (duty cycle falls), and skip the inverter where you can - a 12V compressor fridge runs straight off the battery, which is why its row laps the field. If the goal is multi-day fridge backup, the <a href=\"/12v-200ah-lifepo4-battery/\">200Ah class</a> doubles every number in the table at a lower $/Wh. The same duty-cycle math sizes this site's other two runtime questions: a <a href=\"/12v-battery-for-cpap/\">CPAP's nights per charge</a> are set by its heaters the way a fridge's hours are set by its compressor, and a <a href=\"/van-life-battery-sizing/\">van's battery audit</a> starts from this same fridge row.</p>",
            ]),
        ],
        "faqs": [
            ("How long will a 100Ah LiFePO4 run a 12V fridge?",
             "A 12V compressor fridge uses about 0.35–0.6kWh per day, and a 100Ah LiFePO4 delivers 1,088Wh of usable DC energy on this page's stated method (1,280Wh × 85%) without inverter losses - so roughly 2 to 3 days, depending on ambient temperature and how often the lid opens."),
            ("Will a 12V 100Ah battery run a full-size fridge overnight?",
             "Yes, with margin: overnight (8–10 hours) a modern home fridge needs roughly 0.4–0.6kWh, and the battery delivers ~0.93kWh through an inverter on the method above. A full day is the realistic ceiling; two days needs a second battery or the 200Ah class."),
            ("Does the inverter waste a lot of battery?",
             "About 15%: conversion losses plus the inverter's own idle draw (10–25W just being on - up to 0.5kWh/day if left idling, which is why the runtime table assumes sensible use). A DC fridge avoids both penalties entirely."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "100ah-lifepo4-battery", "12v-200ah-lifepo4-battery"],
    },
    {
        "slug": "12v-lifepo4-charging-guide",
        "updated": "2026-12-08",
        "title": "12V LiFePO4 Charging Guide: 14.4V Profile, Charge Times, Cold Rules",
        "desc": "How to charge a 12V LiFePO4 battery correctly: 14.2–14.6V absorption, no float requirement, no equalization - plus charge-time math by charger size.",
        "h1": "Charging a 12V LiFePO4 Battery: The 14.4V Profile",
        "blurb": "The settings table, the charge-time table, and the two charger habits that shorten a lithium battery's life.",
        "lede": "Charge a 12V LiFePO4 at <b>14.2–14.6V absorption</b> (14.4V is the safe middle), with <b>no equalization and no required float</b> - that is the whole profile, and most charging damage comes from chargers that can't do it. Below: the settings, how long charging actually takes by charger size, and the cold-weather rule that matters more than both.",
        "filter": None,
        "sections": [
            ("The settings table", [
                "<table><thead><tr><th>Parameter</th><th>12V LiFePO4 (12.8V pack)</th><th>Notes</th></tr></thead><tbody>"
                "<tr><td>Absorption</td><td>14.2–14.6V</td><td>Short hold; the pack is ~full when current tapers at 14.4V</td></tr>"
                "<tr><td>Float</td><td>13.5V or off</td><td>Needed only for standby/backup duty</td></tr>"
                "<tr><td>Equalization</td><td><b>Never</b></td><td>Desulfation pulses are a lead-acid ritual lithium can't use</td></tr>"
                "<tr><td>Charge current</td><td>0.2–0.5C (20–50A per 100Ah)</td><td>Per the model's spec sheet</td></tr>"
                "<tr><td>Low-temp cutoff</td><td>No charging below 0°C / 32°F</td><td>BMS-enforced on packs with low-temp protection</td></tr>"
                "</tbody></table>",
            ]),
            ("What each maker actually specifies", [
                "<p>The generic profile above is the consensus starting point - but makers do not all publish the same numbers, and some publish surprisingly few. This table is built only from each maker's own product page, manual or charging guide, checked 2026-11-24. Where a maker does not state a figure, the cell says so instead of borrowing the consensus number.</p>",
                "<table><thead><tr><th>Maker (12V 100Ah class)</th><th>Bulk / absorption</th><th>Float</th><th>Low-temp charge cutoff</th></tr></thead><tbody>"
                "<tr><td><a href=\"/brand/litime/\">LiTime</a></td><td>14.4V ±0.2V (recommended range 14.2–14.6V)</td><td>Not stated for this model; maker's general manual: no permanent float, 13.4–13.6V if necessary</td><td>Charging cut off below 0°C / 32°F; resumes at 5°C / 41°F</td></tr>"
                "<tr><td><a href=\"/brand/renogy/\">Renogy</a></td><td>14.4V</td><td>Not stated by maker as a separate voltage</td><td>Charging prevented below 32°F / 0°C (charge range 32–131°F)</td></tr>"
                "<tr><td><a href=\"/brand/eco-worthy/\">Eco-Worthy</a></td><td>14.2–14.6V</td><td>14.6V per maker's charging guide - see note below</td><td>Charging cut off below −7°C ±5°C (19.4°F ±9°F) on the low-temp-protection model; resumes above 0°C / 32°F</td></tr>"
                "<tr><td><a href=\"/brand/sungoldpower/\">SunGoldPower</a></td><td>14.4–14.6V (stated as recommended charging voltage)</td><td>Not stated by maker</td><td>No cutoff stated; self-heating model - heating on below 33.8°F / 1°C, charge range −20°C to 45°C with heating</td></tr>"
                "<tr><td><a href=\"/brand/bluetti/\">BLUETTI</a> (B1210)</td><td>Not stated by maker</td><td>Not stated by maker</td><td>Stated charging range starts at 0°C / 32°F; self-heating activates below 0°C / 32°F with a charger connected</td></tr>"
                "</tbody></table>",
                "<p><b>Sources, checked 2026-11-24:</b> LiTime 12V 100Ah Group 24 Smart product page and LiTime user manual (litime.com); Renogy 12V 100Ah Core product page and Core Series user manual (renogy.com); Eco-Worthy 12V 100Ah product page and Eco-Worthy lithium charging guide (eco-worthy.com) - note: the guide prints its float and equalization figures in an order that appears transposed (float 14.6V, equalization 13.6–14.0V), so treat that float figure as the maker's printed wording, not as a recommendation to hold a pack at 14.6V; SunGoldPower 12/24V LiFePO4 user manual and specification sheet (sungoldpower.com); BLUETTI B1210 product page and B1210 User Manual V2.0 (bluettipower.com) - BLUETTI publishes an operating-voltage ceiling of 14.6V for the B1210 but does not label any figure a charging voltage, so none is claimed here.</p>",
                "<p><b>Resting voltage is not charging voltage.</b> The voltages in both tables are <i>charging</i> voltages - what a charger applies while current is flowing. A <i>resting</i> voltage is measured with the charger and loads disconnected, after the pack has sat long enough for its voltage to settle: a fully charged 12V LiFePO4 rests at about 13.3–13.4V, and it will never rest at 14.4V. Reading 13.3V on a disconnected, rested pack does not mean it needs more charge, and seeing 14.4V on the terminals while a charger is connected tells you the charger's setting, not the state of charge. Judge charge state from a rested reading (or a shunt/Bluetooth readout), and judge the charger from the charging tables.</p>",
            ]),
            ("Charge times (100Ah battery, from empty)", [
                "<table><thead><tr><th>Charger</th><th>Time to ~full</th><th>Typical source</th></tr></thead><tbody>"
                "<tr><td>10A</td><td>~10–11 hrs</td><td>Small bench charger, stock RV converter on lithium profile</td></tr>"
                "<tr><td>20A</td><td>~5–5.5 hrs</td><td>Mid-size LiFePO4 charger</td></tr>"
                "<tr><td>40A</td><td>~2.5–3 hrs</td><td>Fast charger / strong alternator DC-DC</td></tr>"
                "<tr><td>300W solar (real-world ~250W)</td><td>~5–6 sun-hours</td><td>One good panel day, nothing else drawing</td></tr>"
                "</tbody></table>",
                "<p>LiFePO4's flat voltage curve is why the times are nearly linear: unlike lead-acid, it accepts full current until ~90% charged, so a 20A charger really does halve the 10A time. It's also why voltage alone can't tell you the state of charge - a resting 13.3V and 13.1V can be 60% and 25%. Use a shunt monitor or a Bluetooth BMS readout, not a voltmeter guess (and if the two disagree, the <a href=\"/lifepo4-state-of-charge-wrong/\">state-of-charge guide</a> explains why). If that readout shows one cell racing ahead and the BMS stopping the charge early, the <a href=\"/lifepo4-cell-imbalance/\">cell imbalance guide</a> walks through balancing it. These times are per battery: a bank wired in series charges at the string's voltage, not 14.4V - the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a> covers bank wiring and string charging.</p>",
            ]),
            ("The cold rule, and the charger you already own", [
                "<p><b>Never charge below freezing without protection.</b> Charging a frozen LiFePO4 plates lithium metal onto the cells - permanent capacity loss, invisible until the battery fades early. If the battery will live anywhere that gets cold (RV, boat shed, ice season), low-temperature charge protection in the BMS is the feature that matters most; it is called out per-model in our <a href=\"/12v-100ah-lifepo4-battery/\">100Ah comparison</a>. The <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a> works the same rule from the other side - discharge cold, charge warm. What the cutoff does to your solar controller and converter, and how to store the pack over winter, is in the <a href=\"/lifepo4-cold-weather-charging/\">cold-weather charging guide</a>.</p>",
                "<p>Your existing lead-acid charger is fine <i>if</i> it has a lithium mode or its voltages land in the table above with equalization off. Many RV converters have a lithium switch on newer models; older ones charge to ~13.6–14.4V without equalizing and will fill a LiFePO4 to roughly 90% - usable, not ideal. When in doubt, the battery maker's listed profile wins over any generic advice, including this page.</p>",
            ]),
        ],
        "faqs": [
            ("What voltage fully charges a 12V LiFePO4 battery?",
             "14.2–14.6V at the charger (absorption), after which the pack rests at about 13.3–13.4V fully charged. The pack is 12.8V nominal - '12V' is the class name, not the charged voltage."),
            ("Can I leave a LiFePO4 battery on a float charger?",
             "A lithium-aware float at ~13.5V is fine for standby duty. What's harmful is a lead-acid maintainer that periodically pushes high-voltage desulfation pulses. For storage, the healthiest state is ~50–80% charge, charger disconnected."),
            ("Why does my LiFePO4 battery stop charging in winter?",
             "If it has low-temperature protection, the BMS is doing its job: it blocks charging below 0°C to prevent lithium plating. Warm the battery (use, sun, a heated space) and charging resumes. Models without the protection will accept the charge and quietly lose capacity."),
            ("What size charger do I need for a 12V 100Ah LiFePO4 battery?",
             "A 20A lithium-profile charger is the common sweet spot: it refills a 100Ah pack from empty in about 5 hours. A 10A charger takes roughly 10 hours (fine overnight), and 50A - the maximum charge rate most makers allow for a 100Ah pack (0.5C) - takes about 2 hours. Whatever the size, the charger must hold a 14.2–14.6V absorption profile with equalization off."),
        ],
        "related": ["rv-batteries", "12v-lifepo4-battery-for-solar", "how-to-choose"],
    },
    {
        "slug": "eco-worthy-vs-litime-12v",
        "updated": "2026-12-08",
        "title": "Eco-Worthy vs LiTime 12V LiFePO4: Depth vs the $/Wh Floor, Live Prices",
        "desc": "Eco-Worthy tracks {eco_worthy_n} 12V models; LiTime tracks {litime_n}. The head-to-head on live $/Wh, the two capacity classes they share, and what lineup depth is worth - refreshed {date}.",
        "h1": "Eco-Worthy vs LiTime 12V: A Short Catalog Against a Deep One",
        "blurb": "Four tracked Eco-Worthy models vs LiTime's deep 12V bench - where each brand actually wins on live $/Wh.",
        "lede": "This is not a fair fight in catalog size - and the table shows why that barely matters. We track <b>{eco_worthy_n} Eco-Worthy 12V models against {litime_n} LiTime models</b>, yet the cheapest stored energy on this page is Eco-Worthy's: the <b>{cheap_title}</b> at {cheap_price} (<b>${cheap_ppw}/Wh</b>). LiTime's depth buys choice - a size and a feature tier for nearly every job. Eco-Worthy's narrow line buys focus: it only shows up where it can price hard. The table below, ranked by $/Wh, is the evidence.",
        "filter": "brand:Eco-Worthy+LiTime",
        "table_heading": "Every tracked Eco-Worthy and LiTime 12V battery, ranked by $/Wh",
        "sections": [
            ("Four models vs forty-five: what depth actually buys", [
                "<p><b>Eco-Worthy's 12V line, as tracked here, is two bets:</b> a 100Ah pack (1,280Wh - the RV, marine and small-solar staple) and a 314Ah pack (4,019Wh - the big single-case value play), each in two case variants. That is the whole catalog: {eco_worthy_n} rows. If your job is one of those two sizes, Eco-Worthy is in the fight; if it isn't, the brand simply doesn't sell you a battery.</p>",
                "<p><b>LiTime's line is the opposite strategy:</b> {litime_n} tracked 12V rows spanning small fish-finder packs, a full 100Ah feature ladder (bare, Bluetooth, low-temperature and self-heating tiers), 200Ah and 300Ah-plus classes, and trolling-motor and RV specials. Depth means the exact tier you need exists - and that some of those tiers carry $/Wh figures a two-size catalog never has to defend. Read LiTime's rows by capacity class, not by brand average: its cheapest-per-Wh rows and its smallest packs sit at opposite ends of this table.</p>",
            ]),
            ("Where they actually meet: 100Ah and 314Ah", [
                "<table><thead><tr><th>Class</th><th>Who fields what</th><th>How to judge it</th></tr></thead><tbody>"
                "<tr><td>12V 100Ah (1,280Wh)</td><td>Eco-Worthy: two 100Ah variants. LiTime: the deepest ladder in the class</td><td>Compare row by row in the table - Bluetooth, low-temp protection and self-heating explain the spread</td></tr>"
                "<tr><td>12V 314Ah (4,019Wh)</td><td>Eco-Worthy's two variants are the two cheapest rows on this page; LiTime answers nearby with 300Ah and 320Ah packs</td><td>One case, one BMS, ~4kWh: the big single-case class is where Eco-Worthy's $/Wh bottoms out</td></tr>"
                "<tr><td>Everything else (12–460Ah)</td><td>LiTime only, in this catalog</td><td>Small packs cost far more per Wh by nature - price them against the job, not against the big packs</td></tr>"
                "</tbody></table>",
                "<p>The pattern generalizes: within a shared class, the two brands price within cents per watt-hour of each other, and the $/Wh sort - not the badge - picks the row. Across classes there is no contest to judge: a 12Ah fish-finder pack and a 314Ah bank battery are different tools, and the table keeps them honest by pricing the energy in each.</p>",
                "<p>Shortlisting? Start from the class pages - <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah</a> or <a href=\"/12v-314ah-lifepo4-battery/\">12V 314Ah</a> - where these two brands also face Renogy and SunGoldPower, then come back here for the brand-level picture. The earlier <a href=\"/litime-vs-renogy-12v-100ah/\">LiTime vs Renogy 100Ah comparison</a> covers LiTime's other big rivalry.</p>",
            ]),
        ],
        "faqs": [
            ("Is Eco-Worthy or LiTime cheaper for 12V LiFePO4?",
             "On live prices, the cheapest stored energy in this head-to-head is the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh) - an Eco-Worthy 314Ah model. In the shared 100Ah class the brands price closely and the lead changes with maker sales, which is why the table above refreshes several times a day instead of declaring a permanent winner."),
            ("Why does LiTime have so many more 12V models than Eco-Worthy?",
             "Different strategies: LiTime builds a variant for every feature tier and niche (Bluetooth, low-temperature, self-heating, trolling, small packs), while Eco-Worthy's tracked 12V catalog concentrates on 100Ah and 314Ah. Depth helps when you need a specific feature or size; it does not by itself lower the $/Wh of the classes both brands sell."),
            ("Can I mix Eco-Worthy and LiTime batteries in one 12V bank?",
             "Makers advise against mixing brands, models or ages in a series/parallel bank - BMS behavior and internal resistance differ, and the weakest unit limits the string. Pick one brand per bank; the table prices that commitment class by class."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-314ah-lifepo4-battery", "litime-vs-renogy-12v-100ah"],
    },
    {
        "slug": "12v-lifepo4-series-parallel-guide",
        "updated": "2026-12-08",
        "title": "12V LiFePO4 in Series & Parallel: The 4-in-Series Ceiling, Wiring, Matching Rules",
        "desc": "How series and parallel wiring actually work for 12V LiFePO4: series adds volts (four 12V packs = a 48V system), parallel adds amp-hours, the 4-in-series ceiling most models carry, and the matching rules that keep a bank balanced.",
        "h1": "12V LiFePO4 in Series and Parallel: Volts Up or Amp-Hours Up",
        "blurb": "Series raises voltage, parallel raises capacity: the configuration table, the 4S ceiling, and the matching rules to check before you wire a bank.",
        "lede": "Most 12V LiFePO4 batteries can be wired in series, in parallel, or both - and the two moves do opposite jobs. <b>Series adds voltage</b>: two packs in series are a 24V battery, four are a 48V battery, and the amp-hours do not change. <b>Parallel adds amp-hours</b> at the same 12V. The catch is that the permission slip lives in each model's spec sheet, not in the chemistry: many models cap at <b>4 in series</b>, some budget packs are parallel-only, and every bank must be one brand, one model, one age. The wiring math and the rules are below; the batteries themselves are ranked by $/Wh on the <a href=\"/\">12V table</a> - {n} models tracked, with the cheapest stored energy currently at <b>${minppw}/Wh</b>.",
        "filter": None,
        "sections": [
            ("What each wiring actually builds (100Ah packs)", [
                "<table><thead><tr><th>Configuration</th><th>Voltage</th><th>Capacity</th><th>Energy</th><th>Typical job</th></tr></thead><tbody>"
                "<tr><td>1 battery</td><td>12.8V</td><td>100Ah</td><td>1,280Wh</td><td>RV, boat or small solar, as-is</td></tr>"
                "<tr><td>2 in parallel (2P)</td><td>12.8V</td><td>200Ah</td><td>2,560Wh</td><td>A bigger 12V bank - every charger and appliance you own still works</td></tr>"
                "<tr><td>2 in series (2S)</td><td>25.6V</td><td>100Ah</td><td>2,560Wh</td><td>24V trolling motors and inverter systems</td></tr>"
                "<tr><td>4 in series (4S)</td><td>51.2V</td><td>100Ah</td><td>5,120Wh</td><td>A 48V system assembled from 12V packs</td></tr>"
                "<tr><td>2S2P (4 batteries)</td><td>25.6V</td><td>200Ah</td><td>5,120Wh</td><td>A 24V bank with doubled runtime</td></tr>"
                "<tr><td>4S4P (16 batteries)</td><td>51.2V</td><td>400Ah</td><td>20,480Wh</td><td>The commonly published ceiling - a home-scale bank built entirely from 12V units</td></tr>"
                "</tbody></table>",
                "<p>Read the 2S and 2P rows together: identical energy, different shape. Series is how you reach a higher-voltage system (which moves the same power at lower current - thinner cable, less heat, and access to the efficient 24V/48V inverter class). Parallel is how you grow a 12V system without replacing a single charger, alternator or appliance. Pick the shape your loads need first; the battery count follows. The most common parallel build on this site is the van bank - the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a> lands on a paralleled second pack at its top end.</p>",
            ]),
            ("The limits: 4 in series is common, guaranteed is not", [
                "<p>There is no chemistry-wide wiring limit - there is a per-model one, set by the BMS. Series is the demanding direction: in a 4S string each battery's BMS sits at a different point in a 51.2V circuit, and the pack must be built and rated for it. That is why the published ceilings cluster where they do - <b>up to 4 in series is the common rating</b> among models that allow series at all, parallel allowances are usually equal or larger, and a meaningful minority of budget packs are <b>parallel-only</b>. A model whose spec sheet is silent on series has answered the question: do not series-wire it.</p>",
                "<ul><li><b>Same brand, model, capacity and age</b> - all four, in both directions. The bank behaves like its weakest unit, and mixed units make that unit weaker.</li><li><b>Buy the bank at once where you can.</b> A second purchase a year later is a different production batch; if you must expand, do it early and re-check voltages before connecting (next section).</li><li><b>The charger follows the string, not the battery.</b> A 2S bank charges at ~29.2V and a 4S bank at 58.4V - your 12V charger cannot charge a series string as a unit, and the inverter/charger must be a model for the target voltage.</li><li><b>Discharge current does not multiply in series.</b> A 4S string of 100A-BMS batteries is still a 100A battery system, just at 51.2V. Parallel is the direction that adds current.</li></ul>",
                "<p>Before ordering for a wired bank, open the product page for your exact model and find its series/parallel line - the <a href=\"/12v-100ah-lifepo4-battery/\">100Ah table</a> and the <a href=\"/12v-200ah-lifepo4-battery/\">200Ah table</a> link every tracked model to its maker page, which is where that line lives.</p>",
            ]),
            ("Parallel wiring that shares current fairly", [
                "<ol><li><b>Charge every battery individually to full</b> with a 12V LiFePO4 charger (14.2–14.6V - the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> has the profile), let them rest, and confirm the resting voltages sit within about a tenth of a volt of each other. Paralleling a full pack with an empty one sends a large equalizing current through the interconnects the moment the terminals meet.</li><li><b>Connect negatives, then positives</b>, with the bank disconnected from loads and charger.</li><li><b>Take power off diagonally</b>: the main positive lead on the first battery, the main negative lead on the last. Diagonal take-off forces current through every interconnect instead of letting the nearest battery do all the work. On banks of three or more, a busbar with equal-length leads per battery does the same job better.</li><li><b>Fuse the bank</b> - a fuse on the main positive sized to your cabling and loads, as close to the batteries as practical, plus a fuse at each battery's own positive post so one faulted battery can't be fed by the others. Which fuse type goes where (MRBF or Class T) and how to size it is worked in the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">parallel battery fusing guide</a>.</li></ol>",
                "<p>Done this way, a parallel bank behaves like one big battery: one charger, one state of charge, current shared roughly evenly. Done carelessly - mismatched voltages, corner take-off, mixed models - the nearest or strongest pack cycles hardest, ages fastest, and quietly caps the whole bank. The same fairness logic is why the <a href=\"/12v-lifepo4-battery-for-solar/\">solar sizing guide</a> treats the bank, not the individual battery, as the unit the panels must fill.</p>",
            ]),
            ("Series strings: the two ways they fail", [
                "<p><b>Failure one - the string goes dark.</b> In series there is one current path, so if any single battery's BMS disconnects (over-current, a temperature limit, a fault), the whole string stops - a 48V inverter fed by four 12V packs has no partial mode. Size the string so one pack's discharge rating comfortably covers the load, and treat a string shutdown as a per-battery diagnosis, not a system failure.</p>",
                "<p><b>Failure two - drift.</b> Each BMS balances the cells inside its own battery (when one cell runs ahead inside a single battery, see the <a href=\"/lifepo4-cell-imbalance/\">cell imbalance guide</a>), but nothing balances one battery against the next. Over months the packs settle at slightly different states of charge; the weakest reaches empty first and caps the string's usable capacity, and reaches full first on charge and trips early. The maintenance is cheap and scheduled: every few months, or whenever runtime sags, charge each battery individually to full and re-check the set - the same individual charge you did before assembly. An external battery equalizer wired across the string can slow drift, but it does not replace matched batteries or the periodic individual charge.</p>",
            ]),
        ],
        "faqs": [
            ("How many 12V LiFePO4 batteries can I connect in series?",
             "Four is the common published ceiling - 4S gives 51.2V, a 48V system - for models that allow series at all. It is a per-model specification, not a chemistry rule: some models allow fewer, and some budget packs prohibit series entirely. The product page for your exact model is the authority; never exceed its stated limit."),
            ("Can I wire a 100Ah and a 200Ah LiFePO4 battery in parallel?",
             "Makers advise against mixing capacities, brands, models or ages in one bank. In parallel, different internal resistances share current unevenly and the packs sit at different depths of discharge; in series, a mixed string is capped by its smallest battery and drifts out of balance quickly. Build the bank from identical units bought together - matched sets are also the honest way to use the $/Wh table on the homepage, since the price is per matched battery. The full mixed-bank answer, with the four ways to expand, is on the <a href=\"/add-different-capacity-lifepo4-battery/\">adding a different-capacity battery</a> page."),
            ("Do batteries in a series string need a balancer?",
             "Each battery's internal BMS balances its own cells, but nothing balances one whole battery against the next in a string. Standard practice: charge every battery individually to full before assembly, then re-check individual voltages every few months and top up any that drift. An external equalizer across the string can slow the drift, but it is an addition to that routine, not a substitute for it."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-200ah-lifepo4-battery", "12v-lifepo4-battery-for-solar"],
    },
    {
        "slug": "add-different-capacity-lifepo4-battery",
        "updated": "2026-12-28",
        "title": "Can You Add a Different-Capacity LiFePO4 Battery to Your Bank? (e.g. 280Ah + 3×150Ah)",
        "desc": "You want to add a 280Ah battery to a bank of 150Ah batteries. What eight makers' own manuals say, what actually happens in parallel and in series, the four honest options, and the checklist if you parallel anyway.",
        "h1": "Adding a Different-Capacity LiFePO4 Battery to an Existing Bank",
        "blurb": "Eight makers' mixing rules side by side, sourced to their manuals. What actually goes wrong in a mixed bank, the four honest ways to expand, and the checklist if you parallel anyway.",
        "lede": "The question comes up every time a bank needs to grow: <i>can I add this 280Ah battery to my three 150Ah batteries?</i> The short answer from almost every maker is <b>no</b>. Of eight brands whose own guidance we read, seven say not to mix capacities: LiTime says never mix them in parallel, Battle Born says mixing voids the warranty, and WattCycle, asked about exactly this pairing (a 280Ah or 300Ah battery with a 100Ah one), says it does not suggest it. Victron is the one exception, and only in parallel. The brand-by-brand table is below. <b>In series the answer is a hard no</b>: a mixed string is capped by its smallest battery. <b>In parallel it is a 'not recommended'</b>, and the reasons are specific enough that you can judge the risk for your own bank. Both halves are below, then the four honest ways to add capacity. The matched-unit route is priced live in the table: {n} tracked 12V models from 100Ah to 314Ah, cheapest stored energy today <b>${minppw}/Wh</b>.",
        "filter": "ah90_330",
        "table_heading": "Matched-unit prices: every tracked 12V model from 100Ah to 314Ah, ranked by $/Wh",
        "sections": [
            ("Brand by brand: what each maker's own guidance says (checked Dec 28, 2026)", [
                "<p>Every cell below comes from the maker's own manual, FAQ, support page or product page, read on December 28, 2026. Where a maker's pages disagree with each other, both are shown. Where we could not find a rule, the cell says so; we never fill one from a retailer listing or a forum post.</p>",
                "<table><thead><tr><th>Brand</th><th>Different capacities in parallel</th><th>Same model and brand required?</th><th>Maximum purchase-age gap</th><th>Series wiring (max)</th><th>Source (checked Dec 28, 2026)</th></tr></thead><tbody>"
                "<tr><td><b>LiTime</b></td><td><b>Not allowed.</b> &quot;different capacities - never mix in parallel battery connection&quot;</td><td>Yes. &quot;Use identical brand &amp; model &amp; feature lithium batteries&quot;; different brands with the same spec: &quot;No.&quot;</td><td>Within 1 month. &quot;Buy batteries within 1 month to keep performance consistent.&quot;</td><td>Yes, up to 4 of its 12V batteries (48V).</td><td><a href=\"https://www.litime.com/blogs/knowledge/how-to-connect-battery-in-parallel\" rel=\"nofollow noopener\">Parallel connection guide</a><br><a href=\"https://www.litime.com/blogs/blogs/lifepo4-lithium-batteries-in-series-vs-parallel-how-to-everything-you-need-to-know\" rel=\"nofollow noopener\">Series vs parallel guide</a></td></tr>"
                "<tr><td><b>Redodo</b></td><td><b>Not allowed</b> in its wiring guide (&quot;must have the same type, capacity, and voltage&quot;), though the same page later says &quot;ideally&quot; the same capacity.</td><td>Yes: same model and BMS, same brand. Its Group 24 page also advises against pairing the Group 24 with the 12V 100Ah Basic.</td><td>Within one month.</td><td>Yes, up to 4P4S.</td><td><a href=\"https://www.redodopower.com/blogs/learn-about-lithium/how-to-connect-batteries-in-series-and-parallel\" rel=\"nofollow noopener\">Series and parallel guide</a><br><a href=\"https://www.redodopower.com/collections/12v-100ah-batteries\" rel=\"nofollow noopener\">12V 100Ah collection FAQ</a><br><a href=\"https://www.redodopower.com/products/redodo-12v-100ah-group-24-deep-cycle-battery\" rel=\"nofollow noopener\">Group 24 product FAQ</a></td></tr>"
                "<tr><td><b>Eco-Worthy</b></td><td><b>Not allowed.</b> Manual: &quot;DO NOT string batteries with different chemistry, brands, models, rated capacities, or nominal voltages in parallel.&quot;</td><td>Yes, same brand and model.</td><td>Not stated in the maker's published guidance (checked Dec 28, 2026).</td><td>Yes, 4 of its 12V batteries in series by its guide. Limits vary by model, so check your model's page (its 12V 100Ah Bluetooth page says 4S4P).</td><td><a href=\"https://www.eco-worthy.com/blogs/lithium-battery/how-to-connect-and-charge-lithium-batteries\" rel=\"nofollow noopener\">Connecting and charging guide</a><br><a href=\"https://cdn.shopifycdn.net/s/files/1/0253/9752/6580/files/12V100AH_12V150AH_24V100AH_48V50AH.pdf\" rel=\"nofollow noopener\">User manual (PDF)</a><br><a href=\"https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-iron-phosphate-battery-with-bluetooth-and-low-temperature-protection\" rel=\"nofollow noopener\">12V 100Ah Bluetooth product page</a></td></tr>"
                "<tr><td><b>Power Queen</b></td><td><b>Not allowed.</b> Link only to batteries of the same &quot;brand (Power Queen), type (lithium), voltage (V), capacity (Ah), BMS, and purchase date&quot;.</td><td>Yes, same brand, capacity and BMS.</td><td>Its pages differ: within one month (Group 24 Smart page), within three months (series vs parallel article), within 3-6 months (Group 31 page). Use the shortest.</td><td>Yes, up to 4 (4S); 4P4S maximum.</td><td><a href=\"https://ipowerqueen.com/products/power-queen-12v-100ah-group-24-smart-lifepo4-battery\" rel=\"nofollow noopener\">Group 24 Smart product FAQ</a><br><a href=\"https://ipowerqueen.com/products/power-queen-12v-100ah-group-31-deep-cycle-lithium-battery\" rel=\"nofollow noopener\">Group 31 product FAQ</a><br><a href=\"https://ipowerqueen.com/blogs/knowledge/batteries-in-series-vs-parallel\" rel=\"nofollow noopener\">Series vs parallel article</a></td></tr>"
                "<tr><td><b>WattCycle</b></td><td><b>Not recommended</b> on its support page (it does &quot;not suggest&quot; paralleling a 280/300Ah with a 100Ah); its FAQ says all batteries &quot;must have the same capacity&quot;.</td><td>Yes: &quot;You can only connect WattCycle brand batteries&quot;, with the same BMS.</td><td>Within 3-6 months (FAQ); a product page says no more than three months.</td><td>Yes, up to 4 (4S or 4P).</td><td><a href=\"https://www.wattcycle.com/pages/faqs_12v-1ooah\" rel=\"nofollow noopener\">12V 100Ah FAQ</a><br><a href=\"https://support.wattcycle.com/support/solutions/articles/157000364198-can-i-mix-100ah-with-280ah-300ah-\" rel=\"nofollow noopener\">Support: mixing 100Ah with 280/300Ah</a><br><a href=\"https://www.wattcycle.com/products/wattcycle-12v-100ah-group-24-lifepo4-battery\" rel=\"nofollow noopener\">Group 24 product FAQ</a></td></tr>"
                "<tr><td><b>Renogy</b></td><td><b>Not allowed.</b> Parallel batteries need &quot;same brand, same type, same voltage and same capacity.&quot;</td><td>Yes, same brand and model (same SKU on different firmware is fine).</td><td>Six months. &quot;The time interval between the old and new batteries in parallel should not exceed six months.&quot;</td><td>Depends on the model: Core 12V 100Ah up to 4 in series; Core Mini 4S4P; the older Smart and Bluetooth 100Ah models are parallel only.</td><td><a href=\"https://www.renogy.com/pages/12v-100ah-smart-lithium-iron-phosphate-battery-faq\" rel=\"nofollow noopener\">Smart 12V 100Ah FAQ</a><br><a href=\"https://www.renogy.com/products/core-mini-12-8v-100ah-lithium-iron-phosphate-battery\" rel=\"nofollow noopener\">Core Mini product page</a><br><a href=\"https://www.renogy.com/products/open-box-12v-100ah-core-series-deep-cycle-lithium-iron-phosphate-battery\" rel=\"nofollow noopener\">Core 12V 100Ah FAQ (Renogy open-box listing)</a></td></tr>"
                "<tr><td><b>Battle Born</b></td><td><b>Not allowed, and it voids the warranty:</b> &quot;You should only ever connect batteries of the same size.&quot;</td><td>Yes, same model and amp-hour rating; never with &quot;any other type of battery&quot;.</td><td>The manual gives no limit. A planning article says it is &quot;generally best to expand within two to three years&quot;.</td><td>Yes, up to 48V (4 batteries); exceeding 48V voids the warranty. No limit in parallel.</td><td><a href=\"https://battlebornbatteries.com/blogs/articles/100ah-batteries-in-line-with-my-270ah-batteries\" rel=\"nofollow noopener\">Mixing battery sizes article</a><br><a href=\"https://battlebornbatteries.com/wp-content/uploads/2022/10/100Ah-12V-Standard-Battery-Manual_Rev029_7.8.25.pdf\" rel=\"nofollow noopener\">100Ah 12V manual (PDF)</a><br><a href=\"https://battlebornbatteries.com/blogs/academy/planning-a-lithium-power-system-you-can-expand-later-the-battle-born-educational-series\" rel=\"nofollow noopener\">Expansion planning article</a></td></tr>"
                "<tr><td><b>Victron</b></td><td><b>Allowed in parallel</b> (Lithium Battery Smart manual, though &quot;ideally&quot; the same capacity, age and model). Not allowed in series.</td><td>Series strings: same capacity and same part number.<br>Same brand: Not stated in the maker's published guidance (checked Dec 28, 2026).</td><td>Series: no more than 3 years apart. Parallel: different ages allowed, no limit given.</td><td>Yes, up to four 12.8V batteries; up to 20 in parallel.</td><td><a href=\"https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/installation.html\" rel=\"nofollow noopener\">Lithium Battery Smart manual, installation</a></td></tr>"
                "</tbody></table>",
                "<p>Read the table as one rule with one exception. Seven of the eight brands say no to mixing capacities in a bank, and Battle Born ties it to the warranty. Victron is the exception, only in parallel, and the rule is in the manual for its own Lithium Battery Smart batteries. If your bank is not Victron, the matched-battery options further down are the ones the makers support.</p>",
                "<p><b>How close the voltages must be before you connect.</b> LiTime warns that &quot;just a 0.5V difference causes circulating current&quot; and that over 1V can damage the BMS. Renogy asks for each battery charged alone, rested half an hour, and within 0.1V of the others; Eco-Worthy's manual also says within 0.1V. Battle Born's manual says all batteries should be at the same state of charge. The checklist at the end of this page uses the 0.10V target.</p>",
                "<p>Matching does not make current sharing perfect. A 2021 engineering note from Master Instruments shows two <i>identical</i> 100Ah batteries in parallel splitting a 50A load as 22A and 28A, from manufacturing variation, connection resistance and temperature. Mixing capacities makes that split larger and harder to predict, because a bigger pack has different cells, a different internal resistance and a BMS with different limits. Source: <a href=\"https://www.master-instruments.com.au/files/tech-news/the_facts_about_lifepo4_parallel_connection.pdf\" rel=\"nofollow noopener\">Master Instruments, Connecting LiFePO4 Batteries in Parallel (November 2021, PDF)</a>. The wiring itself is on our <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a>.</p>",
            ]),
            ("In series: no, and the reason is arithmetic", [
                "<p>Series wiring passes the same current through every battery. A 150Ah battery and a 280Ah battery in series reach empty when the 150Ah one does, so the string is a 150Ah string and the extra 130Ah in the big battery is never used. Worse, the small battery hits empty and full first on every cycle, so its BMS cuts off first, the batteries drift apart, and the small one ages faster. There is no wiring trick that fixes this. If you need a higher voltage, build the string from identical batteries; our <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a> has the configuration table.</p>",
            ]),
            ("In parallel: what actually goes wrong in a mixed bank", [
                "<p>Parallel batteries are forced to the same terminal voltage, so a mixed LiFePO4 bank will run: the batteries charge and discharge together and the capacities add (3 × 150Ah + 280Ah is 730Ah nominal, about 9,340Wh at 12.8V). The problems are in the edges, not the middle:</p>",
                "<ul><li><b>The BMS limits do not add up the way the amp-hours do.</b> Each battery has its own BMS with its own current limit and cutoffs. When one BMS disconnects (low voltage, high current, a cold-charge cutoff), the whole load and the whole charge current land on the batteries still connected. A bank sized for the sum of the limits can exceed a single battery's limit the moment one drops out. This is why makers that allow parallel banks often cap the bank's current at one battery's rating.</li><li><b>Unequal sharing gets worse with unequal batteries.</b> Different cell sizes, ages and internal resistances mean one battery works harder than its share, and the battery that works hardest ages fastest.</li><li><b>The batteries reach full and empty at different moments.</b> With different BMS thresholds, one battery can stop charging or stop discharging while the others carry on, which is the drift problem the series section describes, in slow motion.</li><li><b>An older bank and a new battery are mismatched even at the same capacity.</b> A pack with a few hundred cycles on it has lost some capacity and gained some resistance; the new one will carry more than its share until they converge.</li></ul>",
                "<p>None of these is a fire on day one. They show up as a bank that delivers less than its nameplate, a BMS that trips under loads the bank should handle, and one battery that wears out early. Whether that is acceptable is your call; the options below avoid it.</p>",
            ]),
            ("The four honest ways to add capacity", [
                "<table><thead><tr><th>Option</th><th>What you do</th><th>Trade-off</th></tr></thead><tbody>"
                "<tr><td>1. Add a matched battery</td><td>Buy another unit of the same brand and model as the bank (still sold? check the maker page) and parallel it after matching voltages.</td><td>The maker-approved route. Needs the model to still be available; capacity grows in steps of your existing size.</td></tr>"
                "<tr><td>2. Run two separate banks</td><td>Keep the existing bank as it is and wire the new battery as a second bank on a battery selector switch, each with its own fuse.</td><td>No mixing at all, and a spare bank. You switch between banks by hand, and each bank's charging must be handled on its own.</td></tr>"
                "<tr><td>3. Replace with one bigger bank</td><td>Sell or repurpose the old batteries and build the new bank from identical units, for example two 280Ah or 314Ah batteries.</td><td>Cleanest result and one BMS model. Costs the most up front; the table below shows what that capacity costs per Wh today.</td></tr>"
                "<tr><td>4. Parallel the mixed bank anyway</td><td>Follow the checklist in the next section.</td><td>Works electrically, outside what the makers recommend. Check your warranty terms before you do it.</td></tr>"
                "</tbody></table>",
                "<p>Option 1 or 3 is where the $/Wh table on this page earns its keep: the price that matters is the price per matched battery, which is how every row is ranked. If you are not sure how much capacity you actually need before you buy, the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a> and the <a href=\"/12v-lifepo4-battery-for-solar/\">solar sizing guide</a> work it out from your loads.</p>",
            ]),
            ("If you parallel a mixed bank anyway: the checklist", [
                "<ol><li><b>Same chemistry and nominal voltage only.</b> LiFePO4 with LiFePO4, 12.8V with 12.8V. Never parallel lithium with lead-acid.</li><li><b>Charge every battery to full on its own first</b>, let them rest, and connect only when resting voltages are within 0.10V of each other. LiTime's figures (0.5V causes circulating current, over 1V can damage the BMS) are the outer limits, not the target. The <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> has the charge profile.</li><li><b>Size the load and the charger to the smallest battery's BMS limit</b>, so the bank survives any one battery dropping out.</li><li><b>Fuse each battery</b> on its own positive lead, and use equal-length cables to a busbar so no battery is favored by wiring. The <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers MRBF vs Class T and fuse sizing.</li><li><b>Reset the battery monitor.</b> If the bank has a shunt monitor, reset it to 100% (synchronize it) after the first full charge of the joined bank, and enter the new total capacity, so its state of charge starts from the truth.</li><li><b>Watch it for the first weeks</b> with a shunt-based monitor or the batteries' own apps: check each battery's state of charge after a full charge and after a deep discharge (if the readouts themselves drift, see <a href=\"/lifepo4-state-of-charge-wrong/\">why LiFePO4 percentages go wrong</a>). If one is consistently far ahead or behind, separate it (option 2).</li><li><b>Re-check every few months</b>: charge each battery on its own to full, as you would for a series string.</li></ol>",
            ]),
        ],
        "faqs": [
            ("Can I add a 280Ah LiFePO4 battery to a bank of 150Ah batteries?",
             "Most makers say no: LiTime, Redodo, Eco-Worthy, Power Queen, Renogy and Battle Born all say not to mix capacities, and WattCycle recommends adding another battery of the same type instead. Victron's Lithium Battery Smart manual is the exception and allows different capacities in parallel. In parallel it will run, but the BMS limits, current sharing and full/empty points no longer match, so the bank can underdeliver and one battery ages faster. In series it does not work: the string is capped at 150Ah."),
            ("Do batteries of different capacities in parallel share the load evenly?",
             "No, and even identical batteries do not share perfectly: a 2021 engineering note from Master Instruments shows a 50A load splitting 22A and 28A across two identical 100Ah batteries. Different capacities, ages and internal resistances make the split more uneven, and the battery doing more of the work ages faster."),
            ("Can I add a new LiFePO4 battery to an older bank of the same model?",
             "That is the closest thing to an approved expansion: same brand, model and capacity, voltages matched before connecting. Expect the new battery to carry more than its share at first, because the older batteries have lost some capacity and gained some resistance. Adding early in the bank's life, as LiTime's buy-within-a-month advice implies, keeps the mismatch small."),
            ("How long after buying can I add another battery of the same model?",
             "It depends on the maker. LiTime and Redodo say within one month, Power Queen's pages range from one month to 3-6 months, WattCycle says 3-6 months (three on one product page), Renogy says no more than six months, and Victron allows up to 3 years in a series string. Eco-Worthy's published guidance gives no time limit, and Battle Born's manual gives none, though a planning article suggests expanding within two to three years."),
            ("What is the safest way to add capacity without mixing?",
             "Either buy another unit of the exact model you already have, or keep the new battery as a separate second bank on a selector switch with its own fuse. Both avoid paralleling unlike batteries. Replacing the whole bank with identical larger units is the cleanest result but costs the most."),
        ],
        "related": ["12v-lifepo4-series-parallel-guide", "12v-314ah-lifepo4-battery", "12v-200ah-lifepo4-battery"],
    },
    {
        "slug": "lifepo4-vs-lead-acid-cost",
        "updated": "2026-12-08",
        "title": "LiFePO4 vs Lead-Acid Cost: Cost per Delivered kWh, Not Sticker Price",
        "desc": "The lead-acid battery is cheaper to buy and roughly ten times more expensive to use. Cost-per-cycle math for a 12V 100Ah swap, with the LiFePO4 side priced live - refreshed {date}.",
        "h1": "LiFePO4 vs Lead-Acid: The Sticker Lies, the Cycle Count Doesn't",
        "blurb": "Usable capacity and cycle life, priced out: what a delivered kWh costs from each chemistry over its working life.",
        "lede": "Compare stickers and lead-acid wins: a 12V 100Ah AGM battery typically retails around $180–$250 (a market range - we don't track lead-acid prices), while the cheapest tracked 100Ah LiFePO4 in the table below is the <b>{cheap_title}</b> at {cheap_price}. Compare what each battery <b>delivers over its life</b> and the answer inverts by about an order of magnitude: lead-acid gives up roughly half its capacity to the 50% depth-of-discharge rule and a few hundred cycles to chemistry, so its cost per delivered kWh lands near <b>$0.63</b>, against roughly <b>$0.06</b> for LiFePO4 on the same math. This page shows the arithmetic, not an adjective.",
        "filter": "ah90_115",
        "table_heading": "The LiFePO4 side of the comparison - every tracked 12V 100Ah model, live",
        "sections": [
            ("The worked example: one 100Ah slot, two chemistries", [
                "<table><thead><tr><th></th><th>12V 100Ah lead-acid (AGM)</th><th>12V 100Ah LiFePO4</th></tr></thead><tbody>"
                "<tr><td>Sticker (typical / live cheapest)</td><td>~$200 typical retail</td><td class='num'>{cheap_price} (table below)</td></tr>"
                "<tr><td>Nameplate energy</td><td>1,280Wh</td><td>1,280Wh</td></tr>"
                "<tr><td>Usable per cycle</td><td>~640Wh (50% DoD before life collapses)</td><td>~1,024Wh (80% DoD, routine)</td></tr>"
                "<tr><td>Cycles at that depth (planning figures)</td><td>~500</td><td>~3,000 (conservative for the class)</td></tr>"
                "<tr><td>Lifetime energy delivered</td><td>~320kWh</td><td>~3,070kWh</td></tr>"
                "<tr><td><b>Cost per delivered kWh</b></td><td class='num'><b>~$0.63</b></td><td class='num'><b>~$0.06</b></td></tr>"
                "</tbody></table>",
                "<p>The lead-acid figures are standard planning numbers for the chemistry (50% depth-of-discharge, ~500 cycles at that depth, ~$200 typical retail) - labeled as such because this site tracks LiFePO4 prices live and lead-acid prices not at all. The LiFePO4 cycle figure is deliberately conservative: makers in this class commonly rate 4,000+ cycles, and we used 3,000 so the comparison does not depend on believing a datasheet. Even if you halve LiFePO4's life and double lead-acid's, lithium still wins the per-kWh ledger several times over. The gap is structural - usable fraction × cycle count - not a sale price.</p>",
            ]),
            ("What ten years of daily cycling actually costs", [
                "<p>Run the worked example as a calendar. A daily-cycled lead-acid bank reaches its ~500 cycles in under a year and a half, so a ten-year RV, cabin or solar installation buys the same battery <b>six or seven times</b> - roughly $1,200–$1,400 of lead-acid purchases, plus the labor of swapping 60 lb batteries and the capacity fade in between (a lead-acid at cycle 400 is not the battery you bought). The LiFePO4 side of the ledger is one purchase at the live prices below, with a second battery a plausible year-ten event rather than a scheduled one.</p>",
                "<ul><li><b>Weight is a cost too:</b> ~60 lb vs ~24 lb for the same 100Ah slot - in a van or boat that difference is fuel, payload and handling, every trip.</li><li><b>Charge efficiency:</b> lead-acid returns roughly 80–85% of what you put in (and crawls through its last 20%); LiFePO4 returns ~95%+ and accepts full current almost to full. On solar, the wasted fifth of a lead-acid charge is panels you bought for nothing.</li><li><b>The honest exception:</b> a battery that barely cycles - an engine starter, or a backup pack floated for years and used twice - never lives long enough to collect LiFePO4's cycle dividend. There, lead-acid's low sticker is a real saving, not a trap. LiFePO4 also cannot crank an engine unless the model is specifically rated for it.</li></ul>",
                "<p>So the decision rule is a single question: <b>how many cycles will this battery actually serve?</b> Daily or weekly cycling (solar, RV living, trolling, off-grid) makes LiFePO4 the cheaper battery by a wide margin. Rare-use standby keeps lead-acid rational. Everything else - brand, Bluetooth, case color - is priced in the table.</p>",
            ]),
            ("Making the swap without buying twice", [
                "<ul><li><b>Charger profile:</b> your existing converter works only if it can hold a lithium profile (14.2–14.6V, no equalization) - the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> has the settings table.</li><li><b>Size by usable Wh, not Ah:</b> one 100Ah LiFePO4 replaces roughly two 100Ah lead-acids in delivered energy, so a like-for-like Ah swap over-buys capacity - a pleasant surprise, but budget for the bank you need - the <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge runtime guide</a> shows what that usable figure buys in hours.</li><li><b>Low-temperature protection</b> matters if the battery charges anywhere unheated; lead-acid tolerates cold charging that damages unprotected lithium.</li></ul>",
            ]),
        ],
        "faqs": [
            ("Is LiFePO4 worth the extra cost over lead-acid?",
             "For anything cycled regularly, yes - on planning figures, a 100Ah LiFePO4 delivers roughly ten times the lifetime energy of a 100Ah AGM at a similar sticker, putting its cost per delivered kWh near $0.06 against lead-acid's ~$0.63. For a rarely cycled starter or standby battery, lead-acid's cheaper sticker can be the rational buy."),
            ("How many lead-acid batteries equal one LiFePO4?",
             "In delivered energy over a working life, roughly six to seven 100Ah AGMs match one 100Ah LiFePO4 (~500 usable cycles each against ~3,000+). In per-cycle usable capacity alone, one LiFePO4 roughly equals two lead-acids of the same Ah rating, because it can use ~80% of its capacity against lead-acid's ~50%."),
            ("Can I just drop a LiFePO4 battery into my lead-acid system?",
             "Mechanically yes - same voltage class, same terminals. Electrically, check two things first: the charger needs a lithium profile (14.2–14.6V absorption, no equalization or desulfation), and alternator-charged systems (vans, boats) need a DC-DC charger so the alternator is not asked to feed a low-resistance lithium bank directly."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-lifepo4-charging-guide", "how-to-choose"],
    },
    {
        "slug": "12v-battery-for-cpap",
        "updated": "2026-12-15",
        "title": "12V Battery for CPAP: What to Confirm Before Relying on Backup Power",
        "desc": "Check model-specific CPAP power compatibility and verified runtime before relying on a battery away from home. A voltage or capacity label alone is not enough.",
        "h1": "12V Power for CPAP: Verify Compatibility and Runtime First",
        "blurb": "What to check with your equipment supplier before depending on backup power for a CPAP.",
        "lede": "A battery's voltage and capacity alone do not tell you whether it can safely power your CPAP or last through the night. We do not recommend a battery or promise a runtime here. Confirm the exact setup with your equipment supplier before relying on it.",
        "editorial_only": True,
        "sections": [
            ("Check the exact device and power source", [
                "<p>Use the instructions for your machine and a power configuration supported by its manufacturer. A shared voltage label is not proof of compatibility. For example, <a href=\"https://www.resmed.com/en-us/products/cpap/battery-and-power-converters/\">ResMed lists power accessories by device</a>; its Air11 DC converter manual specifies a suitable vehicle auxiliary outlet. That is not an endorsement of arbitrary battery packs or adapters.</p>",
            ]),
            ("Verify runtime with your usual therapy settings", [
                "<p>Ask your equipment supplier how to test an approved setup at home with your usual treatment settings, and plan backup power before travelling. If you have an energy estimate, count only complete nights and allow a reserve. Do not change treatment settings to extend runtime.</p>",
                "<p>See the <a href=\"https://24vlifepo4battery.com/24v-battery-for-cpap/\">24V CPAP power checklist</a> for the same safeguards at that voltage.</p>",
            ]),
        ],
        "faqs": [
            ("Can a battery's voltage or capacity label prove it will run my CPAP?",
             "No. Confirm compatibility and test an approved setup with your equipment supplier before relying on it. A capacity label does not establish runtime."),
        ],
    },
    {
        "slug": "ice-fishing-battery-guide",
        "updated": "2026-12-22",
        "title": "Lithium Ice Fishing Battery: LiFePO4 Sizes, Cold Rules and Sonar Runtime",
        "desc": "Ice fishing runs on small batteries in deep cold: what a flasher, a forward-facing sonar and shanty lights actually draw per day, which pack size covers it, and the below-freezing charging rule.",
        "h1": "Ice Fishing with LiFePO4: Small Packs, Deep Cold, Honest Runtime",
        "blurb": "A flasher day costs ~90Wh; a forward-facing-sonar day costs ~300Wh. The pack sizes that cover each - and why charging, not discharging, is the cold problem.",
        "lede": "Ice fishing is the one use on this site where the battery lives at <b>-10°C or colder</b> and the loads are measured in tens of watts. A flasher-only day on the ice costs roughly <b>90Wh</b>; a forward-facing-sonar day costs roughly <b>300Wh</b>. That puts the decision in the small-pack class - the {n} tracked models of 60Ah and under below, from <b>${minppw}/Wh</b> - and makes one cold rule more important than any capacity figure: <b>a LiFePO4 battery can discharge in the cold, but it must not be charged below freezing</b> unless it heats itself first. This guide works both halves: the day math, then the cold math.",
        "filter": "ah5_60",
        "table_heading": "Small 12V LiFePO4 packs (60Ah and under), ranked by $/Wh",
        "sections": [
            ("What a day on the ice actually draws (8 hours)", [
                "<table><thead><tr><th>Load</th><th>Draw (planning range)</th><th>Energy per 8h day</th></tr></thead><tbody>"
                "<tr><td>Flasher / basic sonar</td><td>8–12W</td><td>~65–95Wh</td></tr>"
                "<tr><td>Color sonar/GPS combo</td><td>15–20W</td><td>~120–160Wh</td></tr>"
                "<tr><td>Forward-facing sonar (display + sonar box)</td><td>20–30W</td><td>~160–240Wh</td></tr>"
                "<tr><td>LED shanty lights + phone top-ups</td><td>5–10W</td><td>~40–80Wh</td></tr>"
                "</tbody></table>",
                "<p>Planning ranges, not measurements of your unit - the rating is printed on each device, and a shuttle battery with a percentage readout settles it after one trip. Note the shape: even the heaviest electronic day (forward-facing sonar plus lights, ~300Wh) is a quarter of what a single 100Ah battery holds. On the ice, the constraint is rarely total energy - it is pack size, weight on the sled, and temperature.</p>",
            ]),
            ("Picking the pack: days per charge, cold-adjusted", [
                "<table><thead><tr><th>Pack</th><th>Nameplate</th><th>Cold-day planning usable (~75%)</th><th>Flasher days (~90Wh/day)</th><th>Forward-facing days (~300Wh/day)</th></tr></thead><tbody>"
                "<tr><td>12Ah</td><td>154Wh</td><td>~115Wh</td><td>~1</td><td>Not enough</td></tr>"
                "<tr><td>30Ah</td><td>384Wh</td><td>~290Wh</td><td>~3</td><td>~1</td></tr>"
                "<tr><td>50Ah</td><td>640Wh</td><td>~480Wh</td><td>~5</td><td>~1.5</td></tr>"
                "</tbody></table>",
                "<p>The ~75% planning figure bundles two cold realities: a LiFePO4 pack sitting at deep-cold temperatures delivers measurably less than its room-temperature rating, and you still leave a reserve rather than skating home on an empty shuttle. Both penalties shrink if the pack rides in an insulated shuttle box and sleeps indoors - a warm 30Ah outperforms a frozen <a href=\"/12v-50ah-lifepo4-battery/\">50Ah</a>, which is why the cheapest capacity upgrade on the ice is a foam-lined box. The table below prices the class; note that <a href=\"/compact-batteries/\">small packs</a> always cost more per watt-hour than the big RV-class batteries (one BMS and case spread over fewer Wh) - you are paying for portability, and the $/Wh column shows exactly how much.</p>",
            ]),
            ("The cold rules (the section that saves batteries)", [
                "<ul><li><b>Discharge cold, charge warm.</b> Using the pack at -20°C is hard on runtime but not on the battery's life. Charging below 0°C is the opposite: it plates lithium onto the cells and permanently costs capacity. Charge indoors, overnight, at room temperature - which conveniently matches how ice fishing days actually run. The guide to <a href=\"/lifepo4-cold-weather-charging/\">charging a LiFePO4 battery below freezing</a> lists the limits maker by maker.</li><li><b>Low-temperature protection is the spec to verify.</b> A BMS with low-temp charge cutoff refuses a frozen charge instead of taking the damage. Not every small pack has it; it is the first line to check on the product page of any model in the table.</li><li><b>Self-heating is the exception that proves the rule:</b> the self-heating 30Ah class in the table (LiTime's LiHeat ice-fishing pack is the tracked example) warms its own cells before accepting a charge (all sizes are ranked on the <a href=\"/heated-batteries/\">heated 12V batteries</a> page), which is what makes charging in a heated shanty or fish house legitimate. Its higher $/Wh is the visible price of that heater - worth it only if your routine actually charges away from a warm room.</li><li><b>Augers are a different battery.</b> Dedicated auger packs are tool batteries, not 12V LiFePO4 shuttles; nothing in the table is a substitute for one, and no shuttle pack should be asked to drill.</li></ul>",
                "<p>Come summer, the same packs go straight into the kayak and the trolling-motor shuttle - the <a href=\"/marine-trolling-motor-batteries/\">marine table</a> is the warm-water version of this page, and the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> covers the year-round profile behind the cold rules. If the packs sit unused between seasons, see what the makers say about <a href=\"/lifepo4-storage-voltage/\">LiFePO4 storage voltage</a>.</p>",
            ]),
        ],
        "faqs": [
            ("What size LiFePO4 battery do I need for ice fishing?",
             "Match it to the sonar: a flasher-only angler is covered for a long day by a 12Ah pack and for a weekend by a 30Ah. Forward-facing sonar changes the class - budget ~300Wh per day, so a 30Ah is a one-day pack and a 50Ah gives a day and a half with cold reserve. Lights and phone charging add ~40–80Wh per day on top."),
            ("Can a LiFePO4 battery be used in freezing weather?",
             "Yes for discharging - expect reduced runtime in deep cold (plan on roughly three-quarters of nameplate for a pack that sits cold all day, less penalty if it rides insulated). The hard limit is charging: never charge a standard LiFePO4 below 0°C / 32°F. Either charge it warm indoors, choose a model whose BMS blocks cold charging, or use a self-heating model that warms itself first."),
            ("Why are ice-fishing batteries so much more expensive per watt-hour?",
             "Fixed costs - the BMS, case and terminals - are spread over 150–600Wh instead of several thousand, and the cold features (low-temp protection, self-heating, sealed shuttle-ready cases) are real hardware. The table's $/Wh column makes the portability premium explicit instead of hiding it in a sticker price."),
        ],
        "related": ["marine-trolling-motor-batteries", "12v-lifepo4-charging-guide", "12v-100ah-lifepo4-battery"],
    },
    {
        "slug": "van-life-battery-sizing",
        "updated": "2026-12-08",
        "title": "Van Life Battery Sizing: The Load-Audit Worksheet, Worked in Amp-Hours",
        "desc": "Van battery sizing fails on guessed loads, not bad batteries: audit a day's real watt-hours, divide by usable capacity, land on 100Ah, 200Ah or 314Ah - priced live, refreshed {date}.",
        "h1": "Van Life Battery Sizing: Audit the Day Before You Buy the Battery",
        "blurb": "A worksheet, not a guess: what a fridge, a fan, a heater and a laptop actually cost per day, and the Ah class each total lands in.",
        "lede": "Most van batteries are the wrong size for the same reason: they were bought from a forum post instead of a load audit. The audit takes ten minutes - list what runs, for how long, and add the watt-hours. A frugal weekend van audits near <b>700Wh a day</b>; a full-time van with a fridge, heater and remote-work gear audits near <b>1,500–2,000Wh a day</b> - and those two vans need different battery classes. The van-sized class tracked here (100Ah to 314Ah, priced in the live table below) runs from <b>${minppw}/Wh</b>; this worksheet lands you on the right row of it.",
        "filter": "ah90_330",
        "table_heading": "Van-sized 12V LiFePO4 batteries (100Ah–314Ah class), ranked by $/Wh",
        "sections": [
            ("Step 1 - the load audit (planning ranges, per day)", [
                "<table><thead><tr><th>Load</th><th>Planning draw</th><th>Hours</th><th>Wh per day</th></tr></thead><tbody>"
                "<tr><td>12V compressor fridge</td><td>~40–60W, cycling about half the time</td><td>24</td><td>~480–720</td></tr>"
                "<tr><td>Roof fan</td><td>~20–40W</td><td>6–10</td><td>~150–350</td></tr>"
                "<tr><td>Diesel/gas heater fan + pump (winter)</td><td>~15–30W running</td><td>8–12</td><td>~150–300</td></tr>"
                "<tr><td>Laptop + phones + lights</td><td>mixed</td><td>varies</td><td>~150–300</td></tr>"
                "<tr><td>Starlink / mobile router</td><td>~40–75W while on</td><td>6–10</td><td>~300–600</td></tr>"
                "<tr><td>Water pump, USB, standby odds and ends</td><td>mixed</td><td>varies</td><td>~50–100</td></tr>"
                "</tbody></table>",
                "<p>Planning ranges, not measurements - your fridge's duty cycle in a hot van and your heater's in a cold one move their rows the most, which is why winter full-timers audit a second, colder version of this table. Two rows deserve emphasis: the fridge is the only load that never sleeps, and the satellite internet row rivals it - a remote-work van's battery is mostly a fridge-and-Starlink battery. If a Starlink Mini keeps dropping offline on 12V with its long cable, that is voltage drop, not battery size: the <a href=\"/starlink-mini-12v-battery/\">Starlink Mini on 12V guide</a> covers the three fixes. The fridge row's own math, by fridge class and ambient temperature, is worked in the <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge runtime guide</a>. Inverter-powered loads (an induction hob, a kettle) draw hard but briefly; count them at their real minutes, not their sticker watts × a guessed hour.</p>",
            ]),
            ("Step 2 - the formula, and the class each total lands in", [
                "<p><b>Amp-hours to buy = daily Wh × days between charges ÷ (12.8V × 0.8)</b>. The 0.8 is deliberate headroom: plan to use about 80% of nameplate so a cloudy day or a long drive-less stretch is an inconvenience, not a dead fridge. If you would rather not do the division by hand, the <a href=\"/battery-runtime-calculator/\">battery runtime calculator</a> takes a load, hours per day and days between charges and names the class. Worked at two days between charges:</p>",
                "<table><thead><tr><th>Van profile</th><th>Daily audit</th><th>Ah the formula asks for</th><th>Class that answers it</th></tr></thead><tbody>"
                "<tr><td>Weekender: fridge, fan, lights, phones</td><td>~700Wh</td><td>~137Ah</td><td>200Ah class - one pack, margin for a hot weekend</td></tr>"
                "<tr><td>Full-time, no satellite internet</td><td>~1,200Wh</td><td>~234Ah</td><td>314Ah class, or 200Ah + reliable daily charging</td></tr>"
                "<tr><td>Full-time remote work, winter</td><td>~2,000Wh</td><td>~391Ah</td><td>314Ah + a second pack in parallel, sized with the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a></td></tr>"
                "</tbody></table>",
                "<p>Note where the honest answers land: the single 100Ah pack (1,280Wh) is a <i>one-day</i> battery for all but the leanest audits, which is why the table below starts at the 100Ah class but the worksheet keeps walking past it. The $/Wh pattern helps the bigger answer: in the live table the 314Ah class holds the catalog floor (${minppw}/Wh - the {cheap_title} at {cheap_price}), because one case and one BMS carry 4,019Wh. In vans, unusually, the bigger battery is both the capacity answer and the value answer - if it fits the build's battery box. The feature checks behind whichever class you land on - low-temperature protection, charge rate, monitoring - are the <a href=\"/how-to-choose/\">buying guide's</a> list.</p>",
            ]),
            ("Step 3 - size the refill, not just the tank", [
                "<p>A van battery is refilled three ways, and the weakest of them sets your real autonomy. <b>Driving:</b> a DC-DC charger fed by the alternator typically restores a few hundred watt-hours per driving hour - a van that moves every second day can run a class smaller than the formula's answer. <b>Roof solar:</b> a van roof fits roughly 400–800W of panels, which in summer replaces a frugal day's audit and in winter replaces a fraction of it; the <a href=\"/12v-lifepo4-battery-for-solar/\">12V solar page</a> prices that pairing. <b>Shore power:</b> resets everything, and vans that camp plugged-in half the time should not buy batteries for the other half's worst case. Overnight medical loads belong in the audit too: a CPAP's nights per charge, by humidifier setting, are worked in the <a href=\"/12v-battery-for-cpap/\">CPAP battery guide</a>.</p>",
                "<ul><li><b>Stationary in winter is the sizing case:</b> no driving, short solar days, heater running - if the battery survives that audit, every other season is easy.</li><li><b>Charge speed is a spec too:</b> check the pack's maximum charge current against your DC-DC charger's output; a big bank behind a small charger is a slow bank. Sizing the charger to your alternator is covered in <a href=\"/what-size-dc-dc-charger/\">what size DC-DC charger</a>.</li><li><b>Stay at 12V in a van:</b> alternator charging and native 12V loads are the vehicle's whole electrical ecosystem - the case for ever going 48V in a stationary build is laid out on our sister site's <a href=\"https://48vlifepo4battery.com/48v-vs-12v-for-solar/\">48V vs 12V comparison</a>, and a van is not it.</li></ul>",
            ]),
        ],
        "faqs": [
            ("How big a battery do I need for van life?",
             "From your audit: amp-hours = daily watt-hours × days between charges ÷ (12.8 × 0.8). A ~700Wh/day weekend van at two days lands near 137Ah (buy the 200Ah class); a ~1,200Wh/day full-time van lands near 234Ah (the 314Ah class); a winter remote-work van near 2,000Wh/day needs roughly 391Ah - a 314Ah plus a paralleled second pack."),
            ("Is 100Ah enough for a van?",
             "For a lean one-day-at-a-time setup, yes - 1,280Wh nameplate, about 1,024Wh planned-usable, covers a fridge, lights and phones for roughly a day, and daily driving or solar keeps it topped up. It is not enough for two stationary days with a fridge in summer heat, which is the trip profile that strands most 100Ah vans."),
            ("Why does the 314Ah class cost less per watt-hour?",
             "Fixed costs - case, BMS, terminals - spread over 4,019Wh instead of 1,280Wh, and 314Ah is the industry's high-volume cell format. The live table shows the result: the class currently holds this catalog's $/Wh floor. The trade-offs are weight (a ~60–70 lb class lift) and a single point of failure versus two smaller paralleled packs."),
        ],
        "related": ["rv-batteries", "12v-200ah-lifepo4-battery", "12v-314ah-lifepo4-battery"],
    },
],
"serverrackbatteries.com": [
    {
        "slug": "eco-worthy-cubix100-vs-litime-comflex",
        "updated": "2026-12-29",
        "title": "Eco-Worthy Cubix100 vs LiTime ComFlex vs SunGoldPower: Rack Prices by $/Wh",
        "desc": "Eco-Worthy Cubix100, SunGoldPower SG48100P and LiTime ComFlex side by side: today's price, warranty, rated cycles, UL paperwork, cold charging and inverter brands.",
        "h1": "Eco-Worthy Cubix100 vs LiTime ComFlex vs SunGoldPower SG48100P",
        "blurb": "Three 48V 100Ah rack batteries side by side: price, warranty, cycles, UL paperwork and inverter brands.",
        # The lede, the side-by-side table and the first FAQ are computed: see
        # "server rack guides" in content_compare.py.
        "lede": "All three store 5.12kWh, so the choice comes down to price, warranty and paperwork.",
        "filter": "brand:Eco-Worthy+LiTime+SunGoldPower@wh4800_5600",
        "table_heading": "Every single rack battery from these three makers, ranked by $/Wh",
        "sections": [
            ("The three side by side", []),
            ("Which one to buy", [
                "<ul><li><b>You need a permit:</b> for a permitted installation, ask for the UL 9540 listing covering your proposed configuration and confirm it with your building department. Eco-Worthy names the most paperwork for the Cubix100: UL 1973, UL 9540A, the CEC list and UL 9540 testing of the system. SunGoldPower names the first two. LiTime's listing names none of them, so ask LiTime for a certificate before you plan around it. The <a href=\"/server-rack-battery-ul-listing/\">UL guide</a> says which one inspectors ask for.</li>"
                "<li><b>You'll build a big bank:</b> the SG48100P. SunGoldPower's manual allows up to 63 in parallel, and it sells packs of two and four. Eco-Worthy allows 32, after an update to the battery's software and app, and LiTime 16.</li>"
                "<li><b>Your inverter is a Schneider:</b> the SG48100P is the only one of the three whose maker names it. All the pairings are on the <a href=\"/inverter-compatibility/\">inverter compatibility</a> page.</li>"
                "<li><b>The battery will live somewhere that freezes:</b> none of these three. Buy the heated version from Eco-Worthy or SunGoldPower instead. LiTime doesn't list one for a rack.</li></ul>",
                "<p>That leaves the ComFlex with a shorter warranty than the other two. It makes sense when it's on sale for clearly less, or when you already own ComFlex batteries and are adding to them.</p>",
            ]),
            ("What two testers measured on the Cubix100", [
                "<p>The Cubix100 is the only one of the three with published capacity results we could match to the listing. <a href=\"https://chargedreviews.com/leaderboard\" rel=\"nofollow noopener\">Charged Reviews</a> measured 98.6Ah at a 20A draw. <a href=\"https://willapproved.com/batteries/48v-ul-certified/\" rel=\"nofollow noopener\">Will Prowse</a> measured 105.99Ah at 100A on the first cycle and about 108Ah after that. Each tested one battery, and they used different methods, so read it as \"about what the label says\", not as a ranking.</p>",
                "<p>Building a bank? The <a href=\"/10kwh-battery-bank/\">10kWh bank page</a> prices two from each brand, and the <a href=\"/how-many-server-rack-batteries/\">calculator</a> works out how many you need.</p>",
                "<p class='note'>Specs were read on the makers' product pages and manuals on December 28 and 29, 2026: "
                "<a href=\"https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery\" rel=\"nofollow noopener\">Cubix100</a>, "
                "<a href=\"https://sungoldpower.com/products/48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p\" rel=\"nofollow noopener\">SG48100P</a> and its "
                "<a href=\"https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf\" rel=\"nofollow noopener\">manual</a>, and "
                "<a href=\"https://www.litime.com/products/48v-100ah-lithium-home-storage-battery\" rel=\"nofollow noopener\">ComFlex</a>. Prices are live. We haven't tested any of them.</p>",
            ]),
        ],
        "faqs": [
            ("Which is cheaper, the Eco-Worthy Cubix100 or the LiTime ComFlex?",
             "The table at the top of this page has today's price for both, straight from the makers' stores."),
            ("Can I parallel a Cubix100 with a ComFlex in one bank?",
             "No. Keep a bank to one brand and model. Different batteries share the load unevenly, and they can't report to the inverter as one."),
            ("Do these rack batteries include the rack cabinet?",
             "Usually not. The price is for the battery in its rack-mount case. The cabinet, bus bars and cables are extra."),
        ],
        "related": ["48v-100ah-server-rack-battery", "10kwh-battery-bank", "inverter-compatibility"],
    },
    {
        "slug": "server-rack-battery-price-per-kwh",
        "updated": "2026-12-29",
        "title": "Server Rack Battery Price per kWh - From ${minppw}/Wh ({year})",
        "desc": "What a kWh of server rack battery costs today from each maker: one battery, one with a heater, and the maker's own packs of two or four. Refreshed {date}.",
        "h1": "Server Rack Battery Price per kWh, Ranked Live",
        "blurb": "Price per kWh by maker, with what a heater or a pack of two or four does to it.",
        # The lede, the maker table and two FAQs are computed: see "server rack
        # guides" in content_compare.py.
        "lede": "Current rack prices are unavailable: no server rack battery is in stock at the makers' own stores we track. This page compares what a kWh costs from each maker, for one battery, one with a heater, and a pack.",
        "filter": "all",
        "table_heading": "Every rack battery listing we track, ranked by $/Wh",
        "sections": [
            ("Price per kWh by maker", []),
            ("What the price per kWh leaves out", [
                "<ul><li><b>Warranty.</b> Eco-Worthy and SunGoldPower's two SG models are covered for 10 years, LiTime and Vatrer for 5. A battery that costs a little more per kWh and is covered twice as long can be the cheaper one. Our 12V site divides price by warranty years in its <a href=\"https://12vlifepo4battery.com/lifepo4-battery-warranty/#warranty-adjusted\">warranty value tables</a>, rack batteries included.</li>"
                "<li><b>The part you can use.</b> These prices divide by the full 5.12kWh on the label. If you plan on 80% of it and lose 15% in the inverter, you get about 3.5kWh out of each battery, so each kWh you use costs about 1.5 times the figure here.</li>"
                "<li><b>Everything around the battery.</b> The inverter, rack and electrician can cost more than the batteries do. <a href=\"/server-rack-battery-vs-powerwall-cost/\">Rack bank vs Powerwall</a> adds up the whole bill.</li></ul>",
                "<p>Down to two or three names? <a href=\"/eco-worthy-cubix100-vs-litime-comflex/\">Cubix100 vs ComFlex vs SG48100P</a> and <a href=\"/vatrer-vs-eco-worthy-server-rack-battery/\">Vatrer vs Eco-Worthy</a> compare the specs behind the price.</p>",
            ]),
        ],
        "faqs": [
            ("What is a good price per kWh for a server rack battery?",
             "Anything at or below today's median of ${medppw} per watt-hour, which is the middle of the {n} listings we track. The cheapest {cheap_stk} is ${minppw}. Multiply either by 1,000 for the price per kWh."),
            ("Is a pack of two or four cheaper per kWh?",
             "Check the maker table on this page, which shows today's price per kWh for one battery and for the maker's own packs."),
            ("Is $/kWh the same as $/Wh?",
             "Yes. The price per kWh is the price per watt-hour times 1,000, so $0.200 per watt-hour is $200 per kWh."),
        ],
        "related": ["eco-worthy-cubix100-vs-litime-comflex", "48v-100ah-server-rack-battery", "10kwh-battery-bank"],
    },
    {
        "slug": "server-rack-battery-vs-powerwall-cost",
        "updated": "2026-12-29",
        "title": "Server Rack Bank vs Powerwall: A Line-by-Line Cost Breakdown",
        "desc": "Three server rack batteries against one installed Powerwall 3: today's parts bill line by line, two published install prices, and what the rack price leaves out.",
        "h1": "Server Rack Batteries vs a Powerwall: What Each Really Costs",
        "blurb": "Three rack batteries plus an inverter against one installed Powerwall 3, line by line.",
        # The lede, the bill and the first FAQ are computed: see "server rack
        # guides" in content_compare.py.
        "lede": "Current rack prices are unavailable, so there is no parts bill today. One Powerwall 3 delivers 13.5kWh and costs about $13,473 installed by EnergySage's estimate, or $15,300 to $16,200 by SolarReviews', before incentives. For a rack bank you also supply the inverter, the rack and the electrician.",
        "filter": "wh4800_5600",
        "stats": False,
        "table_heading": "Single rack batteries you could build it from, ranked by $/Wh",
        "sections": [
            ("The two bills, line by line", []),
            ("What the rack price leaves out", [
                "<ul><li><b>The house side.</b> The parts figure has no transfer switch or backup panel, breakers, wiring, permit or labor in it, and a rack bank needs all of them. SolarReviews puts the labor in a Powerwall install at about $6,100. Get that quote before you compare the two prices.</li>"
                "<li><b>Inverter power.</b> A cheap inverter may run a few circuits where a Powerwall runs most of a house. Compare the continuous watts, not just the price.</li>"
                "<li><b>One company to call.</b> A Powerwall has one 10-year limited warranty, and <a href=\"https://energylibrary.tesla.com/docs/Public/EnergyStorage/Powerwall/General/Warranty/en-us/Powerwall-Warranty-EN.pdf\" rel=\"nofollow noopener\">Tesla's terms</a> promise 70% of its 13.5kWh at ten years, with conditions. One of them: if it stays offline for a long time or isn't registered, Tesla may cover it for only four years. With a rack bank, the battery and the inverter each have their own warranty.</li></ul>",
            ]),
            ("Who should pick which", [
                "<p><b>Pick the rack</b> if you can do some of the work or already have an electrician, and you want to add storage later. A fourth battery costs the price of one battery.</p>",
                "<p><b>Pick the installed battery</b> if you want one quote, one app and someone else to pull the permit.</p>",
                "<p>Plenty of people land in between: they buy the batteries and inverter themselves and pay an electrician for the house side. Before you do, check <a href=\"/where-to-install-server-rack-battery/\">where a rack battery is allowed to go</a> and <a href=\"/server-rack-battery-ul-listing/\">which UL listing your inspector wants</a>. Want a tidier box without the installed price? See <a href=\"/server-rack-vs-wall-mount-battery/\">rack vs wall mount</a>.</p>",
                "<p class='note'>Sources, read December 29, 2026: <a href=\"https://www.energysage.com/energy-storage/best-home-batteries/tesla-powerwall-battery-complete-review/\" rel=\"nofollow noopener\">EnergySage's Powerwall 3 review</a>, updated May 15, 2026 ($13,473 typical installed cost before incentives, 13.5kWh), Tesla's US limited warranty, effective May 6, 2026, read December 30, and <a href=\"https://www.solarreviews.com/blog/is-the-tesla-powerwall-the-best-solar-battery-available\" rel=\"nofollow noopener\">SolarReviews</a> ($15,300 to $16,200 before taxes and incentives, about $6,100 of it labor). Rack battery prices are live. The inverter range is our own planning figure.</p>",
            ]),
        ],
        "faqs": [
            ("How much cheaper is a rack bank than a Powerwall?",
             "Current rack prices are unavailable, so there is nothing to compare today. One Powerwall 3 costs about $13,473 installed by EnergySage's estimate, or $15,300 to $16,200 by SolarReviews', before incentives."),
            ("Does a rack bank work with solar like a Powerwall does?",
             "Yes, with a hybrid inverter. It charges from solar, keeps your chosen circuits on in an outage and saves daytime power for the evening."),
            ("Can a rack bank be permitted and inspected?",
             "Often, yes. Most inspectors look for a UL 9540 listing that covers the battery and the inverter together, so ask your building department which listing it accepts before you buy."),
        ],
        "related": ["server-rack-battery-price-per-kwh", "home-energy-storage", "eco-worthy-cubix100-vs-litime-comflex"],
    },
    {
        "slug": "server-rack-battery-for-off-grid-solar",
        "updated": "2026-12-29",
        "title": "Server Rack Batteries for Off-Grid Solar: Sizing from Winter Sun, Priced Live",
        "desc": "Off-grid rack banks are sized from daily use, autonomy days and the worst month's sun - not outage hours. Module counts and live battery costs, refreshed {date}.",
        "h1": "Server Rack Batteries for Off-Grid Solar: Counts, Cost and Winter Sun",
        "blurb": "Battery counts, winter solar and today's cost for a cabin, a full-time home and a homestead.",
        "lede": "Counting in 5.12kWh batteries, a small cabin that takes 5kWh a day from the bank needs about <b>three</b>, a full-time home at 10kWh about <b>five</b>, and a homestead at 15kWh about <b>eight</b>. That covers two days without sun. If the 10kWh is what the house itself uses, plan on six, because the inverter loses some. The solar array then has to refill a day's use in your darkest month. Below: what each size costs today, with and without heaters, and how to size the panels that go with it.",
        "filter": "wh4800_5600",
        "stats": False,
        "table_heading": "Single rack batteries for an off-grid bank, ranked by $/Wh",
        "sections": [
            # the priced bank table is computed: _offgrid_banks in content_compare.py
            ("What each size costs today", [
                "<p>The count is your daily use times two days, divided by 0.8 so a normal day never empties the bank, then by what one battery stores and rounded up. Most of these store 5.12kWh. The inverter, panels and rack are extra. On the grid and only planning for outages? <a href=\"/home-energy-storage/\">Rack batteries for home storage</a> covers that.</p>",
            ]),
            ("The winter rule: the array must refill a day, in the worst month", [
                "<p>A bank sized perfectly still fails in December if the array cannot replace a day's use in a short winter day. The planning rule: <b>array kW ≈ daily kWh ÷ worst-month peak sun hours</b>. A home that uses 10kWh a day under 2.5 winter sun hours needs at least a 4kW array to break even on an average December day, and that is with nothing lost on the way. With 12% lost in the inverter and 15% in the panels, wiring and charging, it is about 5.35kW (10 ÷ 0.88 ÷ 0.85 ÷ 2.5), before any reserve for storms. That is why off-grid systems are designed array-first and bank-second, and why the table above stops at two days: beyond that, a small generator run a few hours per storm is almost always cheaper than the extra modules and panels that would replace it. Size the bank for weather, the array for the season, and let the generator cover the tail. The <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">LiFePO4 runtime and sizing calculator</a> runs this check for you: set it to 48V, list your loads and enter your panel watts and winter sun hours.</p>",
                "<ul><li><b>Daily cycling is the economic case for this format:</b> at one cycle a day, 4,000 rated cycles is about 11 years of use on paper. Batteries also age with time and heat, so read the warranty years next to the $/Wh the table sorts by.</li><li><b>Closed-loop communications matter more off-grid:</b> with no grid to fall back on, the inverter must charge exactly as the BMS directs; check your inverter on our <a href=\"/inverter-compatibility/\">compatibility guide</a> before you order.</li><li><b>Cold sheds need heat:</b> a bank in an unheated outbuilding cannot charge below freezing. Eco-Worthy, SunGoldPower and Vatrer each sell a self-heating version, and every battery in the bank needs it. In a heated space you'd be paying for nothing.</li></ul>",
            ]),
            ("Before you order a bank", [
                "<ul><li><b>Check the parallel limit.</b> LiTime allows 16 ComFlex batteries in one bank. SunGoldPower's manuals allow 63 of the SG48100P and 32 of the heated SGH48100T. Vatrer's pages allow 10 of any of its four rack models. Eco-Worthy's pages allow 32 of the Cubix100, after an update to its battery software and app, and 32 of the heated Cubix100 Pro V3.</li>"
                "<li><b>Price the packs.</b> SunGoldPower sells the same two models in twos and fours. The <a href=\"/server-rack-battery-price-per-kwh/\">price per kWh</a> page shows whether a pack saves you anything today.</li>"
                "<li><b>Buy one model, all at once.</b> A bank should be the same battery repeated. A different brand added later won't share the load evenly.</li>"
                "<li><b>Check the room.</b> Eight 5.12kWh batteries hold 40.96kWh, just over the 40kWh the model building code allows in a basement or utility room. A garage or outbuilding gets 80kWh. See <a href=\"/where-to-install-server-rack-battery/\">where a rack battery can go</a>.</li></ul>",
                "<p>Know your loads in watts instead of kWh a day? The <a href=\"/how-many-server-rack-batteries/\">rack battery calculator</a> starts from those.</p>",
            ]),
        ],
        "faqs": [
            ("How many server rack batteries do I need for off-grid solar?",
             "Batteries = daily kWh × days without sun ÷ 0.88 for the inverter ÷ 0.8 usable share ÷ 5.12kWh each, rounded up. A home that uses 10kWh a day and wants two sunless days needs six. If the 10kWh is already measured at the battery, skip the 0.88 and it is five. Measure your daily use first, because everything else multiplies it."),
            ("Can server rack batteries run a home completely off-grid?",
             "Yes - that is a standard use of the format: rack modules plus an off-grid or hybrid inverter and a correctly sized array. The constraints are system design, not the batteries: the array must replace a day's use in the worst month's sun, and the inverter must be an off-grid-capable model paired (ideally closed-loop) with the modules."),
            ("Do I need self-heating rack batteries for an off-grid cabin?",
             "Only if the bank will sit somewhere that drops below freezing while it needs to charge - an unheated shed or garage in a northern winter. LiFePO4 cannot accept a charge below 0°C without damage, so off-grid solar (which charges whenever the sun shines, cold or not) is exactly the case self-heating models exist for. In a heated utility space, standard modules are the cheaper $/Wh."),
        ],
        "related": ["home-energy-storage", "how-many-server-rack-batteries", "10kwh-battery-bank"],
    },
    {
        "slug": "rack-battery-winter-heating-guide",
        "updated": "2026-12-08",
        "title": "Heated Server Rack Batteries: When Self-Heating Is Worth the Premium",
        "desc": "A rack battery can discharge in deep cold but must never charge below freezing. Which installs actually need a self-heating module, what the heater costs in $/Wh, and the free alternatives - priced live.",
        "h1": "Heated Server Rack Batteries: Pay for the Heater Only If Your Bank Gets Cold",
        "blurb": "Self-heating modules solve exactly one problem - charging below freezing. The location test that decides if you have it, and what the fix costs per Wh.",
        "lede": "The table reports nameplate capacity per listing. A 5.12kWh module can be sold individually or as part of a bundle, so a two-module listing shows 10.24kWh and a four-module listing shows 20.48kWh. The winter problem is narrower and sharper: <b>a LiFePO4 battery must not accept a charge below 0°C / 32°F</b>, and a solar-fed bank in an unheated building is offered a charge precisely on cold, bright mornings. Self-heating modules - tracked here from two brands, SunGoldPower's SGH48100T line and Vatrer's heated rows - exist for that one moment. Across the {n} tracked listings, prices run from <b>${minppw}/Wh</b>; this guide prices the heater against its alternatives so you only buy it when your building actually demands it.",
        "filter": "all",
        "table_heading": "Every tracked rack module - the heated rows sit among their standard siblings, ranked by $/Wh",
        "sections": [
            ("What a self-heating module actually does", [
                "<p>Inside a self-heating module, heating elements sit against the cells and the BMS runs a strict sequence when a charge is offered at low temperature: <b>warm first, charge second</b>. Incoming charge energy (from the inverter or array) is diverted to the heaters until the cells cross a safe threshold - typically a few degrees above freezing - and only then does charging current reach the cells. Two honest costs follow: the warm-up energy is not stored (on a very cold morning it is a real slice of a small winter array's output), and the first charge of the day starts late by the warm-up time. What the heater buys is the thing no setting can substitute for: a bank that can accept winter sun in an unheated space without plating lithium onto its cells and permanently spending capacity.</p>",
                "<p>Note what self-heating is <i>not</i>: it does not keep the bank warm around the clock (that would drain it), it does not improve cold <i>discharge</i> capacity, and it does not help a bank that lives somewhere warm. It is a charge-gate, opened on cold mornings - which is why the decision below is about your building, not your climate zone in the abstract.</p>",
            ]),
            ("The location test: do you actually need it?", [
                "<table><thead><tr><th>Where the bank lives</th><th>Winter reality</th><th>Verdict</th></tr></thead><tbody>"
                "<tr><td>Heated basement, utility room, conditioned garage</td><td>Bank stays above freezing all winter</td><td><b>Skip the heater.</b> Standard modules at the table's floor are the rational buy; the heating premium buys a feature that never runs</td></tr>"
                "<tr><td>Attached unheated garage, mild-winter region</td><td>Dips near freezing on the coldest nights; solar charging is a daytime event as the space warms</td><td><b>Judgment call.</b> A BMS with low-temperature charge cutoff (verify it on the product page) protects the bank by refusing frozen charges - you lose some cold-morning charging, not the battery</td></tr>"
                "<tr><td>Detached shed, barn, off-grid cabin - northern winter</td><td>Bank sits below freezing for weeks and the array offers charge whenever the sun appears</td><td><b>Buy the heated module, or move the bank.</b> This is the exact install self-heating exists for; the alternative is an insulated, heated battery space</td></tr>"
                "</tbody></table>",
                "<p>The middle row is where most buyers over-buy. A low-temp cutoff and a heater solve different problems: the cutoff <i>protects</i> (no charge until the bank warms on its own), the heater <i>enables</i> (charge now, warmed by the charge itself). Grid-backed banks in a garage can usually afford to wait for warmth - the grid covers the gap. Off-grid banks cannot: a refused charge on the one sunny day in a storm week is a generator run, which is why our <a href=\"/server-rack-battery-for-off-grid-solar/\">off-grid rack guide</a> treats heating as a first-order spec for unheated installs.</p>",
            ]),
            ("What the heater costs, in the table's own numbers", [
                "<p>Read the premium within each brand, single-module rows only (the 2- and 4-pack bundle rows in the feed carry bundle prices and read artificially high on $/Wh). On today's table, Vatrer's heated rows sit roughly <b>$80–$140 above its standard rows</b> of the same module, and SunGoldPower's self-heating SGH48100T sits about <b>$54 above</b> the standard SG48100P - in $/Wh terms, a premium on the order of one to three cents per watt-hour for the heater. Against the alternatives, that is cheap insurance where it is needed: insulating and heating a battery closet is a build project plus a permanent parasitic load, and relocating a bank indoors is free only if the indoor space, the wire run and the household all agree to it.</p>",
                "<ul><li><b>You pay for it on every battery:</b> a bank of four needs four heaters, because every battery in it faces the same cold morning. One heated battery won't warm the rest of the rack.</li><li><b>Mixing heated and standard modules</b> in one cold bank defeats the purpose - the standard modules still cannot charge frozen. A cold bank is all-heated, or heated by its room.</li><li><b>Check the trigger, not just the badge:</b> confirm on the product page that the model's heating is automatic and BMS-controlled (some implementations differ in the temperature at which heating engages), and that your inverter's charge current comfortably covers the warm-up draw plus charging.</li></ul>",
                "<p>Decided you need it? The heated rows are identifiable in the table by name, and the <a href=\"/server-rack-battery-price-per-kwh/\">$/kWh league table</a> shows where they sit against the whole market. Decided you don't? You just saved the premium on every module in the bank - spend the attention instead on the <a href=\"/inverter-compatibility/\">inverter pairing</a>, which matters in every season.</p>",
            ]),
        ],
        "faqs": [
            ("Can a server rack battery charge below freezing?",
             "A standard LiFePO4 module must not: charging below 0°C / 32°F plates lithium and permanently costs capacity, which is why protected BMS units refuse the charge. Self-heating modules are the exception - they warm their cells with incoming charge energy before accepting it. Discharging in the cold is fine for both types, with reduced capacity until the bank warms."),
            ("Which server rack batteries are self-heating?",
             "In the catalog tracked here, two brands field them: SunGoldPower's SGH48100T line and Vatrer's heated 100Ah rows, both identifiable by name in the live table. On today's prices the heating premium runs roughly $54–$140 per module over the same brand's standard module - the table shows the current figures."),
            ("Is a self-heating rack battery worth it in a garage?",
             "Only if the garage actually drops below freezing while the bank needs to charge. In a heated or attached garage in a mild-winter region, a standard module with low-temperature charge cutoff is usually enough - it refuses the rare frozen charge and loses a morning, not the battery. In an unheated detached building in a northern winter, especially off-grid, self-heating is the difference between a bank that works all winter and one that sits protected but empty."),
        ],
        "related": ["server-rack-battery-for-off-grid-solar", "inverter-compatibility", "48v-100ah-server-rack-battery"],
    },
],
"24vlifepo4battery.com": [
    {
        "slug": "price-per-watt-hour",
        "updated": "2026-12-08",
        "title": "Price per Watt-Hour ($/Wh) Explained: Comparing 24V Batteries Honestly",
        "desc": "Why $/Wh is the only fair way to compare 24V LiFePO4 batteries of different sizes - with the live 24V table as the worked example, refreshed {date}.",
        "h1": "Price per Watt-Hour: The One Number That Compares 24V Batteries Fairly",
        "blurb": "A $350 battery can be worse value than a $1,080 one. $/Wh is why - the method behind every table on this site.",
        "lede": "Batteries are sold by sticker price and amp-hours, and both mislead: a 50Ah pack and a 230Ah pack are not comparable until you price the energy itself. <b>Price per watt-hour ($/Wh) = price ÷ watt-hours stored.</b> Across the {n} 24V models tracked here, stored energy currently runs from <b>${minppw}/Wh</b> ({cheap_brand}) to ${maxppw}/Wh, with a median of ${medppw}/Wh. This page shows how the number is computed, where it settles arguments, and where it stops being the deciding factor.",
        "filter": "all",
        "table_heading": "The live 24V table - every model priced per watt-hour",
        "sections": [
            ("The arithmetic, on real rows", [
                "<p>Take the two ends of today's table. The cheapest stored energy is the <b>{cheap_title}</b> at {cheap_price} - {cheap_cap}, which is ${cheap_ppw}/Wh. A compact 50Ah trolling pack stores 1,280Wh. Its sticker is lower, but it usually costs more per watt-hour, because small cases carry the same BMS, terminals and shipping as big ones spread over fewer watt-hours. The table below shows how much more at each size today. Same chemistry, same voltage - the $/Wh column is the difference between buying a battery and buying energy.</p>",
                "<p>The conversion is always the same: watt-hours = volts × amp-hours, using nominal LiFePO4 voltage (25.6V for a '24V' battery). A 100Ah pack is 2,560Wh whether the listing shouts the Ah or hides it. $/kWh, used on our sister trackers for home storage, is the identical number × 1,000 - ${minppw}/Wh is the same fact as the cheapest row's $/kWh column.</p>",
            ]),
            ("Where $/Wh settles the argument - and where it doesn't", [
                "<ul><li><b>Same size, different brands:</b> $/Wh is a pure price fight. Two 100Ah packs store identical energy; the cheaper $/Wh is simply the cheaper battery.</li><li><b>Different sizes:</b> $/Wh tells you what the extra capacity costs. If a 230Ah pack prices energy 20% below a 100Ah pack, you are paying a 20% premium for the smaller case's convenience - sometimes worth it, now at least visible.</li><li><b>Bundles:</b> multi-packs appear in the table at their bundle price with the bundle's total energy. A 2-pack whose $/Wh beats the single unit is a real discount; one that doesn't is packaging.</li></ul>",
                "<p>What $/Wh does <i>not</i> price: the BMS continuous discharge rating (a trolling motor or inverter cares deeply), self-heating and low-temperature protection, Bluetooth monitoring, case format (a Group 31 drop-in vs a plain box), and warranty length. The method on this site is deliberate: rank by $/Wh so the price of energy is never hidden, then read the row's own product page for the features that justify a premium. A battery 15% above the median $/Wh with the heating and monitoring you need is a better buy than the table-topper without them.</p>",
            ]),
            ("Why this site exists", [
                "<p>Maker listings lead with sale prices and amp-hours because both flatter the product. A tracker that recomputes every listing into $/Wh - from the makers' own stores, refreshed several times a day, with no ratings invented and no placement sold - turns a marketing page back into a price list. The full method, including how capacities are verified and what happens when a feed goes stale, is on the <a href=\"/about/\">about page</a>. The same method runs on our sister trackers for <a href=\"https://12vlifepo4battery.com/\">12V</a>, <a href=\"https://48vlifepo4battery.com/\">48V</a> and <a href=\"https://serverrackbatteries.com/\">server rack</a> batteries.</p>",
            ]),
        ],
        "faqs": [
            ("How do I calculate price per watt-hour?",
             "Divide the price by the battery's watt-hours. Watt-hours = nominal volts × amp-hours: a 24V (25.6V nominal) 100Ah battery stores 2,560Wh, so a $520 price is $520 ÷ 2,560 = $0.203/Wh. Every row on this site has the math already done."),
            ("What is a good $/Wh for a 24V LiFePO4 battery?",
             "It moves with maker pricing, so this page quotes the live range instead of a fixed benchmark: currently ${minppw}/Wh at the low end and a ${medppw}/Wh median across {n} tracked models. In general the 100Ah to 230Ah classes price energy lowest; compact 50–60Ah packs cost more per watt-hour."),
            ("Is $/Wh the same as $/kWh?",
             "Yes - $/kWh is $/Wh × 1,000. Home-storage shoppers usually see $/kWh (a 5.12kWh module at $0.170/Wh is $170/kWh); smaller batteries are easier to compare in $/Wh. Both columns are shown in every table here."),
        ],
        "related": ["24v-100ah-lifepo4-battery", "how-to-choose-24v-lifepo4-battery", "24v-230ah-lifepo4-battery"],
    },
    {
        "slug": "how-to-choose-24v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "How to Choose a 24V LiFePO4 Battery: Size, BMS, Cold Weather, $/Wh",
        "desc": "A decision-order guide to buying a 24V LiFePO4 battery: confirm 24V is your voltage, size in watt-hours, check the BMS rating, then let $/Wh rank the survivors.",
        "h1": "How to Choose a 24V LiFePO4 Battery",
        "blurb": "Four decisions in the right order: voltage fit, watt-hour sizing, BMS discharge rating, cold-weather features - then price per watt-hour ranks what's left.",
        "lede": "Most bad battery purchases are order-of-operations errors: shoppers compare prices before confirming the battery fits the system. Work these four checks in order and the field narrows fast. Step 3 names the cheapest battery that can carry each common load, and the last table ranks the 15 cheapest 24V models, currently from <b>${minppw}/Wh</b> up. Prices refreshed {date}.",
        "filter": "top15",
        "table_heading": "The 15 cheapest 24V batteries per watt-hour right now",
        "sections": [
            ("Step 1 - confirm 24V is actually your voltage", [
                "<p>24V is a means to an end: it halves the current of a 12V system at the same wattage, so the cable can be thinner, which is why it owns three niches - <b>24V trolling motors</b> (the 70 and 80 lb class; 101 and 112 lb motors <a href=\"/24v-vs-36v-trolling-motor-battery/\">need 36V</a>), <b>mid-size inverters</b> (roughly 1,500–3,000W, where 12V currents get unwieldy), and <b>24V vehicle systems</b> (trucks, some RVs and military/commercial platforms). If your motor is a 12V or 36V model, or your inverter is a 48V hybrid, no 24V battery belongs in the cart - our sister trackers cover <a href=\"https://12vlifepo4battery.com/\">12V</a> and <a href=\"https://48vlifepo4battery.com/\">48V</a> instead. If you already own 12V packs, the <a href=\"/series-vs-native-24v/\">series vs native 24V guide</a> covers building 24V from pairs.</p>",
            ]),
            ("Step 2 - size in watt-hours, not amp-hours", [
                "<p>Watt-hours are what your loads consume: watts × hours. A 70 lb 24V trolling motor flat out pulls 42A, about 1,075W - a 100Ah pack (2,560Wh) is roughly two hours at that draw, and far longer at the slower speeds most fishing is done at (the <a href=\"/24v-trolling-motor-battery-runtime-calculator/\">trolling motor runtime calculator</a> works it for your motor). An RV running lights, fans, a fridge and device charging might use 1,500–2,500Wh a day, which is why the 230Ah class (5,888Wh) exists. For CPAP, verify equipment compatibility and backup power separately using the <a href=\"/24v-battery-for-cpap/\">24V CPAP battery page</a>. LiFePO4 can use 80–100% of its rating (unlike lead-acid's ~50%), so size to your real daily number plus a weather margin, not to double it. To size a 24V bank from a whole list of loads, with the solar to refill it, use the <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">LiFePO4 runtime and sizing calculator</a> and set it to 24V.</p>",
                "<ul><li><b>50–60Ah (1,280–1,536Wh):</b> a morning of trolling, portable power, tight battery boxes.</li><li><b>100Ah (2,560Wh):</b> the default - full-day trolling, weekend RV loads, small solar banks.</li><li><b>200–230Ah (5,120–5,888Wh):</b> multi-day off-grid, trucks and cabins, one-case banks.</li></ul>",
            ]),
            ("Step 3 - the BMS rating is a hard gate, not a feature", [
                "<p>Every LiFePO4 battery's BMS caps its continuous discharge current. Your biggest load must fit under it: an 80 lb trolling motor flat out (56A) or a 2,000W inverter at full output (about 107A with its own losses, once the battery runs low) can trip a 50A BMS no matter how good the battery's $/Wh is. Leave extra room for start-up surges. This is the one spec where the cheapest row in the table can simply be wrong for your system, so the next table matches the load to the rating for you. For other inverter sizes, see <a href=\"/what-size-inverter-for-24v-lifepo4-battery/\">what size inverter a 24V battery can run</a>.</p>",
            ]),
            ("Step 4 - cold weather and monitoring, then $/Wh", [
                "<p>Two features separate otherwise-identical rows. <b>Low-temperature charge protection</b> (a BMS cutoff that refuses charging below freezing) is the minimum for any battery that will charge outdoors in winter; <b>self-heating</b> goes further and warms the cells so charging can proceed - the heated rows in the table name it in their titles. <b>Bluetooth monitoring</b> ends state-of-charge guesswork, the most common complaint about budget packs. With voltage, size, BMS and weather features settled, rank the survivors by $/Wh and buy the top row - that is exactly the order the table below is sorted in.</p>",
            ]),
        ],
        "faqs": [
            ("What size 24V LiFePO4 battery do I need?",
             "Work in watt-hours: add up watts × hours for everything the battery must run. The classes tracked here are 50–60Ah (1,280–1,536Wh) for a morning of trolling or portable use, 100Ah (2,560Wh) as the full-day default, and 200–230Ah (5,120–5,888Wh) for multi-day off-grid and truck/RV banks."),
            ("Can I use a 24V battery with a 12V trolling motor or inverter?",
             "No. Voltage classes must match: a 24V battery needs a 24V motor, charger and inverter. Feeding 24V into 12V equipment damages it, and a 12V charger cannot charge a 24V battery."),
            ("Do I need a heated 24V battery?",
             "Only if the battery will be charged below freezing - early-season fishing, winter RV use, unheated cabins. Low-temperature charge protection (a cutoff) is the minimum; self-heating models can actually charge in the cold. Indoors or in mild climates, skip the premium."),
        ],
        "related": ["24v-100ah-lifepo4-battery", "series-vs-native-24v", "charging-24v-lifepo4-battery"],
    },
    {
        "slug": "charging-24v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "24V Lithium Battery Charger Guide: Charging a 24V LiFePO4 Battery Correctly",
        "desc": "The charge profile a 25.6V LiFePO4 pack actually wants - 29.2V absorption, no equalization - and which chargers deliver it: dedicated 24V, MPPT solar, DC-DC and onboard marine.",
        "h1": "Charging a 24V LiFePO4 Battery, Correctly",
        "blurb": "29.2V absorption, no equalization, no 12V charger. The settings and charger types that charge a 25.6V pack fully without shortening its life.",
        "lede": "A 24V LiFePO4 battery (25.6V nominal, eight cells) wants one thing from a charger: a lithium profile that tops out at <b>29.2V</b> and never runs an equalization stage. Get that right and the battery charges fully and lasts its rated cycles; get it wrong and the usual symptom is a pack that quietly stops at 80%. This guide covers the settings and the four charger types that deliver them. Battery prices referenced are the live ones on this site, refreshed {date}.",
        "filter": None,
        "ctx_filter": "all",
        "sections": [
            ("The numbers a 25.6V pack charges at", [
                "<table><thead><tr><th>Stage</th><th>Setting</th><th>Notes</th></tr></thead><tbody>"
                "<tr><td>Absorption / charge voltage</td><td class='num'>29.2V</td><td>14.6V per 12V-equivalent × 2; some makers specify 28.8–29.2V - the product page wins</td></tr>"
                "<tr><td>Float (if used)</td><td class='num'>27.2V or off</td><td>LiFePO4 does not need float; many lithium profiles disable it</td></tr>"
                "<tr><td>Equalization</td><td class='num'>OFF, always</td><td>Equalization voltages overcharge lithium and trip the BMS</td></tr>"
                "<tr><td>Charge current</td><td class='num'>0.2C–0.5C typical</td><td>20–50A for a 100Ah pack; the maker's max charge current is the ceiling</td></tr>"
                "<tr><td>Low-temperature charging</td><td class='num'>Not below 0°C / 32°F</td><td>Unless the pack is self-heating; protected BMS units refuse the charge</td></tr>"
                "</tbody></table>",
                "<p>Why 29.2V: each LiFePO4 cell charges to 3.65V, and eight in series is 29.2V. A charger that stops at lead-acid 24V settings (about 28.8V absorption is close, but gel/AGM profiles with temperature compensation and equalization are not) leaves capacity on the table or abuses the pack - the lithium profile exists precisely to avoid both.</p>",
            ]),
            ("The four ways a 24V pack gets charged", [
                "<ul><li><b>Dedicated 24V LiFePO4 charger</b> (shore power): the simplest correct answer for boats and garages. Pick one with a lithium profile and a current rating near 0.2–0.5C of your pack.</li><li><b>Solar MPPT controller:</b> set battery type to lithium/user and enter the voltages above; the controller must be rated for a 24V battery bank (most mid-size MPPTs auto-detect 12/24V - confirm before wiring panels).</li><li><b>DC-DC charger from a vehicle:</b> trucks and RVs charging from an alternator need a 24V-output DC-DC unit with a lithium profile; a bare alternator connection is not a charge profile.</li><li><b>Onboard marine charger:</b> multi-bank chargers charge each bank at its own voltage - a 24V trolling bank needs a 24V bank output, not a tap across a series pair.</li></ul>",
            ]),
            ("The series-pair trap", [
                "<p>If your '24V battery' is actually two 12V batteries in series (see the <a href=\"/series-vs-native-24v/\">series vs native guide</a>), charging has an extra rule: charge the pair as a 24V bank with a 24V lithium charger, or charge each 12V battery individually - but do not leave one charger on one battery of a working pair, which unbalances them. A battery balancer across the pair keeps the two halves at the same state of charge over time. Native 24V packs sidestep all of this: one case, one BMS, one 29.2V charge.</p>",
                "<p>Storage, briefly: LiFePO4 stores best near 50–70% charge, disconnected or with loads off, and self-discharges slowly. A pack put away full in a hot space ages fastest; a pack put away at half charge in a cool one barely notices the season.</p>",
            ]),
        ],
        "faqs": [
            ("Can I charge a 24V LiFePO4 battery with a 12V charger?",
             "No. A 12V charger tops out around 14.6V - half of what a 25.6V pack needs. You need a 24V charger with a lithium profile (29.2V absorption), an MPPT controller set for a 24V lithium bank, or a 24V DC-DC charger."),
            ("What voltage should I charge my 24V LiFePO4 battery to?",
             "29.2V absorption (3.65V per cell × 8) is the standard full-charge setting; some makers specify 28.8V. Float is optional at about 27.2V or off entirely, and equalization must be disabled."),
            ("Will my old lead-acid charger work on a 24V lithium battery?",
             "Only if it has a true lithium profile. Lead-acid profiles with equalization or aggressive temperature compensation can overcharge lithium and trip the BMS; an absorption near 28.8–29.2V with no equalization is the requirement, and most basic lead-acid chargers cannot guarantee it."),
        ],
        "related": ["series-vs-native-24v", "how-to-choose-24v-lifepo4-battery", "24v-100ah-lifepo4-battery"],
    },
    {
        "slug": "series-vs-native-24v",
        "updated": "2026-12-08",
        "title": "Native 24V Battery vs Two 12V in Series: Which 24V Setup Is Better?",
        "desc": "One 25.6V pack with one BMS, or two 12.8V packs wired in series? Balance, charging, cost and failure modes compared - with live prices for the native 100Ah class.",
        "h1": "24V Two Ways: One Native Battery, or Two 12V Batteries in Series?",
        "blurb": "The same 25.6V from one case or two. What actually differs: balancing, charging, cost per Wh and what happens when one half ages faster.",
        "lede": "Every 24V system starts with this fork: buy a <b>native 24V battery</b> (eight cells, one BMS, one case) or wire <b>two 12V batteries in series</b> (the amp-hours stay the same, the voltage doubles). Both are legitimate; they differ in balance management, charging discipline and failure behavior. The first table adds up what each route costs today, parts included. The last one lists every native 24V 100Ah battery we track, currently from <b>${minppw}/Wh</b>. Prices refreshed {date}.",
        "filter": "picks:series-vs-native-24v",
        "table_heading": "Native 24V 100Ah batteries - the one-case option, priced live",
        "sections": [
            ("What series wiring actually does", [
                "<p>Two 12V 100Ah batteries in series make a 24V 100Ah battery: 25.6V nominal, 2,560Wh - identical energy to the native packs in the table. Amp-hours do <i>not</i> add in series (they add in parallel). The catch is that you now own two BMS units and two cell groups that must stay at the same state of charge. If one half drifts - and halves always drift a little - the weaker half limits the whole bank and ages faster, which widens the drift. A <b>battery balancer</b> (a small device wired across the pair) bleeds charge from the fuller half to the emptier one and is close to mandatory for a series pair you intend to keep for years.</p>",
            ]),
            ("The honest scorecard", [
                "<table><thead><tr><th>Question</th><th>Native 24V</th><th>Two 12V in series</th></tr></thead><tbody>"
                "<tr><td>Balancing</td><td>One BMS watches all 8 cells</td><td>Two BMS units; add a balancer to keep halves matched</td></tr>"
                "<tr><td>Charging</td><td>One 24V lithium charger, done</td><td>Charge as a 24V bank or each battery separately; never one half alone (<a href=\"/charging-24v-lifepo4-battery/\">charging guide</a>)</td></tr>"
                "<tr><td>Flexibility</td><td>24V only, forever</td><td>Split back into two 12V batteries for other jobs</td></tr>"
                "<tr><td>Weight handling</td><td>One ~50 lb case for 100Ah</td><td>Two ~25 lb cases - easier to place in tight boats</td></tr>"
                "<tr><td>Failure mode</td><td>One failure, whole bank down</td><td>One weak half drags the bank; either battery can be replaced alone</td></tr>"
                "<tr><td>Model limits</td><td>No series question to ask</td><td>Confirm both models allow series wiring - some budget 12V packs are parallel-only</td></tr>"
                "</tbody></table>",
            ]),
            ("The cost comparison, and a verdict by situation", [
                "<p>Price is only half of it, and it moves with every sale. For more 12V choices than the one priced above, see every <a href=\"https://12vlifepo4battery.com/12v-100ah-lifepo4-battery/\">12V 100Ah battery by $/Wh</a>, and check that the maker allows series wiring before you buy two.</p>",
                "<ul><li><b>New 24V trolling or inverter install, nothing owned yet:</b> native. One BMS, one charger, no balancer, no drift - the simple system wins.</li><li><b>You already own one good 12V battery:</b> series, with a matched twin (same brand, model and age) and a balancer. The first table shows what reusing it saves today.</li><li><b>Weight or space is split across two lockers:</b> series - two 25 lb cases go where one 50 lb case cannot.</li><li><b>Planning to grow to 48V later:</b> neither is a dead end. Four 12V batteries in series is one path. The LiTime and Redodo 24V models whose pages we read on December 29, 2026 are also rated for two in series (makers write it as 4P2S). Check your exact model, and buy the matching battery early, because makers want both halves alike.</li></ul>",
            ]),
        ],
        "faqs": [
            ("Do amp-hours add when batteries are in series?",
             "No. Series adds voltage, not amp-hours: two 12V 100Ah batteries in series are a 24V 100Ah battery storing 2,560Wh. Parallel wiring is the opposite - voltage stays, amp-hours add."),
            ("Can any two 12V LiFePO4 batteries be wired in series for 24V?",
             "No - the model must explicitly allow series connection (some budget packs are parallel-only), and the pair should be the same brand, model, capacity and age, charged to the same state before wiring. A battery balancer across the pair is strongly recommended."),
            ("Is a native 24V battery more expensive than two 12V batteries?",
             "Sometimes. The 12V 100Ah class is the industry's highest-volume size and often prices lower per watt-hour; two of them plus a balancer can beat a native 24V pack, or lose to it, depending on current prices. Both tables on this site and 12vlifepo4battery.com are refreshed several times a day - compare the live $/Wh before buying."),
        ],
        "related": ["charging-24v-lifepo4-battery", "24v-100ah-lifepo4-battery", "how-to-choose-24v-lifepo4-battery"],
    },
    {
        "slug": "litime-vs-eco-worthy-24v",
        "updated": "2026-12-08",
        "title": "LiTime vs Eco-Worthy 24V 100Ah LiFePO4: Matched Pair, Live $/Wh",
        "desc": "The same 2,560Wh from both brands: LiTime's {litime_n} tracked 24V 100Ah models vs Eco-Worthy's {eco_worthy_n} - maker-verified dimensions, BMS and cold-weather specs, priced live by $/Wh, refreshed {date}.",
        "h1": "LiTime vs Eco-Worthy 24V 100Ah: Same Energy, Different Bets",
        "blurb": "Both brands sell a 24V 100Ah / 2,560Wh battery. Eco-Worthy prices the energy lower; LiTime fields the deeper feature bench. Maker specs and live $/Wh settle it.",
        "lede": "This is the cleanest comparison in the 24V catalog: both brands sell a <b>24V 100Ah battery storing exactly 2,560Wh</b>, so price per watt-hour is a pure price fight - and right now it is not close. Eco-Worthy's 100Ah models start at <b>${eco_worthy_min_ppw}/Wh</b> ({eco_worthy_min_price}); LiTime's start at <b>${litime_min_ppw}/Wh</b> ({litime_min_price}). What LiTime's premium buys is choice: {litime_n} tracked 100Ah variants (base, Bluetooth, Victron-ready ComFlex, Group 31 drop-ins) against Eco-Worthy's {eco_worthy_n}. We sell neither brand; the specs below are from the makers' own product pages, checked November 22, 2026, and every price is the live feed, refreshed {date}.",
        "filter": "brand:LiTime+Eco-Worthy@ah90_115_native",
        "table_heading": "LiTime and Eco-Worthy 24V 100Ah batteries, ranked by $/Wh",
        "sections": [
            ("The matched pair, maker specs side by side", [
                "<table><thead><tr><th>Spec (maker pages, checked Nov 22, 2026)</th><th>LiTime 24V 100Ah (base)</th><th>Eco-Worthy 24V 100Ah Metal Case</th></tr></thead><tbody>"
                "<tr><td>Energy / nominal voltage</td><td>2,560Wh · 25.6V</td><td>2,560Wh · 25.6V</td></tr>"
                "<tr><td>Price / $/Wh (live feed)</td><td>{litime_min_price} · ${litime_min_ppw}/Wh</td><td>{eco_worthy_min_price} · ${eco_worthy_min_ppw}/Wh</td></tr>"
                "<tr><td>Dimensions</td><td>20.95 × 8.15 × 8.5 in - long and low</td><td>15.36 × 11.82 × 5.79 in - short, wide, flat metal case</td></tr>"
                "<tr><td>Weight</td><td>45.85 lb</td><td>Not stated on the maker's spec table</td></tr>"
                "<tr><td>BMS / max discharge</td><td>Built-in 100A BMS</td><td>Integrated BMS, 100±5A max charge/discharge</td></tr>"
                "<tr><td>Monitoring</td><td>None on the base model (Bluetooth is a separate variant)</td><td>Bluetooth 5.1 monitoring included</td></tr>"
                "<tr><td>Cold weather</td><td>No low-temp or heating feature on the base model</td><td>Low-temperature protection included (maker states charging stops below 20°F)</td></tr>"
                "<tr><td>Charge voltage</td><td>See the <a href=\"/charging-24v-lifepo4-battery/\">24V charging guide</a></td><td>29.2V max, per the maker's spec table</td></tr>"
                "<tr><td>Warranty (maker framing)</td><td>5 years</td><td>Up to 10 years</td></tr>"
                "</tbody></table>",
                "<p>The dimension row is the one shoppers miss: these batteries do <b>not</b> fit the same space. LiTime's base case is a long, low profile (20.95 in long); Eco-Worthy's metal case is nearly square and flat (15.36 × 11.82 in, under 6 in tall). Measure your battery box before the $/Wh gap decides for you - a battery that does not fit is not cheaper at any price. Eco-Worthy's second 100Ah model (in the table below) is a different case again: 16.3 × 8.46 × 10.24 in, 44.1 lb, Bluetooth with low-temperature protection.</p>",
            ]),
            ("What the price gap actually is", [
                "<p>At the live prices in the table, the base-model gap is the difference between {eco_worthy_min_price} and {litime_min_price} for identical stored energy - roughly a 30% premium for the LiTime badge at this capacity, or, read the other way, Eco-Worthy selling the same 2,560Wh at ${eco_worthy_min_ppw}/Wh against LiTime's ${litime_min_ppw}/Wh. Neither brand is crowned here: Eco-Worthy wins the $/Wh column today, and maker sales move these numbers several times a week, which is why this page prices the fight live instead of printing a verdict. The full method is on the <a href=\"/price-per-watt-hour/\">price-per-watt-hour page</a>.</p>",
                "<p>Where LiTime's money goes is visible in the table: it fields the same 100Ah energy at several feature tiers - a Bluetooth model with low-temperature charging cut-off (32°F, per its maker page), a ComFlex model with Victron communications for inverter systems, and Group 31 drop-ins that fit standard marine trays. Eco-Worthy includes Bluetooth and low-temperature protection in its base price instead of tiering them. If you need none of LiTime's tiers, you are paying for a bench you will not use; if you need Victron comms or a Group 31 fit, Eco-Worthy simply does not field that row.</p>",
            ]),
            ("Which one, by situation", [
                "<ul><li><b>Tightest budget, standard install:</b> Eco-Worthy's metal case - the pool's lowest $/Wh at this capacity, with Bluetooth and low-temp protection already included.</li><li><b>A battery box shaped long and low, or a brand-matched existing bank:</b> LiTime's base model - check the 20.95 in length first.</li><li><b>Trolling motor in a standard tray:</b> LiTime's Group 31 rows are the drop-in fit; confirm the tray dimensions against the maker page.</li><li><b>Inverter system wanting closed-loop comms:</b> LiTime's ComFlex row is the only one of the seven priced here with Victron communications.</li><li><b>Expanding later:</b> makers advise one brand and model per bank - pick the brand whose 100Ah line you would happily buy twice, and check its stated parallel limit on the product page.</li></ul>",
                "<p>Shortlisting beyond this pair? The <a href=\"/24v-100ah-lifepo4-battery/\">24V 100Ah class page</a> prices these seven rows against every other brand in the class, and the <a href=\"/brand/litime/\">LiTime brand hub</a> carries its full 24V line, and the <a href=\"/eco-worthy-alternatives/\">Eco-Worthy alternatives page</a> prices Eco-Worthy against everyone else.</p>",
            ]),
        ],
        "faqs": [
            ("Is LiTime or Eco-Worthy cheaper for a 24V 100Ah battery?",
             "On live $/Wh today, Eco-Worthy: its 100Ah models start at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh) against LiTime's {litime_min_price} (${litime_min_ppw}/Wh) for the same 2,560Wh. Both brands run frequent maker-store sales, so the table on this page - refreshed several times a day - is the standing answer."),
            ("Do LiTime and Eco-Worthy 24V 100Ah batteries fit the same space?",
             "No. Per the makers' own pages (checked November 22, 2026), LiTime's base 100Ah case is 20.95 × 8.15 × 8.5 in, while Eco-Worthy's metal case is 15.36 × 11.82 × 5.79 in - a long low box versus a short flat one. Measure your compartment; LiTime also sells Group 31 drop-in variants for standard marine trays."),
            ("Can I parallel a LiTime and an Eco-Worthy 24V battery together?",
             "Makers advise against mixing brands in a bank: BMS behavior and protection thresholds differ, current shares unevenly, and warranties assume matched units. Build the bank from one brand and model - the $/Wh saving from mixing rarely survives the compromises."),
            ("Which 24V 100Ah battery is better for cold weather?",
             "Of the base pair, Eco-Worthy's metal case includes low-temperature protection as standard (its maker states charging stops below 20°F). LiTime's base model carries no cold-weather feature; its Bluetooth variant adds a low-temperature charging cut-off at 32°F, and self-heating in this catalog lives in LiTime's 230Ah class, not at 100Ah."),
        ],
        "related": ["24v-100ah-lifepo4-battery", "price-per-watt-hour", "how-to-choose-24v-lifepo4-battery"],
    },
],
}

# ---------------------------------------------------------------------------
# Query fan-out gap pages (2026-11-25). Each entry answers a sub-query that
# AI search fans out to from the site's head terms (Qforia method) and that no
# existing page answered: voltage / state-of-charge charts, inverter sizing,
# rack setup, and UL listings. Voltage figures are Renogy's published LiFePO4
# chart (renogy.com, Nov 3 2026), with LiTime's chart (litime.com, Nov 17
# 2026) cited where it differs. Every other number is arithmetic on a stated
# input (nominal voltage x amps) or a live catalog placeholder.
# No em dashes in this block (hub copy rule).
# ---------------------------------------------------------------------------

_VCHART_SRC = ("<p class='note'>Source: Renogy's published LiFePO4 voltage chart (November 3, 2026), "
               "read November 25, 2026. Per-cell figures are Renogy's; pack figures are the cell figure "
               "times the number of cells in series, as Renogy lists them. Makers' charts differ by a few "
               "hundredths of a volt per cell, so treat any row as a band, not a decimal-point reading.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "12v-lifepo4-voltage-chart",
        "updated": "2026-12-08",
        "title": "12V LiFePO4 Voltage Chart: State of Charge from 13.6V Full to 10V Empty",
        "desc": "A 12V LiFePO4 voltage chart from a maker's published figures: rested voltage at every 10% of charge, why the middle of the curve is flat, and what to trust instead of a meter. Prices refreshed {date}.",
        "h1": "12V LiFePO4 Voltage Chart: What Each Reading Means for State of Charge",
        "blurb": "Rested voltage at every 10% of charge from a maker's published chart, and why a voltmeter can't tell 70% from 30%.",
        "lede": "A rested 12V LiFePO4 battery reads about <b>13.6V when full</b>, about <b>13.0V at half</b> and <b>10.0V when empty</b>, per Renogy's published chart. The catch is the middle of the curve: between 70% and 30% the reading moves only 0.3V, so a voltmeter is a good gauge near full and near empty and a poor one in between. The full chart is below, then how to read it without fooling yourself, then the cheapest 12V batteries we track per watt-hour.",
        "filter": "top15",
        "table_heading": "The cheapest 12V LiFePO4 batteries per watt-hour right now",
        "sections": [
            ("The chart: rested voltage for a 12V (four-cell) pack", [
                "<table><thead><tr><th>State of charge</th><th>12V pack</th><th>Per cell</th></tr></thead><tbody>"
                "<tr><td>100%, still on the charger</td><td class='num'>14.6V</td><td class='num'>3.65V</td></tr>"
                "<tr><td>100%, rested</td><td class='num'>13.6V</td><td class='num'>3.40V</td></tr>"
                "<tr><td>90%</td><td class='num'>13.4V</td><td class='num'>3.35V</td></tr>"
                "<tr><td>80%</td><td class='num'>13.3V</td><td class='num'>3.32V</td></tr>"
                "<tr><td>70%</td><td class='num'>13.2V</td><td class='num'>3.30V</td></tr>"
                "<tr><td>60%</td><td class='num'>13.1V</td><td class='num'>3.27V</td></tr>"
                "<tr><td>50%</td><td class='num'>13.0V</td><td class='num'>3.26V</td></tr>"
                "<tr><td>40%</td><td class='num'>13.0V</td><td class='num'>3.25V</td></tr>"
                "<tr><td>30%</td><td class='num'>12.9V</td><td class='num'>3.22V</td></tr>"
                "<tr><td>20%</td><td class='num'>12.8V</td><td class='num'>3.20V</td></tr>"
                "<tr><td>10%</td><td class='num'>12.0V</td><td class='num'>3.00V</td></tr>"
                "<tr><td>0%</td><td class='num'>10.0V</td><td class='num'>2.50V</td></tr>"
                "</tbody></table>",
                _VCHART_SRC,
                "<p>Other makers draw the top of the curve a little lower. LiTime's chart (November 2026) says a fully charged cell left to rest settles at around 3.35V, which works out to roughly 13.4V on a 12V pack, and lists a full 12V battery as 13.33V or more. So a freshly charged battery that rests at 13.3V to 13.6V is normal, not short of charge. Our <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> covers the settings that get it there.</p>",
            ]),
            ("Why the middle of the chart is flat", [
                "<p>LiFePO4 holds an almost constant voltage across most of its capacity. On the chart above, 70% reads 13.2V and 30% reads 12.9V: forty points of charge inside 0.3V. A cheap meter's error, a warm or cold battery, or a load that was switched off a minute ago can each move the reading by that much. Lead-acid is the opposite, falling steadily as it empties, which is why a lead-acid voltage chart works as a fuel gauge and a LiFePO4 chart mostly does not.</p>",
                "<p>For a real state-of-charge number, count the energy instead of reading the voltage: a shunt-based battery monitor, or the battery's own app on a <a href=\"/bluetooth-batteries/\">Bluetooth model</a>, tracks amp-hours in and out and reports a percentage that the flat curve cannot hide. If that percentage drifts or the app and the shunt disagree, the <a href=\"/lifepo4-state-of-charge-wrong/\">state-of-charge guide</a> covers the sync settings and recalibration.</p>",
            ]),
            ("Reading it correctly: rest, load and charge", [
                "<ul><li><b>Rested means no charge and no load.</b> Disconnect both and let the battery sit before you read it. The chart's figures are rested figures.</li>"
                "<li><b>On the charger, the meter reads the charger.</b> A battery still connected to a charger shows the charger's setting (14.2V to 14.6V is typical), not its state of charge.</li>"
                "<li><b>Under load, every battery reads low.</b> A full battery running an inverter can sag well below 13.6V and be perfectly fine. Thin or long cable makes the sag worse.</li>"
                "<li><b>Cold reads low too.</b> Take the reading at a moderate temperature if you can.</li></ul>",
            ]),
            ("The bottom of the chart: where voltage becomes useful again", [
                "<p>Below about 20% the curve drops off a cliff: 12.8V at 20%, 12.0V at 10%, 10.0V at empty. That steep end is why voltage is a decent low-battery warning even though it is a poor mid-range gauge. The battery's BMS disconnects the output before the cells are damaged; the exact cutoff is each maker's choice (LiTime's guide puts the low-voltage cutoff around 2.5V per cell, about 10V on a 12V pack).</p>",
                "<p>Do not rely on the BMS as your off switch. Set the inverter's or controller's low-voltage shutdown near the chart's 10% row so the equipment stops before the battery does (the makers' own cutoff figures and the restart rule are in the <a href=\"/inverter-low-voltage-cutoff-lifepo4/\">inverter low-voltage cutoff guide</a>), and recharge soon after a deep discharge. Running down to cutoff now and then does no harm; doing it every day spends cycles you paid for. How far a full charge goes on a common load is worked on our <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge runtime page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("What voltage is a fully charged 12V LiFePO4 battery?",
             "About 13.6V at rest and 14.6V while still on the charger, per Renogy's published chart. LiTime's chart puts a full, rested pack a little lower, around 13.3V to 13.4V, so a just-charged battery resting anywhere from 13.3V to 13.6V is normal."),
            ("What voltage is 50% on a 12V LiFePO4 battery?",
             "About 13.0V at rest, per Renogy's chart, and 40% reads almost the same. That flatness is why voltage alone can't pin down a mid-range charge; a shunt monitor or the battery's Bluetooth app counts amp-hours and can."),
            ("What voltage is too low for a 12V LiFePO4 battery?",
             "Renogy's chart puts 10% at 12.0V and empty at 10.0V. The BMS cuts the output before the cells are harmed, but set your inverter or controller to shut off near 12.0V, recharge promptly after a deep discharge, and avoid running to cutoff every day."),
        ],
        "related": ["12v-lifepo4-charging-guide", "how-to-choose", "lifepo4-vs-lead-acid-cost"],
    },
    {
        "slug": "what-size-inverter-for-12v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "What Size Inverter for a 12V LiFePO4 Battery? The BMS Amp Rule",
        "desc": "How to size an inverter for a 12V LiFePO4 battery: the BMS continuous current times 12.8V sets the ceiling, plus surge, cable and the point where 12V stops making sense. Live 12V prices refreshed {date}.",
        "h1": "What Size Inverter Can a 12V LiFePO4 Battery Run?",
        "blurb": "The BMS current rating, not the amp-hours, sets the inverter ceiling. The one multiplication, worked for common ratings.",
        "lede": "The inverter a 12V LiFePO4 battery can run is set by its <b>BMS continuous current rating</b>, not its amp-hours: multiply the rated amps by 12.8V, then leave room for the inverter's own losses. A battery whose spec sheet says 100A continuous can supply about <b>1,280W</b> at its terminals, which runs roughly a <b>1,100W</b> inverter at full output. Below is that math for common ratings, the surge question, and where 12V stops making sense; the cheapest 12V batteries per watt-hour are in the live table.",
        "filter": "top15",
        "table_heading": "The cheapest 12V LiFePO4 batteries per watt-hour right now",
        "sections": [
            ("The rule: BMS amps times 12.8V", [
                "<table><thead><tr><th>BMS continuous rating</th><th>Most it can supply (x 12.8V)</th><th>Inverter it runs at full output (after ~10 to 15% losses)</th></tr></thead><tbody>"
                "<tr><td>100A</td><td class='num'>1,280W</td><td class='num'>about 1,100W</td></tr>"
                "<tr><td>150A</td><td class='num'>1,920W</td><td class='num'>about 1,650W</td></tr>"
                "<tr><td>200A</td><td class='num'>2,560W</td><td class='num'>about 2,200W</td></tr>"
                "<tr><td>300A</td><td class='num'>3,840W</td><td class='num'>about 3,300W</td></tr>"
                "</tbody></table>",
                "<p>The rating is on each maker's spec sheet as continuous discharge current. It varies by model even inside one capacity class, so look up the exact battery, not the class: two 100Ah batteries can carry different BMS ratings. Amp-hours decide <i>how long</i>; BMS amps decide <i>how much at once</i>.</p>",
                "<p>An inverter you rarely run near full output can be a size larger than the table, as long as your real loads stay inside the battery's ceiling. Sizing to the loads you actually run beats sizing to the biggest number on the inverter box.</p>",
            ]),
            ("Two batteries in parallel double the ceiling", [
                "<p>Identical batteries wired in parallel share the current, so two packs rated 100A each can feed about 200A together, within the maker's parallel rules. That is the usual way to run a 2,000W-class inverter from 12V. Wiring the same two batteries in series instead makes 24V, which halves the current for the same watts; our <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a> covers both, and our sister tracker prices native <a href=\"https://24vlifepo4battery.com/\">24V batteries</a>.</p>",
            ]),
            ("Surge: the motor-start moment", [
                "<p>Fridges, pumps, microwaves and power tools pull several times their running power for a moment at start-up. Inverters list a surge rating above their continuous rating for exactly this, and many BMS spec sheets list a short peak current as well. If the battery's spec sheet lists no peak figure, plan for start-up surges to stay inside the continuous rating.</p>",
                "<p>A battery that shuts off the moment a load starts, then comes back, is usually the BMS tripping on surge. The fixes are a battery with a higher rating, a second battery in parallel, or a soft-start on the offending appliance, in that order of cost.</p>",
            ]),
            ("Cable and fuse: the part that gets undersized", [
                "<p>Current at 12V is high: a 2,000W inverter at full output pulls about 156A at 12.8V before losses, and more once they are counted. Use the cable size in the inverter's manual for your run length, keep the run short, and put a fuse sized to that cable at the battery positive (MRBF vs Class T, and the per-battery fuses a parallel bank needs, are in the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a>). Undersized cable wastes power as heat and makes the voltage sag that trips low-voltage alarms; what to set the inverter's shutdown and restart to is in the <a href=\"/inverter-low-voltage-cutoff-lifepo4/\">low-voltage cutoff guide</a>.</p>",
                "<p>Past roughly 2,000W, the copper and fusing a 12V system needs get expensive fast. That is the line where 24V or 48V takes over, worked with a current table on our sister site's <a href=\"https://48vlifepo4battery.com/48v-vs-12v-for-solar/\">48V vs 12V page</a>. To check what a sagging reading means for charge, use the <a href=\"/12v-lifepo4-voltage-chart/\">12V voltage chart</a>.</p>",
            ]),
        ],
        "faqs": [
            ("What size inverter can a 12V 100Ah LiFePO4 battery run?",
             "It depends on the BMS rating, not the 100Ah. A model rated 100A continuous can supply about 1,280W, so it runs roughly a 1,100W inverter at full output; some 100Ah models carry higher ratings. The 100Ah decides runtime: its 1,280Wh runs a 1,000W load for a little over an hour."),
            ("Can a 12V LiFePO4 battery run a 3,000W inverter?",
             "Only with enough current behind it: a 3,000W load needs about 234A at 12.8V before losses, so a high-current battery or several in parallel, plus very heavy cable. At that size most systems move to 24V or 48V instead."),
            ("Why does my LiFePO4 battery shut off when a load starts?",
             "Usually the BMS is tripping on the start-up surge. Check the battery's continuous and peak ratings against the appliance, then add a second battery in parallel, choose a higher-rated battery, or fit a soft-start. Loose or thin cable can cause the same trip by sagging the voltage."),
        ],
        "related": ["12v-lifepo4-series-parallel-guide", "how-long-will-12v-100ah-run-a-fridge", "12v-lifepo4-voltage-chart"],
    },
]

# Inverter low-voltage cutoff guide (content worker lane B, 2026-12-18). Maker
# figures are Victron's, Battle Born's, Renogy's and LiTime's own manuals;
# owner reports are dated forum posts listed in _LVC_SRC.
_LVC_SRC = ("<p class='note'>Sources, checked December 18, 2026: Victron Energy, "
            "<a href='https://www.victronenergy.com/upload/documents/Inverter_Smart/106668-Inverter_VE_Direct__Smart_and_SUN-pdf-en.pdf' rel='nofollow noopener'>Inverter Smart manual</a> (rev 04, October 2026: low battery shutdown, restart and charge detect defaults, dynamic cut off, restart behaviour) and "
            "<a href='https://www.victronenergy.com/upload/documents/VictronConnect_configuration_guide_for_VE.Bus_products/15296-VE_Bus_Configuration_guide-pdf-en.pdf' rel='nofollow noopener'>VictronConnect configuration guide for VE.Bus products</a> (rev 04, June 2024: DC input low shut-down, restart and pre-alarm); "
            "Victron's <a href='https://www.victronenergy.com/live/battery_compatibility:hubble' rel='nofollow noopener'>Hubble Lithium compatibility page</a> (updated August 27, 2026); "
            "Battle Born, <a href='https://battlebornbatteries.com/cdn/shop/files/BBGC2_Manual.pdf' rel='nofollow noopener'>BBGC2 100Ah manual</a> (revision 029, August 12, 2026); "
            "Renogy, <a href='https://www.renogy.com/cdn/shop/files/Renogy_Core_Series_12V_100Ah_Battery_Manual.pdf' rel='nofollow noopener'>Core Series 12V 100Ah manual</a> (version A0, May 30, 2024) and 12.8V 240Ah Solid State Pro manual (version A1, September 17, 2025); "
            "LiTime, <a href='https://au.litime.com/pages/litime-lithium-battery-user-manual' rel='nofollow noopener'>lithium battery user manual</a> and 12.8V 230Ah product manual. "
            "Owner reports: DIY Solar Power Forum, <a href='https://diysolarforum.com/threads/batteries-shutting-down-long-before-capacity-is-consumed.115049/' rel='nofollow noopener'>Batteries shutting down long before capacity is consumed</a> (October 29, 2025), "
            "<a href='https://diysolarforum.com/threads/amp-hours-discharging-at-high-c-rate-vs-low-c-rate-with-inverter-low-voltage-protection.111363/' rel='nofollow noopener'>Amp hours discharging at high C rate vs low C rate with inverter low voltage protection</a> (August 27, 2025), "
            "<a href='https://diysolarforum.com/threads/waking-up-lfp.111813/' rel='nofollow noopener'>Waking up LFP</a> (September 2025), "
            "<a href='https://diysolarforum.com/threads/is-my-brand-new-victron-multiplus-12-1200-50-16-doa.109952/' rel='nofollow noopener'>Is my brand new Victron Multiplus DOA?</a> (August 4, 2025), "
            "<a href='https://diysolarforum.com/threads/best-settings-for-12-hybrid.95943/' rel='nofollow noopener'>Best settings for 12 hybrid</a> (December 11, 2024), "
            "<a href='https://diysolarforum.com/threads/low-voltage-drop-out.4135/' rel='nofollow noopener'>Low voltage drop out</a> (February 8, 2020) and "
            "<a href='https://diysolarforum.com/threads/battle-born-low-voltage-cut-off.10065/' rel='nofollow noopener'>Battle born low voltage cut off</a> (July 2020); "
            "Victron Community, <a href='https://communityarchive.victronenergy.com/questions/64155/victron-phoenix-12375-inverter-settings-with-battl.html' rel='nofollow noopener'>Phoenix 12/375 settings with a Battle Born battery</a> (October 6, 2020). "
            "Quotes are as posted. Your inverter's and your battery's manuals govern where they differ from this page.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "inverter-low-voltage-cutoff-lifepo4",
        "updated": "2026-12-18",
        "title": "Inverter Low-Voltage Cutoff for a 12V LiFePO4: What to Set (and the Restart Rule)",
        "desc": "What low-voltage cutoff to set on an inverter for a 12V LiFePO4 battery: the makers' own figures side by side (Victron, Battle Born, Renogy, LiTime), a recommended 11.5-12.0V band, the restart voltage, and what to do when your inverter's cutoff is fixed at 10.5V.",
        "h1": "Inverter Low-Voltage Cutoff for a 12V LiFePO4 Battery: What to Set",
        "blurb": "The makers' published cutoffs side by side, the band most owners settle on, the restart rule, and the fix for inverters stuck at a lead-acid 10.5V.",
        "lede": "<b>Short answer: set a 12V inverter to shut off between about 11.5V and 12.0V and to restart about 1V higher, so the inverter stops before the battery's BMS has to.</b> Most inverters ship with lead-acid numbers: Victron's Inverter Smart defaults to a 9.3V shutdown, and many budget inverters stop at 10.5V. On LiFePO4 that is almost the very bottom of the tank. The battery makers publish their own figures (Battle Born recommends a 10.5V disconnect, Renogy and LiTime list 10.8V for an inverter's shutdown with a warning at 11.6V to 12.0V), and the forum consensus sits a little higher, at 12.0V, because a 12V LiFePO4 holds only about 10% of its charge below that. Set it too low and the BMS becomes your off switch, which is how owners end up with a dead inverter they cannot power on again. As one DIY Solar Forum member put it in December 2024: <i>\"You need to set the low voltage cutoff setting of your inverter to be higher than the same voltage on your bms. That way you don't lose the ability to power the inverter to change settings!\"</i>",
        "filter": None,
        "sections": [
            ("What the makers publish", [
                "<table><thead><tr><th>Source</th><th>Low-voltage shutdown</th><th>Warning / restart</th><th>BMS cutoff</th></tr></thead><tbody>"
                "<tr><td>Victron Inverter Smart, factory default (12V)</td><td class='num'>9.3V</td><td class='num'>Restart and alarm 10.9V</td><td>n/a (inverter)</td></tr>"
                "<tr><td>Battle Born BBGC2 100Ah manual</td><td class='num'>10.5V recommended disconnect</td><td>Not stated</td><td class='num'>10.0V</td></tr>"
                "<tr><td>Renogy Core 12V 100Ah manual</td><td class='num'>10.0V undervoltage shutdown</td><td class='num'>Warning 12.0V, reconnect 12.6V</td><td>Cell 2.2V</td></tr>"
                "<tr><td>Renogy 240Ah Solid State Pro manual (inverter settings)</td><td class='num'>10.8V</td><td class='num'>Warning 12.0V, reconnect 12.6V</td><td>Not stated</td></tr>"
                "<tr><td>LiTime user manual (inverter settings)</td><td class='num'>About 10.8V</td><td class='num'>Warning about 11.6V, recover 12.4V</td><td>Not stated</td></tr>"
                "<tr><td>Hubble 12V LFP, on Victron's compatibility page</td><td class='num'>11.6V</td><td class='num'>Restart 12.5V</td><td>Not stated</td></tr>"
                "</tbody></table>",
                "<p>Two things stand out. First, the makers' shutdown figures are protection numbers, set a little above their own BMS cutoff so the inverter stops first; they are not targets for everyday use. Second, the warning figures (11.6V to 12.0V) are where makers expect you to stop drawing power in practice. On our <a href=\"/12v-lifepo4-voltage-chart/\">12V voltage chart</a>, 12.0V is roughly 10% and 10.0V is empty: almost all the energy between 12.0V and 10.5V is the last few percent of the battery.</p>",
                "<p>Victron's own installer guide says the shutdown value <i>\"should be set according to your battery manufacturer specification,\"</i> which is why the factory 9.3V is not a LiFePO4 setting. An owner who asked Battle Born about a Phoenix 12/375 in October 2020 was told to use 11 to 11.5V for shutdown and restart 0.5V higher; that is phone advice to one owner, and Battle Born's current manual gives 10.5V.</p>",
            ]),
            ("The band to use: 11.5V to 12.0V", [
                "<table><thead><tr><th>Your priority</th><th>Shutdown</th><th>Restart</th><th>Why</th></tr></thead><tbody>"
                "<tr><td>Everyday use, battery life first</td><td class='num'>12.0V</td><td class='num'>13.0V</td><td>Stops near 10% left; a cold morning or a weak cell still has a margin before the BMS</td></tr>"
                "<tr><td>Heavy loads (microwave, coffee maker, 2,000W+ inverter)</td><td class='num'>11.5V</td><td class='num'>12.5V</td><td>Voltage sags under a big load, so a 12.0V cutoff can trip while the battery still has charge</td></tr>"
                "<tr><td>Squeeze out every last watt-hour now and then</td><td class='num'>10.8 to 11.0V</td><td class='num'>12.4 to 12.6V</td><td>The makers' figures; above the BMS, but leaves no margin for an out-of-balance cell</td></tr>"
                "</tbody></table>",
                "<p>Owners who live on their systems tend to land at 12.0V. A full-timer with a Magnum inverter wrote in February 2020: <i>\"I've been using 12.0v on my Magnum hybrid for the past 4 years.\"</i> The same post shows why heavy loads need the lower figure: his battery pack read 12.83V with a coffee maker running while the inverter read 12.6V, and he warned that the inverter's reading is usually lower than the pack's, because it measures at its own terminals, after the cable. A shutdown set too close to the resting voltage will trip on every big load.</p>",
                "<p><b>Restart at least 1V above shutdown.</b> Victron's configuration guide recommends it <i>\"to prevent rapid fluctuation between shut-down and start up.\"</i> A LiFePO4 bounces back a few tenths of a volt as soon as the load comes off, so a restart set close to the shutdown turns the inverter back on, re-loads the battery and shuts it down again. Victron's Inverter Smart gives up after three restarts that each end in another low-battery shutdown within 30 seconds, and then needs a manual off and on, or a charge above the charge-detect voltage.</p>",
                "<p><b>Dynamic cut off: leave it off.</b> Victron's manual says the load-compensated cutoff is <i>\"perhaps even irrelevant for lithium batteries\"</i> because the LiFePO4 curve is nearly flat, and that it should not be used when other loads share the battery. Most RV and van systems have them.</p>",
            ]),
            ("Why the BMS should never be the off switch", [
                "<p>The BMS watches each cell; the inverter only sees the total. If one cell is lower than the others, it reaches the BMS's per-cell limit while the pack voltage still looks fine, and the BMS cuts everything at once: lights, fridge, inverter, and on some systems the charger's ability to see the battery. A forum member explained it in September 2025: <i>\"10.5v is set for most 12v inverter's shutdown. Problem with LFP cells (4 cells in series) is overall battery voltage doesn't assure one of the cells might dip below BMS low cell cutoff voltage.\"</i></p>",
                "<p>An all-in-one inverter that runs off the battery it protects is the worst case. One owner of a 12V hybrid with a 280Ah DIY pack wrote in December 2024: <i>\"My problem is that my battery run very low and i can no longer run my inverter. Inverter can't run without battery.\"</i> With no grid, the suggested fix was jumper cables from a car. Setting the inverter's cutoff above the BMS means the inverter shuts itself down softly and can still power up to charge. If the BMS has already tripped, the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a> covers getting it back, and Battle Born's manual says to jump-charge a battery within 24 hours of a low-voltage disconnect.</p>",
                "<p>If the BMS keeps tripping at a high state of charge, the cutoff setting is not the problem. An RV owner with five Battle Born batteries and a MultiPlus-II reported in October 2025 that the inverter alarmed and the bank shut off at 62% on the shunt, with the voltage plunging from about 12.55V to barely over 10V. That pattern points at a weak or unbalanced battery or a shunt counting against the wrong capacity; see <a href=\"/lifepo4-cell-imbalance/\">cell imbalance</a> and <a href=\"/lifepo4-state-of-charge-wrong/\">why the percentage is wrong</a>.</p>",
            ]),
            ("When your inverter's cutoff is fixed at 10.5V", [
                "<p>Many budget inverters have no setting at all. One owner testing a new 100Ah pack on a 2,000W budget inverter in August 2025 found it warned at about 11V and shut off at 10.5V, by which point his shunt had seen the battery dip to 9.82V under a 500W load: <i>\"Once again, it is the inverter that is stopping it... I don't see a way to override the inverter settings.\"</i> If you cannot change the number, move the decision elsewhere:</p>",
                "<ul>"
                "<li><b>A battery monitor with an alarm relay</b> (a shunt-based monitor) wired to the inverter's remote on/off terminal, set to open at 12.0V or a state of charge you choose. The relay switches a control wire, not the main current.</li>"
                "<li><b>A low-voltage disconnect on the inverter's remote switch</b> (a Victron Smart BatteryProtect or similar). Forum advice is to wire it to the inverter's remote terminal rather than put it in the inverter's main cable, where the current is far higher.</li>"
                "<li><b>A battery with a Bluetooth BMS you can set</b>, raising its own discharge cutoff. This still makes the BMS the off switch, so it suits a battery that runs the inverter and nothing else.</li>"
                "<li><b>Next time, buy an inverter with an adjustable shutdown.</b> It is the cheapest fix of the four.</li>"
                "</ul>",
            ]),
            ("The low-voltage alarm that isn't the battery", [
                "<p>An inverter that alarms or shuts off under load while the battery still shows a healthy charge is usually seeing voltage drop in the cable, not an empty battery. An owner who thought his new MultiPlus 12/1200 was faulty in August 2025 had fed it through long 6 AWG leads; at 55 to 90 amps the voltage at the inverter sagged enough to trip it. <i>\"I doubled the #6, and it worked just fine.\"</i> Measure at the inverter's own terminals under load, not just at the battery or in the BMS app.</p>",
                "<p>Use the cable size in the inverter's manual for your run length, keep the run short, and fuse it at the battery (the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers MRBF vs Class T). How big an inverter a given battery can carry before the BMS current limit is the problem, not the voltage, is worked in <a href=\"/what-size-inverter-for-12v-lifepo4-battery/\">what size inverter for a 12V LiFePO4</a>.</p>",
                _LVC_SRC,
            ]),
        ],
        "faqs": [
            ("What low-voltage cutoff should I set on my inverter for a 12V LiFePO4?",
             "Between about 11.5V and 12.0V, with restart about 1V higher. 12.0V stops near 10% left; 11.5V suits heavy loads that sag the voltage. Makers' own figures run lower (Battle Born recommends 10.5V, Renogy and LiTime list 10.8V for an inverter), and those are the floor, not a daily target."),
            ("Is 10.5V too low for a LiFePO4 battery?",
             "It is safe in the sense that the BMS cuts off at about 10V, and Battle Born recommends 10.5V as a disconnect. But a 12V LiFePO4 holds only about 10% of its charge below 12.0V, so a 10.5V cutoff runs the battery nearly empty every time and leaves no margin for an unbalanced cell. Use it as a last line, not the everyday setting."),
            ("What restart voltage should I use after a low-voltage shutdown?",
             "At least 1V above the shutdown, as Victron recommends, so the battery's bounce-back after the load comes off does not restart the inverter straight into another shutdown. The makers' reconnect figures are 12.4V (LiTime) to 12.6V (Renogy)."),
            ("Why does my inverter shut off when my LiFePO4 still shows charge?",
             "Usually cable voltage drop under a heavy load: the inverter measures at its terminals, after the cable. Check the voltage there under load, then the cable size and connections. If the whole battery shuts off instead, a BMS tripped, often on one low cell."),
            ("Should I use Victron's dynamic cut off with LiFePO4?",
             "Generally no. Victron's own manual says it is perhaps irrelevant for lithium batteries, whose voltage curve is nearly flat, and not to use it where other loads share the battery. A fixed shutdown of 11.5 to 12.0V does the job."),
        ],
        "related": ["what-size-inverter-for-12v-lifepo4-battery", "12v-lifepo4-voltage-chart", "lifepo4-battery-wont-charge-bms"],
    },
]


GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "24v-lifepo4-voltage-chart",
        "updated": "2026-12-08",
        "title": "24V LiFePO4 Voltage Chart: State of Charge from 27.2V Full to 20V Empty",
        "desc": "A 24V LiFePO4 voltage chart from a maker's published figures: rested voltage at every 10% of charge for an eight-cell pack, how to read a 12V series pair, and what to trust instead of a meter. Prices refreshed {date}.",
        "h1": "24V LiFePO4 Voltage Chart: What Each Reading Means for State of Charge",
        "blurb": "Rested voltage at every 10% of charge for a 25.6V pack, and how to read two 12V batteries in series.",
        "lede": "A rested 24V LiFePO4 battery reads about <b>27.2V when full</b>, about <b>26.1V at half</b> and <b>20.0V when empty</b>, per Renogy's published chart for an eight-cell, 25.6V pack. Between 70% and 30% the reading moves only 0.6V, so a voltmeter is a good gauge near full and near empty and a poor one in between. The full chart is below, then how to read it (including two 12V batteries in series), then every 24V battery we track ({n} today), ranked by price per watt-hour.",
        "filter": "all",
        "table_heading": "Every 24V LiFePO4 battery we track, ranked by $/Wh",
        "sections": [
            ("The chart: rested voltage for a 24V (eight-cell) pack", [
                "<table><thead><tr><th>State of charge</th><th>24V pack</th><th>Per cell</th></tr></thead><tbody>"
                "<tr><td>100%, still on the charger</td><td class='num'>29.2V</td><td class='num'>3.65V</td></tr>"
                "<tr><td>100%, rested</td><td class='num'>27.2V</td><td class='num'>3.40V</td></tr>"
                "<tr><td>90%</td><td class='num'>26.8V</td><td class='num'>3.35V</td></tr>"
                "<tr><td>80%</td><td class='num'>26.6V</td><td class='num'>3.32V</td></tr>"
                "<tr><td>70%</td><td class='num'>26.4V</td><td class='num'>3.30V</td></tr>"
                "<tr><td>60%</td><td class='num'>26.1V</td><td class='num'>3.27V</td></tr>"
                "<tr><td>50%</td><td class='num'>26.1V</td><td class='num'>3.26V</td></tr>"
                "<tr><td>40%</td><td class='num'>26.0V</td><td class='num'>3.25V</td></tr>"
                "<tr><td>30%</td><td class='num'>25.8V</td><td class='num'>3.22V</td></tr>"
                "<tr><td>20%</td><td class='num'>25.6V</td><td class='num'>3.20V</td></tr>"
                "<tr><td>10%</td><td class='num'>24.0V</td><td class='num'>3.00V</td></tr>"
                "<tr><td>0%</td><td class='num'>20.0V</td><td class='num'>2.50V</td></tr>"
                "</tbody></table>",
                _VCHART_SRC,
                "<p>Renogy's chart lists the same 26.1V for 60% and 50%, which says everything about how flat the middle is. LiTime's chart (November 2026) draws the top a little lower, with a fully charged cell resting around 3.35V, about 26.8V for a 24V pack. A just-charged battery resting at 26.7V to 27.2V is full. The settings that get it there are on our <a href=\"/charging-24v-lifepo4-battery/\">24V charging page</a>.</p>",
            ]),
            ("Why 25.6V on the meter means nearly empty", [
                "<p>25.6V is the nominal voltage printed on the label, and it is also the chart's 20% row. A rested 24V LiFePO4 battery that reads its own nameplate voltage has about a fifth of its charge left, not half. Below that the curve falls fast: 24.0V at 10%, 20.0V at empty. That steep end makes voltage a decent low-battery warning, while the flat middle (26.4V at 70%, 25.8V at 30%) makes it a poor fuel gauge.</p>",
                "<p>For a real percentage, use a shunt-based monitor or a <a href=\"/bluetooth-batteries/\">Bluetooth battery</a> whose app counts amp-hours in and out. Set your inverter's or trolling setup's low-voltage cutoff near the 10% row so the equipment stops before the battery's BMS has to.</p>",
            ]),
            ("Two 12V batteries in series: read each one", [
                "<p>A 24V string built from two 12V batteries follows the same chart at its terminals, but the total can hide a problem: one battery at 13.4V and the other at 12.8V still add up to a healthy-looking 26.2V. Read each battery on its own (both rested), and if they drift apart, charge each one individually to full before putting them back in series. A native 24V battery has one BMS balancing all eight cells, which is one of the trade-offs on our <a href=\"/series-vs-native-24v/\">native 24V vs series page</a>.</p>",
            ]),
            ("Reading it correctly: rest, load and charge", [
                "<ul><li><b>Rested means no charge and no load.</b> Disconnect both and let the battery sit before reading.</li>"
                "<li><b>On the charger, the meter reads the charger.</b> Expect roughly 28.4V to 29.2V while charging; that is the charger's setting, not the state of charge.</li>"
                "<li><b>Under load, every battery reads low.</b> A trolling motor at full thrust can sag a full battery well under 27V. Thin cable makes it worse.</li>"
                "<li><b>Cold reads low.</b> Take readings at a moderate temperature when you can.</li></ul>",
            ]),
        ],
        "faqs": [
            ("What voltage is a fully charged 24V LiFePO4 battery?",
             "About 27.2V at rest and 29.2V while still on the charger, per Renogy's published chart. LiTime's chart puts a full, rested pack a little lower, around 26.7V to 26.8V, so a just-charged battery resting anywhere in that range is full."),
            ("What voltage is 50% on a 24V LiFePO4 battery?",
             "About 26.1V at rest, per Renogy's chart, the same figure it gives for 60%. Voltage can't separate mid-range charge levels on LiFePO4; a shunt monitor or the battery's Bluetooth app can."),
            ("What voltage is too low for a 24V LiFePO4 battery?",
             "Renogy's chart puts 10% at 24.0V and empty at 20.0V, and 25.6V (the nameplate voltage) is already about 20%. The BMS cuts off before damage, but set your equipment to stop near 24.0V and recharge promptly after a deep discharge."),
        ],
        "related": ["charging-24v-lifepo4-battery", "how-to-choose-24v-lifepo4-battery", "series-vs-native-24v"],
    },
    {
        "slug": "what-size-inverter-for-24v-lifepo4-battery",
        "updated": "2026-12-30",
        "title": "What Size Inverter for a 24V LiFePO4 Battery? The BMS Amp Rule",
        "desc": "How to size an inverter for a 24V LiFePO4 battery: BMS continuous amps times volts, worked for a battery that is nearly empty, plus series pairs, surge, cable and when to step up to 48V.",
        "h1": "What Size Inverter Can a 24V LiFePO4 Battery Run?",
        "blurb": "BMS amps times volts is the ceiling. Worked for common ratings, series pairs and the step up to 48V.",
        "lede": "A 24V LiFePO4 battery's inverter ceiling is its <b>BMS continuous current rating times its voltage</b>, less the inverter's own losses. A battery whose spec sheet says 100A continuous supplies about 2,560W at its nominal 25.6V, but only about <b>2,200W</b> when it is nearly empty, at 22V. Size for the low figure: at 22V, after about 15% in losses, that battery still runs an inverter of about <b>1,800W</b> at full output, twice what the same current buys at 12V. Below 22V it supplies less. Below is that math for common ratings, what changes with two 12V batteries in series, and where 48V takes over; every 24V battery we track ({n} today) is ranked by price per watt-hour in the live table.",
        "filter": "all",
        "table_heading": "Every 24V LiFePO4 battery we track, ranked by $/Wh",
        "sections": [
            ("The rule: BMS amps times volts, for a battery that is nearly empty", [
                "<table><thead><tr><th>BMS continuous rating</th><th>Supplies at the nominal 25.6V</th><th>Supplies nearly empty, at 22V</th><th>Inverter it runs at full output (after 15% losses at 22V)</th></tr></thead><tbody>"
                "<tr><td>50A</td><td class='num'>1,280W</td><td class='num'>1,100W</td><td class='num'>about 900W</td></tr>"
                "<tr><td>100A</td><td class='num'>2,560W</td><td class='num'>2,200W</td><td class='num'>about 1,800W</td></tr>"
                "<tr><td>150A</td><td class='num'>3,840W</td><td class='num'>3,300W</td><td class='num'>about 2,800W</td></tr>"
                "<tr><td>200A</td><td class='num'>5,120W</td><td class='num'>4,400W</td><td class='num'>about 3,700W</td></tr>"
                "</tbody></table>",
                "<p>An inverter holds its watts steady, so it pulls more amps as the battery's voltage drops. That is why the last column uses 22V, about where a 24V battery is nearly empty. Below 22V the same amps give fewer watts, so set the inverter's low-voltage cutoff at 22V or higher if you plan to run it flat out. "
                "These are planning figures: your inverter's own low-voltage cutoff and losses are in its manual.</p>",
                "<p>The continuous discharge rating is on each maker's spec sheet and varies by model, even between two 24V 100Ah batteries, so check the exact battery. Amp-hours set how long the inverter runs; BMS amps set how big it can be. Identical batteries in parallel share current, so two 100A packs can feed about 200A together within the maker's parallel rules.</p>",
            ]),
            ("Two 12V batteries in series: the weaker BMS sets the limit", [
                "<p>Series wiring adds voltage, not current. Two 12V batteries rated 100A each make a 24V string that is still limited to 100A, so about 2,560W at 25.6V, the same as one native 24V battery with a 100A BMS. If the two batteries carry different ratings, the lower one is the string's ceiling. The other trade-offs of the series route are on our <a href=\"/series-vs-native-24v/\">native 24V vs series page</a>.</p>",
            ]),
            ("Surge, cable and the low-voltage alarm", [
                "<p>Motors, pumps and compressors pull several times their running power at start-up. Inverters carry a surge rating for that moment, and many BMS spec sheets list a short peak current; with no peak figure listed, keep start-up surges inside the continuous rating. A battery that drops out the moment a load starts is usually the BMS tripping on surge.</p>",
                "<p>At 24V the current is half of 12V for the same watts: a 2,000W inverter pulls about 78A at 25.6V before losses, against about 156A at 12V. Use the cable size from the inverter manual for your run length and fuse it at the battery. A low-voltage alarm while the battery still shows plenty of charge usually means cable sag under load, not an empty battery; check a rested reading against our <a href=\"/24v-lifepo4-voltage-chart/\">24V voltage chart</a>.</p>",
            ]),
            ("Where 24V stops and 48V starts", [
                "<p>24V is the comfortable middle for RVs, trucks, boats and small off-grid cabins in the 1kW to 3kW range. Past about 3kW the current climbs back into heavy-cable territory (3,000W is about 117A at 25.6V), and most whole-home hybrid inverters are 48V machines anyway. If your plan is heading there, compare on our sister tracker for <a href=\"https://48vlifepo4battery.com/\">48V LiFePO4 batteries</a> before buying a second 24V battery.</p>",
            ]),
        ],
        "faqs": [
            ("What size inverter can a 24V 100Ah LiFePO4 battery run?",
             "It depends on the BMS rating. A model rated 100A continuous supplies about 2,200W when it is nearly empty, at 22V, so at 22V it runs an inverter of about 1,800W at full output, after about 15% in losses. Below 22V it supplies less. The 100Ah sets runtime: it runs a 1,000W load for a bit under two hours, using 85% of the battery and allowing 15% for the inverter."),
            ("Is a 24V inverter better than a 12V one?",
             "For the same watts it draws half the current, so it needs lighter cable, loses less to heat and gets twice the inverter size from the same BMS rating. Below about 1,000W the difference matters little; from 1,500W up, 24V is usually the better system."),
            ("Why does my inverter alarm low voltage when the battery still has charge?",
             "Under a heavy load the voltage at the inverter sags, more so with thin or long cable or loose terminals. Check the rested battery voltage against the chart, then check cable size and connections, and set the inverter's cutoff near the chart's 10% row (about 24.0V)."),
        ],
        "related": ["24v-lifepo4-voltage-chart", "how-to-choose-24v-lifepo4-battery", "series-vs-native-24v"],
    },
]

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "48v-lifepo4-voltage-chart",
        "updated": "2026-12-08",
        "title": "48V LiFePO4 Voltage Chart: 58.4V Full Charge ({year})",
        "desc": "A 48V (51.2V) LiFePO4 voltage chart: full charge 58.4V on the charger, absorption 56.8–58.4V, float 54.0–54.4V, and rested voltage at every 10% of charge for a 16-cell pack - plus why 48V on the meter means nearly empty. Prices refreshed {date}.",
        "h1": "48V LiFePO4 Voltage Chart: Full Charge, Absorption and Float",
        "blurb": "Rested voltage at every 10% of charge for a 16-cell, 51.2V pack, and why a reading of 48V means the battery is nearly empty.",
        "lede": "A rested 48V LiFePO4 battery reads about <b>54.4V when full</b>, about <b>52.2V at half</b> and <b>40.0V when empty</b>, per Renogy's published chart for a 16-cell pack. Two things surprise people: the middle of the curve is flat (70% to 30% spans only 1.3V), and a reading of <b>48V means about 10% left</b>, not a healthy nominal battery. On the charger the numbers are different: <b>full charge is 58.4V</b> (3.65V per cell), absorption sits at 56.8–58.4V and float at 54.0–54.4V. The state-of-charge chart is below, then the charging voltages, then how to read both.",
        "filter": "picks:48v-lifepo4-voltage-chart",
        "stats": False,
        "table_heading": "48V batteries that show their charge on your phone",
        "sections": [
            ("The chart: rested voltage for a 48V (16-cell, 51.2V) pack", [
                "<table><thead><tr><th>State of charge</th><th>48V pack</th><th>Per cell</th></tr></thead><tbody>"
                "<tr><td>100%, still on the charger</td><td class='num'>58.4V</td><td class='num'>3.65V</td></tr>"
                "<tr><td>100%, rested</td><td class='num'>54.4V</td><td class='num'>3.40V</td></tr>"
                "<tr><td>90%</td><td class='num'>53.6V</td><td class='num'>3.35V</td></tr>"
                "<tr><td>80%</td><td class='num'>53.1V</td><td class='num'>3.32V</td></tr>"
                "<tr><td>70%</td><td class='num'>52.8V</td><td class='num'>3.30V</td></tr>"
                "<tr><td>60%</td><td class='num'>52.3V</td><td class='num'>3.27V</td></tr>"
                "<tr><td>50%</td><td class='num'>52.2V</td><td class='num'>3.26V</td></tr>"
                "<tr><td>40%</td><td class='num'>52.0V</td><td class='num'>3.25V</td></tr>"
                "<tr><td>30%</td><td class='num'>51.5V</td><td class='num'>3.22V</td></tr>"
                "<tr><td>20%</td><td class='num'>51.2V</td><td class='num'>3.20V</td></tr>"
                "<tr><td>10%</td><td class='num'>48.0V</td><td class='num'>3.00V</td></tr>"
                "<tr><td>0%</td><td class='num'>40.0V</td><td class='num'>2.50V</td></tr>"
                "</tbody></table>",
                _VCHART_SRC,
                "<p>&quot;48V&quot; and &quot;51.2V&quot; batteries are the same 16-cell pack; 51.2V is its true nominal voltage and 48V is the system class it plugs into. Server rack modules, wall batteries and golf cart packs all follow this chart. LiTime's chart (November 2026) draws the top a little lower, with a full cell resting around 3.35V, about 53.6V for the pack, so a just-charged battery resting at 53.5V to 54.4V is full. The charge settings are on our <a href=\"/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>.</p>",
            ]),
            ("Charging voltages: full charge, absorption, float", [
                "<p>The chart above is rested voltage, what the pack reads with nothing connected. The voltages a charger, inverter or solar controller is set to are a separate list, and mixing the two up is the most common reason a 48V LiFePO4 bank looks &quot;overcharged&quot; or &quot;never full&quot;.</p>",
                "<table><thead><tr><th>Setting or reading</th><th>48V pack (16 cells)</th><th>Per cell</th></tr></thead><tbody>"
                "<tr><td>Full charge (on the charger)</td><td class='num'>58.4V</td><td class='num'>3.65V</td></tr>"
                "<tr><td>Absorption range</td><td class='num'>56.8–58.4V</td><td class='num'>3.55–3.65V</td></tr>"
                "<tr><td>Float</td><td class='num'>54.0–54.4V, or off</td><td class='num'>3.38–3.40V</td></tr>"
                "<tr><td>Rested full (charger off)</td><td class='num'>~53.6–54.4V</td><td class='num'>~3.35–3.40V</td></tr>"
                "<tr><td>Low-voltage cutoff</td><td class='num'>~48V</td><td class='num'>~3.00V</td></tr>"
                "</tbody></table>",
                "<p><b>Absorption</b> is the voltage the charger holds once the pack is nearly full. Most LiFePO4 chargers and lithium profiles use 58.4V; some makers specify a lower target inside the 56.8–58.4V window, and the battery's manual wins wherever it differs. LiFePO4 needs only a short absorption hold, minutes rather than the hours lead-acid wants. <b>Float</b> keeps a standby bank topped up at 54.0–54.4V; daily-cycling solar banks can turn float off. <b>Equalization is never used</b> on LiFePO4. The low-voltage cutoff is the 10% row of the chart above, set on the inverter or controller so it stops before the BMS has to. The full settings table, with charge current and cold-weather limits, is in the <a href=\"/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>.</p>",
            ]),
            ("Why 48V on the meter means nearly empty", [
                "<p>On the chart, the nameplate 51.2V is the 20% row and 48.0V is the 10% row. Anyone used to lead-acid, where 48V reads as a normal mid-charge bank, will misread a LiFePO4 pack sitting at 48V as fine when it has about a tenth of its energy left. Below that the curve falls fast toward 40.0V, which is where voltage becomes a useful warning.</p>",
                "<p>Set the inverter's low-voltage cutoff (or the golf cart controller's) near the 10% row so the equipment stops before the battery's BMS has to, and recharge promptly after a deep discharge.</p>",
            ]),
            ("Why the middle is flat, and what to read instead", [
                "<p>Between 70% (52.8V) and 30% (51.5V) the pack moves only 1.3V, about 0.08V per cell. Meter error, temperature or a load switched off a minute earlier can move a reading that much. For a real percentage, read the battery's own state of charge: a <a href=\"/bluetooth-batteries/\">Bluetooth model's</a> app, a shunt monitor, or, on rack modules talking to a hybrid inverter over CAN or RS485, the inverter's display, which then shows the BMS's counted figure instead of guessing from voltage. Our sister tracker covers that closed-loop setup on its <a href=\"https://serverrackbatteries.com/inverter-compatibility/\">inverter compatibility page</a>.</p>",
            ]),
            ("Reading it correctly: rest, load, charge, and parallel banks", [
                "<ul><li><b>Rested means no charge and no load.</b> Disconnect both and let the bank sit before reading.</li>"
                "<li><b>On the charger, the meter reads the charger.</b> Expect up to about 58.4V while charging; that is the setting, not the state of charge.</li>"
                "<li><b>Under load, every battery reads low.</b> A 5kW inverter load or a golf cart climbing a hill sags a full pack well below 54V.</li>"
                "<li><b>In a parallel bank, every module reads the same.</b> Modules tied together share one voltage, so check each module's own app or display (or read each one before you connect them) to spot a weak unit.</li></ul>",
            ]),
        ],
        "faqs": [
            ("What voltage is a fully charged 48V LiFePO4 battery?",
             "About 54.4V at rest and 58.4V while still on the charger, per Renogy's published chart for a 16-cell pack. LiTime's chart puts a full, rested pack a little lower, around 53.3V to 53.6V, so a just-charged battery resting anywhere in that range is full."),
            ("What voltage is 50% on a 48V LiFePO4 battery?",
             "About 52.2V at rest, per Renogy's chart, with 60% at 52.3V and 40% at 52.0V. Voltage can't separate mid-range charge levels on LiFePO4; the BMS's own state-of-charge reading, through an app or a closed-loop inverter, can."),
            ("Is 48 volts low for a 48V lithium battery?",
             "Yes. On a rested 16-cell LiFePO4 pack, 48.0V is about 10% charge and the nameplate 51.2V is about 20%, per Renogy's chart. Empty is 40.0V. Recharge soon, and set your inverter or controller to cut off around 48V."),
            ("What is the absorption voltage for a 48V LiFePO4 battery?",
             "56.8–58.4V for a 16-cell (51.2V) pack, and most lithium chargers and LiFePO4 profiles use 58.4V (3.65V per cell). Hold it briefly: LiFePO4 needs only a short absorption stage, not the long soak lead-acid uses. If the battery's manual specifies a lower target, use that."),
            ("What is the full charge voltage of a 48V LiFePO4 battery?",
             "58.4V while it is on the charger. Once the charger stops and the pack rests, it settles to about 53.6–54.4V, which is still full. A rested reading in that range after a complete charge means the battery is at 100%."),
        ],
        "related": ["how-to-charge-48v-lifepo4-battery", "how-to-choose", "48v-lifepo4-series-parallel-guide"],
    },
    {
        "slug": "what-size-inverter-for-48v-battery-bank",
        "updated": "2026-12-29",
        "title": "What Size Inverter for a 48V Battery Bank? Matching Inverter kW to Modules",
        "desc": "How many 48V LiFePO4 modules a 3kW to 12kW inverter needs: BMS continuous amps times the voltage of a nearly empty battery, the energy vs power split, and the discharge-current setting. Live 48V prices refreshed {date}.",
        "h1": "What Size Inverter Can a 48V Battery Bank Run?",
        "blurb": "Inverter kW against module count: the BMS amp math that decides whether an 8kW inverter needs two modules or three.",
        "lede": "A 48V bank's inverter ceiling is the <b>combined BMS continuous current of its modules times the battery's voltage</b>, less inverter losses. A module rated 100A continuous supplies about 5,120W at its nominal 51.2V, but only about <b>4,300W</b> when it is nearly empty, at 43.2V. So a 5kW inverter at full output wants two of them, and an 8kW or 10kW inverter wants three. That is a power limit, separate from how many kWh you need for runtime; size for whichever is bigger. The table below works it through from 3kW to 12kW.",
        "filter": "picks:what-size-inverter-for-48v-battery-bank",
        "stats": False,
        "table_heading": "Each maker's cheapest 48V rack battery",
        "sections": [
            ("Inverter size to module count", [
                "<table><thead><tr><th>Inverter continuous output</th><th>Battery current when nearly empty, at 43.2V (incl. ~10% losses)</th><th>Modules needed if each is rated 100A continuous</th></tr></thead><tbody>"
                "<tr><td>3kW</td><td class='num'>about 77A</td><td class='num'>1</td></tr>"
                "<tr><td>5kW</td><td class='num'>about 129A</td><td class='num'>2</td></tr>"
                "<tr><td>6kW</td><td class='num'>about 154A</td><td class='num'>2</td></tr>"
                "<tr><td>8kW</td><td class='num'>about 206A</td><td class='num'>3</td></tr>"
                "<tr><td>10kW</td><td class='num'>about 257A</td><td class='num'>3</td></tr>"
                "<tr><td>12kW</td><td class='num'>about 309A</td><td class='num'>4</td></tr>"
                "</tbody></table>",
                "<p>An inverter holds its watts steady, so it pulls more amps as the battery's voltage drops. The table uses 43.2V, where SunGoldPower's <a href=\"https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf\" rel=\"nofollow noopener\">manual for its SG48100P</a> ends a discharge. If your inverter stops higher than that, it pulls fewer amps at the end.</p>",
                "<p>The 100A figure is an example input, not a claim about any model: use the continuous discharge rating on your module's spec sheet, and if the maker lists a lower <i>recommended</i> continuous current alongside the maximum, size to the recommended one. Modules in parallel share current, so the bank's ceiling is roughly the per-module rating times the module count, within the maker's parallel limit (see our <a href=\"/48v-lifepo4-series-parallel-guide/\">series and parallel guide</a>).</p>",
            ]),
            ("Power vs energy: two different reasons to add a module", [
                "<p>The table answers <i>how big an inverter</i>. Runtime is a separate question: at 4kW, 5.12kWh lasts a little over an hour, whether it sits in one module or is shared by more. Whether one module can supply 4kW is the current question above. Work out both numbers, the modules your inverter's current needs and the modules your overnight or backup kWh needs, and buy the larger count. For most home systems the energy number wins; for small banks behind big inverters, the power number does. Runtime by load is worked on our <a href=\"/home-battery-system/\">home battery system page</a> and the <a href=\"/10kwh-battery/\">10kWh battery page</a>.</p>",
            ]),
            ("Set the inverter's current limits to the bank", [
                "<p>Hybrid inverters have settings for maximum battery discharge and charge current. With closed-loop communication (CAN or RS485 between the bank's master module and the inverter), the BMS sends those limits itself. Without it, set them by hand to the bank's combined rating, and set the charge current no higher than the modules' recommended charge rate. A bank that trips its BMS under heavy load is usually a bank whose limits were never set, not a faulty battery.</p>",
                "<p>Surge matters too: well pumps, compressors and mini-split start-ups pull several times their running power for a moment. Many module spec sheets list a short peak current; with no peak listed, keep start-up surges inside the bank's continuous ceiling.</p>",
            ]),
        ],
        "faqs": [
            ("What size inverter can a 48V 100Ah battery run?",
             "It depends on the BMS rating. A module rated 100A continuous supplies about 4,300W when it is nearly empty, at 43.2V, so it runs an inverter of about 3.8kW at full output after about 10% in losses. Runtime is separate: its 5.12kWh runs a 3kW load for about an hour and a half."),
            ("How many 48V batteries does a 10kW inverter need?",
             "For power, a 10kW inverter at full output draws about 257A from a nearly empty battery, at 43.2V, so it needs three modules rated 100A continuous each. For runtime, count kWh separately: three 5.12kWh modules hold 15.36kWh. Use whichever count is larger."),
            ("Can a bigger inverter damage a smaller battery bank?",
             "The BMS protects the cells by cutting off when the current is too high, so the usual result is shutdowns rather than damage. Set the inverter's maximum discharge current to the bank's rating, or use closed-loop communication so the BMS sets it, and the shutdowns stop."),
        ],
        "related": ["home-battery-system", "48v-lifepo4-series-parallel-guide", "10kwh-battery"],
    },
]

GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "server-rack-battery-setup-guide",
        "updated": "2026-12-08",
        "title": "How to Set Up Server Rack Batteries: Addresses, Comms Cables, Busbar, First Power-Up",
        "desc": "Setting up a server rack battery bank in the order that avoids errors: match the modules, set DIP-switch addresses, run the comms cables, wire the busbar, then the first power-up checklist. Live rack prices refreshed {date}.",
        "h1": "How to Set Up a Server Rack Battery Bank",
        "blurb": "Matching modules, DIP-switch addresses, comms cables, busbar wiring and the first power-up, in the order that avoids errors.",
        "lede": "Setting up a server rack bank is five jobs in a fixed order: <b>match the modules, set each one's address, run the communication cables, wire the power cables to a busbar, then power up and check</b>. Most first-day problems (inverter shows no battery, a module throws an error, one pack does all the work) come from doing these out of order. The steps below are the general pattern; your module's manual has the exact switch positions and cable pin-outs, and it wins wherever it differs. The {n} rack modules we track are priced per watt-hour underneath.",
        "filter": "all",
        "table_heading": "Every server rack battery we track, ranked by $/Wh",
        "sections": [
            ("Step 1: match the modules before they meet", [
                "<p>Use the same brand and model for every module in the bank, and bring them to the same state of charge before connecting them in parallel. The simple way is to charge each module to full on its own, or follow the manual's matching procedure if it gives one. Two modules at different voltages, connected cold, push a large current from one to the other. A rested reading on each module, checked against the <a href=\"https://48vlifepo4battery.com/48v-lifepo4-voltage-chart/\">48V LiFePO4 voltage chart</a>, tells you whether they are close.</p>",
            ]),
            ("Step 2: addresses, one master and every pack unique", [
                "<p>Rack modules share a communication bus, so each one needs its own address, usually set with DIP switches on the front panel. The manual has a table mapping switch positions to addresses and says which address makes a module the master (the one that talks to the inverter). Set the switches with the modules powered off. Two modules on the same address is the most common cause of a module that won't show up or a bank that throws communication errors.</p>",
            ]),
            ("Step 3: comms cables, pack to pack, then master to inverter", [
                "<ul><li><b>Between modules:</b> link cables from each module's link port to the next, as the manual shows.</li>"
                "<li><b>To the inverter:</b> one cable from the master module's CAN or RS485 port to the inverter's battery communication port. Pin-outs differ between brands, so use the maker's cable or build one to its pin-out.</li>"
                "<li><b>In the inverter:</b> select the battery brand or protocol in the inverter's battery settings.</li></ul>",
                "<p>Whether your inverter speaks your module's protocol is the first thing to check, and our <a href=\"/inverter-compatibility/\">inverter compatibility page</a> covers it. Without communication, every module still runs on voltage-based charge settings; the values are on our sister site's <a href=\"https://48vlifepo4battery.com/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>.</p>",
            ]),
            ("Step 4: power cables to a busbar, equal lengths", [
                "<p>Run each module to a common positive and negative busbar with cables of the same gauge and the same length, rather than daisy-chaining module to module. Unequal cables make the closest module carry more of the load and age faster. Take the bank's main cables to the inverter from opposite ends of the busbars so current spreads evenly.</p>",
                "<p>Most rack modules have a breaker or switch on the front; you still want a fused disconnect or DC breaker between the bank and the inverter, sized to the inverter manual's cable and current figures. Tighten terminals to the torque the manual gives; a loose lug is a hot lug.</p>",
            ]),
            ("Step 5: the first power-up checklist", [
                "<ul><li>Switches off on every module; inverter off.</li>"
                "<li>Addresses set and double-checked, master identified.</li>"
                "<li>Comms cables in the right ports (link ports between modules, master to inverter).</li>"
                "<li>Busbar polarity checked with a meter before anything is switched on.</li>"
                "<li>Turn the modules on in the order the manual gives (often the master last or first; it matters on some brands).</li>"
                "<li>Start the inverter and confirm it shows the battery's state of charge and the right module count.</li>"
                "<li>Run a modest load, then a charge, and watch that every module reports similar current.</li></ul>",
                "<p>How many modules to put on the rack in the first place is worked on our <a href=\"/how-many-server-rack-batteries/\">sizing guide</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Do server rack batteries need DIP switches set?",
             "Yes, in a bank of more than one module on most brands. Each module needs a unique address on the communication bus, and the manual says which address makes a module the master. Set them with the power off; duplicate addresses cause missing modules and comms errors."),
            ("Do I need a communication cable between server rack batteries?",
             "For a bank that reports one state of charge to the inverter, yes: link cables between modules and one cable from the master to the inverter. Without them the modules still work in parallel on voltage-based charge settings, but the inverter can't read their state of charge or current limits."),
            ("Can I add a new server rack battery to an old bank?",
             "Usually, if it is the same brand and model and stays within the maker's parallel limit. Bring the new module to the same state of charge as the bank first, give it its own address, and check whether the maker says firmware versions need to match."),
        ],
        "related": ["inverter-compatibility", "how-many-server-rack-batteries", "10kwh-battery-bank"],
    },
    {
        "slug": "server-rack-battery-ul-listing",
        "updated": "2026-12-08",
        "title": "UL1973, UL9540 and UL9540A: What a Server Rack Battery's Listing Means",
        "desc": "What UL 1973, UL 9540 and UL 9540A each cover for a server rack battery, why inspectors ask for UL 9540, and how to check a listing claim yourself. Live rack prices refreshed {date}.",
        "h1": "UL1973, UL9540, UL9540A: What a Server Rack Battery's Listing Means",
        "blurb": "Three standards that get used as if they were one: what each covers, which one an inspector asks for, and how to check a claim.",
        "lede": "Three UL standards show up on server rack batteries, and they are not interchangeable. <b>UL 1973</b> covers the battery itself for stationary use. <b>UL 9540</b> covers a complete energy storage system, battery and power electronics evaluated together. <b>UL 9540A</b> is a fire test method that produces data, not a pass or fail. Residential codes generally look for UL 9540, which is why a UL 1973 module is a start, not the whole answer. The modules below are the rack listings in our tracker whose own product titles name a UL standard, ranked by price per watt-hour.",
        "filter": "ul",
        "stats": False,
        "table_heading": "Rack listings that name a UL standard in their title, ranked by $/Wh",
        "sections": [
            ("Three standards, three different things", [
                "<table><thead><tr><th>Standard</th><th>What it covers</th><th>What it tells you</th></tr></thead><tbody>"
                "<tr><td>UL 1973</td><td>Batteries for stationary use: the module</td><td>The battery itself was evaluated for safety in stationary service</td></tr>"
                "<tr><td>UL 9540</td><td>Energy storage systems and equipment: battery plus inverter and controls</td><td>A specific system or combination was evaluated together</td></tr>"
                "<tr><td>UL 9540A</td><td>A test method for thermal runaway fire propagation</td><td>A report on how a failure spreads, used by codes to set spacing; not a listing</td></tr>"
                "</tbody></table>",
                "<p>Listings come from nationally recognized test labs; UL is one, and others such as Intertek (ETL) and TUV test to the same UL standards. What matters is that a lab listed the product to the standard, not whose logo is on it.</p>",
            ]),
            ("Why inspectors ask for UL 9540, not only UL 1973", [
                "<p>Model residential codes in the US (the International Residential Code's energy storage section and NFPA 855) generally call for a home energy storage system to be listed to UL 9540. A module listed to UL 1973 is a listed component; a UL 9540 listing usually names specific battery and inverter combinations. So check whether your battery maker or your inverter maker lists the pairing you plan to install. Which code edition applies, and how strictly, is up to your local authority, so ask them before you buy for a permitted install.</p>",
                "<p>The same codes limit where a bank can go and how much energy can sit in one place, with separate rules for garages, utility rooms and outdoor walls. Those limits come from your local code, not from the battery, which is why the listing is only half the conversation. The room-by-room version (garage, basement, outdoors, never a bedroom) is on our <a href=\"/where-to-install-server-rack-battery/\">placement and code guide</a>. Rooms that freeze add their own question, covered on our <a href=\"/rack-battery-winter-heating-guide/\">self-heating guide</a>.</p>",
            ]),
            ("How to check a listing claim yourself", [
                "<ul><li><b>&quot;UL certified cells&quot; is not a listed module.</b> Cell-level certification says nothing about the BMS, the case or the module.</li>"
                "<li><b>&quot;Designed to meet&quot; or &quot;compliant with&quot; is not listed.</b> Look for the word listed or certified with a named lab.</li>"
                "<li><b>Ask for the certificate or file number</b> and look it up in the lab's public directory (UL's is called Product iQ). A real listing names the model.</li>"
                "<li><b>UL 9540A results are a report.</b> A maker that has one can share it; installers and inspectors use it to set spacing.</li></ul>",
                "<p>The table below only shows what makers put in their own listing titles; a module missing from it may still be listed, so check the spec sheet. How a listed rack bank compares on cost with an installed wall battery is on our <a href=\"/server-rack-battery-vs-powerwall-cost/\">rack vs Powerwall page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Do I need a UL 9540 battery for a home system?",
             "For a permitted, grid-tied install in most US jurisdictions, expect the inspector to look for a UL 9540 listed system, which usually means a listed battery and inverter combination. Off-grid and backup-only setups can face different rules. Your local building department decides, so ask before you buy."),
            ("Is UL 1973 enough for a server rack battery?",
             "UL 1973 shows the module itself was evaluated for stationary use, which is a good sign. Codes that apply to home energy storage usually ask for UL 9540 on the system, so also check whether the maker or your inverter maker lists your exact combination."),
            ("Are LiFePO4 server rack batteries safe indoors?",
             "LiFePO4 is among the more thermally stable lithium chemistries, which is part of why it dominates home storage, but any battery bank stores a lot of energy. Use listed equipment, install it where your local code allows, keep the clearances the manual gives, and protect it with a correctly sized breaker or fuse."),
        ],
        "related": ["inverter-compatibility", "home-energy-storage", "server-rack-battery-vs-powerwall-cost"],
    },
]

# ---------- Alternatives + Cheapest pages (2026-12-08, Mila playbook run) ----------
# The playbook's buyer-keyword page types that were missing portfolio-wide:
# "Alternatives to X" and "Cheapest X". Every number is a live placeholder;
# benchmark brands named in titles (EG4, Battle Born) are dealer/premium
# brands this tracker does not list, and the copy says so plainly.

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "cheapest-48v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "Cheapest 48V LiFePO4 Battery from ${minppw}/Wh ({year})",
        "desc": "The cheapest 48V LiFePO4 battery is the one with the lowest price per watt-hour, not the lowest sticker. Live ranking of {n} models, refreshed {date}: cheapest is {cheap_title} at {cheap_price} (${cheap_ppw}/Wh).",
        "h1": "The Cheapest 48V LiFePO4 Battery, Ranked by Cost per Watt-Hour",
        "blurb": "Cheapest means lowest $/Wh, not lowest sticker: the live winner, the median, and when the cheapest battery is the wrong buy.",
        "lede": "The cheapest 48V LiFePO4 battery on a cost-per-energy basis today is the <b>{cheap_title}</b> at <b>{cheap_price} - ${cheap_ppw}/Wh</b>. The median across the {n} models we track is ${medppw}/Wh, and the most expensive sits at ${maxppw}/Wh, so the spread between the cheapest and the median is real money on a multi-module bank: 10.24kWh costs {low10k} at the cheapest tracked $/Wh against {med10k} at the median. The full live table is below; the caveats that decide whether the cheapest is the right buy follow it.",
        "filter": "all",
        "table_heading": "All 48V LiFePO4 batteries, cheapest $/Wh first",
        "sections": [
            ("Why $/Wh, not sticker price", [
                "<p>A 48V battery's sticker mixes two things: how much energy it stores and what the brand charges per unit of it. A $900 battery storing 4.8kWh costs more per unit of energy than a $2,460 battery storing 16kWh. Price per watt-hour (price divided by watt-hours) separates the two, which is why every ranking on this site uses it - the method is spelled out on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page. On a single module the difference between the cheapest and the median $/Wh is a few hundred dollars; on a four-module bank it is the price of another module.</p>",
            ]),
            ("The cheapest by brand, today", [
                "<p>Each maker's floor, from its own store: LiTime's cheapest 48V model is the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh); Eco-Worthy's is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh); Renogy's is the {renogy_cheap_title} at {renogy_min_price} (${renogy_min_ppw}/Wh). Brand floors move with sales, which is why this page rebuilds from live listings several times a day instead of naming a permanent winner.</p>",
            ]),
            ("When the cheapest 48V battery is the wrong buy", [
                "<ul><li><b>You need a permitted, inspected install.</b> The cheapest modules are often the ones without a UL 9540 system listing paired to your inverter; if an inspector is involved, the listing is worth more than the $/Wh gap.</li>"
                "<li><b>Your inverter needs closed-loop communication.</b> A battery that cannot talk CAN/RS485 to your inverter works, but you give up accurate state-of-charge reporting.</li>"
                "<li><b>The bank lives somewhere cold.</b> Without low-temperature charge protection or a heater, the cheapest module stops charging below freezing - see the heated models in the table.</li>"
                "<li><b>You are matching an existing bank.</b> Modules in parallel should be the same brand, model and age; the cheapest today does not mix into yesterday's bank.</li></ul>",
                "<p>None of that makes the cheapest a bad battery - it makes $/Wh the first sort, not the only one. The <a href=\"/deals/\">deals page</a> tracks the same models by price drop, and the <a href=\"/eg4-lifepower4-alternatives/\">EG4 LifePower4 alternatives</a> page prices the dealer-brand benchmark against this table.</p>",
            ]),
        ],
        "faqs": [
            ("What is the cheapest 48V LiFePO4 battery right now?",
             "By cost per watt-hour, the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh), from the maker's own store listing as of {date}. Rankings refresh several times a day; the table on this page is the current order."),
            ("Is the cheapest 48V battery good enough for home backup?",
             "For backup duty, what matters most is capacity, a BMS rated for your inverter's surge, and low-temperature behavior where the bank lives. The cheapest $/Wh models are standard LiFePO4 cells with a basic BMS - adequate for backup, light on extras like heating, Bluetooth and closed-loop inverter communication."),
            ("Why do 48V battery prices change so often?",
             "Makers run frequent sales and coupon cycles in their own stores, and models enter and leave the catalogs. This tracker re-reads the stores several times a day, which is why a static roundup's prices are usually stale within weeks."),
        ],
        "related": ["eg4-lifepower4-alternatives", "price-per-watt-hour", "10kwh-battery"],
    },
    {
        "slug": "eg4-lifepower4-alternatives",
        "updated": "2026-12-08",
        "title": "EG4 LifePower4 Alternatives: Maker-Direct 48V Batteries Priced Live by $/Wh",
        "desc": "Looking beyond the EG4 LifePower4? The maker-direct 48V alternatives, priced live by $/Wh from the brands' own stores ({n} models, refreshed {date}) - what you save, and what you give up.",
        "h1": "EG4 LifePower4 Alternatives, Priced Live per Watt-Hour",
        "blurb": "The LifePower4 sells through dealers; these are the maker-direct 48V alternatives, ranked live by $/Wh, with the trade-offs stated.",
        "lede": "The EG4 LifePower4 is the 48V server rack battery most buyers start with - and it is sold through dealers, not in a maker store this tracker can price live, so it does not appear in the table below. What the table does show is the alternative path: <b>{n} maker-direct 48V models, cheapest first by $/Wh, currently from ${minppw}/Wh ({cheap_title}, {cheap_price}) against a ${medppw}/Wh median</b>. This page is the honest comparison between the two ways of buying the same 5.12kWh building block.",
        "filter": "all",
        "table_heading": "Maker-direct 48V alternatives, ranked by $/Wh",
        "sections": [
            ("Why buyers look for an alternative", [
                "<p>Three reasons come up repeatedly. <b>Price transparency:</b> dealer pricing varies by seller and promotion, so the LifePower4's cost per watt-hour is hard to pin down on any given day, while every model below shows a live maker-store price. <b>Availability:</b> dealer stock cycles in and out; maker stores list their own stock directly. <b>Format:</b> some buyers want the same 5.12kWh rack format with a heater, a screen, or a specific inverter protocol, and the alternatives differ there. None of these is a verdict on the LifePower4 itself - it is a well-regarded module with a strong dealer support network, which is part of what its price buys.</p>",
            ]),
            ("The alternatives, brand by brand", [
                "<p><b>LiTime</b> is the volume alternative: {litime_n} models tracked here, cheapest the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh). <b>Eco-Worthy</b> holds today's overall floor: the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh). <b>Renogy</b> brings the strongest retail support footprint of the group, cheapest here the {renogy_cheap_title} at {renogy_min_price} (${renogy_min_ppw}/Wh). <b>SunGoldPower</b> is the rack-and-off-grid specialist, cheapest the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). The head-to-head we get asked about most is priced on the <a href=\"/eco-worthy-vs-litime-48v/\">Eco-Worthy vs LiTime 48V</a> page.</p>",
            ]),
            ("What you give up, and what you keep", [
                "<ul><li><b>Give up:</b> EG4's dealer network - local stock, dealer-fitted systems, and one-call support through the seller who installed it.</li>"
                "<li><b>Give up (model-dependent):</b> the LifePower4's specific UL listings and its documented pairings with EG4 inverters; check the alternative's listing against your inverter and your inspector's expectations.</li>"
                "<li><b>Keep:</b> the same LiFePO4 chemistry, the same 51.2V 100Ah rack building block, standard CAN/RS485 communication on most models, and 5–10 year maker warranties.</li>"
                "<li><b>Gain:</b> a live, comparable price per watt-hour - the table below is the whole argument, refreshed {date}.</li></ul>",
                "<p>If your system is built around an EG4 inverter and a permitted install, the dealer path may still be the right one. If you are price-shopping the storage itself, start with the <a href=\"/cheapest-48v-lifepo4-battery/\">cheapest 48V ranking</a> and work up from the floor. Rack-format specifics live on our sister tracker, <a href=\"https://serverrackbatteries.com/eg4-ll-s-alternatives/\">server rack alternatives to the EG4 LL-S</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Why isn't the EG4 LifePower4 in the table?",
             "This tracker prices batteries from the makers' own stores. EG4 sells through dealers, so there is no maker-store listing to read live; rather than publish a scraped or stale dealer price, the LifePower4 is the benchmark this page compares against, not a row in the table."),
            ("What is the closest alternative to the LifePower4?",
             "Any 51.2V 100Ah rack module is the same building block. The closest on price per watt-hour today is the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh); the closest on features depends on whether you need heating, a display, or a specific inverter protocol - the table's rows carry those details on their product pages."),
            ("Can I mix a LifePower4 with an alternative in one bank?",
             "Makers advise against mixing brands or models in a parallel bank: BMS behavior and charge curves differ. Pick one model for the bank and expand with the same one."),
        ],
        "related": ["cheapest-48v-lifepo4-battery", "eco-worthy-vs-litime-48v", "price-per-watt-hour"],
    },
]

_BB_SRC = ("<p class='note'>Sources, read December 18 to 29, 2026: Battle Born, "
           "<a href=\"https://battlebornbatteries.com/products/100ah-12v-lifepo4-deep-cycle-battery\" rel=\"nofollow noopener\">100Ah 12V battery</a> and "
           "<a href=\"https://battlebornbatteries.com/cdn/shop/files/BB10012_Data_Sheet.pdf\" rel=\"nofollow noopener\">BB10012 data sheet</a>; "
           "<a href=\"https://sokbattery.com/sk12v100h-12v-100ah-self-heating-lifepo4-battery.html\" rel=\"nofollow noopener\">SOK SK12V100H</a>; "
           "<a href=\"https://www.litime.com/products/litime-12v-100ah-lithium-lifepo4-battery\" rel=\"nofollow noopener\">LiTime 12V 100Ah</a>; "
           "<a href=\"https://www.redodopower.com/products/12v-100ah-lithium-battery\" rel=\"nofollow noopener\">Redodo 12V 100Ah</a>; Mortons on the Move, "
           "<a href=\"https://www.mortonsonthemove.com/quality-vs-budget-battery-testing/\" rel=\"nofollow noopener\">Quality vs Budget Battery Testing</a>. "
           "Prices in this section are dated and don't refresh; the live table does.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "cheapest-12v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "Cheapest 12V LiFePO4 Battery from ${minppw}/Wh ({year})",
        "desc": "The cheapest 12V LiFePO4 battery is the lowest price per watt-hour, not the lowest sticker. Live ranking of {n} models, refreshed {date}: cheapest is {cheap_title} at {cheap_price} (${cheap_ppw}/Wh).",
        "h1": "The Cheapest 12V LiFePO4 Battery, Ranked by Cost per Watt-Hour",
        "blurb": "The live $/Wh floor across every 12V model we track, the brand-by-brand floors, and when the cheapest 12V battery is the wrong buy.",
        "lede": "The cheapest 12V LiFePO4 battery per watt-hour today is the <b>{cheap_title}</b> at <b>{cheap_price} - ${cheap_ppw}/Wh</b>, against a median of ${medppw}/Wh across the {n} models below. Twelve-volt is the most crowded class in lithium: prices run from {minprice} to {maxprice}, and the sticker alone misleads because capacities run from small 5Ah-class batteries to 300Ah+ house batteries. Ranked by $/Wh, the order below is the honest one - refreshed from the makers' stores {date}.",
        "filter": "all",
        "table_heading": "All 12V LiFePO4 batteries, cheapest $/Wh first",
        "sections": [
            ("Why $/Wh, not sticker price", [
                "<p>A $70 battery storing 128Wh and a $420 battery storing 3,840Wh are not in the same product category, but both wear a 12V LiFePO4 label. Price per watt-hour normalizes them: it is the only way the small batteries and the house batteries can share one ranking. For the common 100Ah class specifically, the dedicated <a href=\"/100ah-lifepo4-battery/\">100Ah page</a> prices that size on its own; this page ranks the whole field.</p>",
            ]),
            ("The cheapest by brand, today", [
                "<p>LiTime's floor is the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh) across {litime_n} tracked models. Renogy's floor is the {renogy_cheap_title} at {renogy_min_price} (${renogy_min_ppw}/Wh). Eco-Worthy's is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh), and SunGoldPower's the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). Floors move with maker sales; this page rebuilds several times a day.</p>",
            ]),
            ("When the cheapest 12V battery is the wrong buy", [
                "<ul><li><b>Trolling motors and starting-adjacent loads</b> need high continuous discharge; the cheapest small batteries are built for gentle cycling.</li>"
                "<li><b>Cold-weather charging</b> needs low-temperature protection or a heater, which the floor models often skip - a frozen charge damages the cells.</li>"
                "<li><b>Series strings</b> (24V/48V from 12V units) need a model explicitly rated for series connection; not all are.</li>"
                "<li><b>You need Bluetooth state-of-charge</b> rather than a voltmeter guess - LiFePO4's flat curve makes voltage a poor gauge, as the <a href=\"/12v-lifepo4-voltage-chart/\">voltage chart</a> shows.</li></ul>",
                "<p>Worried the floor models cut corners on safety? <a href=\"/are-cheap-lifepo4-batteries-safe/\">Are cheap LiFePO4 batteries safe?</a> collects what teardowns and reported fires show, with a 7-point check before you buy. If the cheapest battery fails in year three, what you get back depends on the warranty: the <a href=\"/lifepo4-battery-warranty/\">LiFePO4 battery warranty comparison</a> shows how each brand prorates after year one.</p>",
                "<p>Shoppers cross-checking the premium end should read the <a href=\"/battle-born-alternatives/\">Battle Born alternatives</a> page; shoppers chasing a falling price should watch the <a href=\"/deals/\">deals page</a>, which ranks the same catalog by price drop instead of $/Wh.</p>",
            ]),
        ],
        "faqs": [
            ("What is the cheapest 12V LiFePO4 battery right now?",
             "Per watt-hour, the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh) in the maker's own store as of {date}. The table on this page is the live ranking; it rebuilds several times a day."),
            ("How much should a 12V 100Ah LiFePO4 battery cost?",
             "The 100Ah class is the market's center of gravity. Its live spread is on the 100Ah page; as a rule, anything near the class's lowest $/Wh is a fair price and anything at twice that $/Wh needs a feature (heating, Bluetooth, a premium warranty) to justify it."),
            ("Are cheap 12V LiFePO4 batteries safe?",
             "LiFePO4 is a thermally stable chemistry and even budget models carry a BMS. The differences at the floor are features and warranty support, not basic chemistry. Buy from the maker's own store so the warranty is real, and respect the low-temperature charging limits in the manual."),
        ],
        "related": ["battle-born-alternatives", "100ah-lifepo4-battery", "lifepo4-vs-lead-acid-cost"],
    },
    {
        "slug": "battle-born-alternatives",
        "updated": "2026-12-29",
        "title": "Battle Born Alternatives: 12V LiFePO4 Batteries That Cost Less per Watt-Hour",
        "desc": "Battle Born is the premium 12V benchmark. These maker-direct alternatives deliver the same chemistry for a fraction of the $/Wh - {n} models priced live from the makers' stores, refreshed {date}.",
        "h1": "Battle Born Alternatives, Priced Live per Watt-Hour",
        "blurb": "What the premium 12V benchmark's price buys, what it doesn't, and the maker-direct alternatives ranked live by $/Wh.",
        "lede": "Battle Born built the premium end of the 12V LiFePO4 market - US-based support, a strong warranty, and a price per watt-hour several times the market floor. This tracker prices maker-store listings, and the alternatives below are the comparison shoppers actually run: <b>{n} 12V models from the makers' own stores, from ${minppw}/Wh (the {cheap_title}, {cheap_price}) against a ${medppw}/Wh median</b>. Whether the premium is worth it depends on which parts of it you will actually use.",
        "filter": "all",
        "table_heading": "12V LiFePO4 alternatives, ranked by $/Wh",
        "sections": [
            ("What the Battle Born premium buys", [
                "<p>Stated fairly: a US company that answers the phone, a 10-year warranty with a real service process, conservative ratings, and a long track record in RV and marine installs. For a battery buried in a van build that has to work for a decade, those are worth money. What the premium does not buy is different chemistry - every battery on this page is LiFePO4 with a BMS - or proportionally more capacity: the watt-hours are the watt-hours, and the table prices them.</p>",
            ]),
            ("Battle Born vs LiTime vs SOK vs Redodo, spec by spec", [
                "<p>All four are 12.8V 100Ah LiFePO4 batteries rated for 100A continuous. <b>The money buys warranty length, cold-charging protection and pack-level safety listings, not energy.</b></p>",
                "<table><thead><tr><th></th><th>Battle Born BB10012</th><th>SOK SK12V100H</th><th>LiTime 12V 100Ah</th><th>Redodo 12V 100Ah</th></tr></thead><tbody>"
                "<tr><td>Price on December 22, 2026</td><td class='num'>$799</td><td class='num'>$369</td><td class='num'>$335.99</td><td class='num'>$242.99</td></tr>"
                "<tr><td>$/Wh at that price</td><td class='num'>$0.624</td><td class='num'>$0.288</td><td class='num'>$0.262</td><td class='num'>$0.190</td></tr>"
                "<tr><td>Warranty</td><td>10 years</td><td>7-year limited</td><td>5 years</td><td>5 years</td></tr>"
                "<tr><td>Charging in the cold</td><td>BMS blocks it; rated from 25°F</td><td>Built-in heater</td><td>No protection; keep above 32°F</td><td>No protection; keep above 32°F</td></tr>"
                "<tr><td>Safety marks the maker names</td><td>Pack ETL listed to UL 2054 and UL 62133-2</td><td>Cells certified to UL 1973, not the complete battery</td><td>FCC, CE, RoHS, UN38.3</td><td>FCC, CE, RoHS, UN38.3</td></tr>"
                "<tr><td>Weight</td><td class='num'>31 lb</td><td class='num'>~30 lb</td><td class='num'>24.25 lb</td><td class='num'>22.05 lb</td></tr>"
                "</tbody></table>",
                "<p>The cold row covers the basic LiTime and Redodo models only; both brands also sell versions with low-temperature protection or heating, and those are in the live table below. If you charge below freezing, start with <a href=\"/lifepo4-cold-weather-charging/\">cold weather charging</a>.</p>",
                "<p>We don't bench-test batteries. Mortons on the Move did, in a teardown published July 2024 and updated May 2025: every brand came close to its rated capacity, Battle Born shut down safely in the overcurrent and short-circuit tests, and the one LiTime unit they tested failed the overcurrent test and smoked in the short-circuit test. It was one sample per brand, the LiTime model isn't named, SOK and Redodo weren't included, and the article carries a Battle Born discount code. <a href=\"/are-cheap-lifepo4-batteries-safe/\">Are cheap LiFePO4 batteries safe?</a> collects more teardowns and a checklist for any listing.</p>",
                _BB_SRC,
            ]),
            ("The alternatives, brand by brand", [
                "<p><b>LiTime</b> is the default alternative: {litime_n} models tracked, floor the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh), with heated, Bluetooth and high-capacity variants the benchmark range does not match one-for-one. <b>Renogy</b> splits the difference - retail presence and support infrastructure, floor the {renogy_cheap_title} at {renogy_min_price} (${renogy_min_ppw}/Wh). <b>Eco-Worthy</b> plays the value end, floor the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh). The most common head-to-head is priced live on the <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime 12V</a> page.</p>",
            ]),
            ("Who should still buy the benchmark", [
                "<ul><li><b>Full-time RV and marine users</b> who will genuinely use a decade of US-based warranty support.</li>"
                "<li><b>Anyone matching an existing Battle Born bank</b> - parallel batteries should be the same brand and model.</li>"
                "<li><b>Buyers who value a dealer/installer network</b> over a maker-store purchase.</li></ul>",
                "<p>For a spec-by-spec look at the benchmark against LiTime, SOK and Redodo, including cold-charging protection and UL listings, see <a href=\"/is-battle-born-worth-it/\">is Battle Born worth it?</a> Everyone else should start from the $/Wh floor and spend the difference on capacity: at today's prices, the budget of one premium 100Ah battery buys roughly two to three times the stored energy from the alternatives in the table. The full floor ranking is the <a href=\"/cheapest-12v-lifepo4-battery/\">cheapest 12V page</a>; the lead-acid comparison most switchers run first is <a href=\"/lifepo4-vs-lead-acid-cost/\">LiFePO4 vs lead-acid cost</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Is Battle Born worth it?",
             "It is if you'll use the 10-year warranty, the cold-charging cutoff or the UL 2054 and UL 62133-2 pack listings. If the battery charges above freezing and nobody requires a listed pack, LiTime, SOK and Redodo 100Ah batteries store the same 1,280Wh for about a third to a half of the price, based on the makers' prices on December 22, 2026."),
            ("Why isn't Battle Born in the table?",
             "The live table is built from live maker-store listings this tracker reads several times a day. Battle Born's range is covered by the comparison in the text; the table's job is to price the alternatives against each other on the same live basis."),
            ("What is the closest alternative to a Battle Born 100Ah?",
             "Same chemistry, same 12.8V 100Ah format: the {litime_cheap_title} is LiTime's entry in the class at {litime_min_price}, and the 100Ah class as a whole is priced on the 100Ah page. Match on discharge rating and low-temperature protection for your use, not just capacity."),
            ("Do the alternatives last as long?",
             "Cycle-life claims across these brands cluster in the same range (thousands of cycles at partial depth of discharge) and LiFePO4 calendar life is long. The practical difference is warranty process and support, which is what the premium buys - the sections above weigh it openly."),
        ],
        "related": ["cheapest-12v-lifepo4-battery", "eco-worthy-vs-litime-12v", "lifepo4-vs-lead-acid-cost"],
    },
]

GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "cheapest-24v-lifepo4-battery",
        "updated": "2026-12-08",
        "title": "Cheapest 24V LiFePO4 Battery from ${minppw}/Wh ({year})",
        "desc": "The cheapest native 24V LiFePO4 battery per watt-hour, priced live from the makers' stores ({n} models, refreshed {date}): the floor is {cheap_title} at {cheap_price} (${cheap_ppw}/Wh).",
        "h1": "The Cheapest 24V LiFePO4 Battery, Ranked by Cost per Watt-Hour",
        "blurb": "Native 24V is a thin market, so the floor matters: the live cheapest $/Wh, the brand floors, and when two 12V batteries beat one 24V.",
        "lede": "Native 24V is the thinnest class in lithium - only {n} models across three makers - so the cheapest is easy to name and worth checking often: today it is the <b>{cheap_title}</b> at <b>{cheap_price}, ${cheap_ppw}/Wh</b>, against a class median of ${medppw}/Wh. The whole class is in the table below, priced from the makers' own stores {date}, followed by the one comparison every 24V shopper should run before buying: native 24V against two 12V batteries in series.",
        "filter": "all",
        "table_heading": "All native 24V LiFePO4 batteries, cheapest $/Wh first",
        "sections": [
            ("Native 24V vs two 12V in series: the price check", [
                "<p>Two 12V 100Ah batteries in series make a 24V 100Ah bank, and because 12V is the highest-volume class in lithium, the pair is sometimes cheaper per watt-hour than the native unit - the live 12V floor lives on our sister tracker, <a href=\"https://12vlifepo4battery.com/cheapest-12v-lifepo4-battery/\">the cheapest 12V ranking</a>. What the native battery buys back is one BMS instead of two, no series-balancing drift, and one warranty. The full trade-off is worked through on the <a href=\"/series-vs-native-24v/\">series vs native 24V</a> page; this page's job is the native class's own floor.</p>",
            ]),
            ("The cheapest by brand, today", [
                "<p>LiTime carries the class: {litime_n} of the {n} models tracked, its floor the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh). Eco-Worthy's floor is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh), and SunGoldPower's the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). With three makers, a single sale reorders the class - the reason this page rebuilds from live listings several times a day. The two biggest names head-to-head: <a href=\"/litime-vs-eco-worthy-24v/\">LiTime vs Eco-Worthy 24V</a>.</p>",
            ]),
            ("When the cheapest 24V battery is the wrong buy", [
                "<ul><li><b>Your load is a 24V trolling motor at full draw</b> - check the continuous discharge rating, not just capacity; floor models can be rated gently.</li>"
                "<li><b>You will expand later</b> - parallel limits differ by model; the cheapest today may cap the bank you want next year.</li>"
                "<li><b>The bank charges in the cold</b> - low-temperature protection is a feature, not a given, at the floor.</li></ul>",
                "<p>Selection criteria beyond price are on the <a href=\"/how-to-choose-24v-lifepo4-battery/\">how to choose a 24V battery</a> page, and the non-LiTime end of this small class is rounded up on the <a href=\"/litime-24v-alternatives/\">LiTime 24V alternatives</a> page.</p>",
            ]),
        ],
        "faqs": [
            ("What is the cheapest 24V LiFePO4 battery right now?",
             "The {cheap_title} at {cheap_price} (${cheap_ppw}/Wh) in the maker's own store as of {date}. The table above is the whole class ranked live."),
            ("Is a native 24V battery better than two 12V in series?",
             "Electrically they deliver the same energy. Native means one BMS, no series balancing, one warranty; series pairs can be cheaper per watt-hour because 12V is a bigger market. The series vs native page works the trade-off in full."),
            ("Why are there so few 24V batteries?",
             "Demand concentrates at 12V (vehicles, RVs, marine) and 48V (home storage). 24V serves trolling motors, some solar and industrial gear - a real but thinner market, which is why only three makers appear in the table."),
        ],
        "related": ["litime-24v-alternatives", "series-vs-native-24v", "how-to-choose-24v-lifepo4-battery"],
    },
    {
        "slug": "litime-24v-alternatives",
        "updated": "2026-12-08",
        "title": "LiTime 24V Alternatives: Eco-Worthy and SunGoldPower Priced Live by $/Wh",
        "desc": "LiTime dominates the native 24V class. The alternatives - Eco-Worthy and SunGoldPower - priced live by $/Wh against LiTime's own floor ({n} models, refreshed {date}).",
        "h1": "LiTime 24V Alternatives, Priced Live per Watt-Hour",
        "blurb": "When one brand is most of the class, the alternatives page is short and honest: two rival makers, priced live against LiTime's floor.",
        "lede": "LiTime is most of the native 24V market - {litime_n} of the {n} models in the table below - so an alternatives page here has a specific job: price the other makers' 24V batteries against LiTime's floor on the same live basis. LiTime's cheapest is the <b>{litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh)</b>. Eco-Worthy's floor is {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh) and SunGoldPower's is {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). Whether an alternative wins depends on the week; the table is current as of {date}.",
        "filter": "all",
        "table_heading": "The full 24V class, ranked by $/Wh - alternatives and benchmark together",
        "sections": [
            ("Why shop past the default", [
                "<p>LiTime earned its default status on price and range, and for many buyers it stays the right answer. The reasons to look at the other two makers are concrete: <b>sales timing</b> (in a three-maker class, a rival's promotion routinely takes the $/Wh floor for weeks at a time), <b>features</b> (heating, Bluetooth and discharge ratings are distributed unevenly across the class), and <b>stock</b> (thin classes sell out). None requires brand loyalty in either direction - the table is the argument.</p>",
            ]),
            ("The two alternatives, honestly", [
                "<p><b>Eco-Worthy</b> is the value challenger: its cheapest 24V model is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh), and it takes the class floor outright in many weeks - the current overall cheapest is named on the <a href=\"/cheapest-24v-lifepo4-battery/\">cheapest 24V page</a>. <b>SunGoldPower</b> is the solar-leaning specialist, floor the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh), worth a look when the battery pairs with an off-grid inverter setup. The direct comparison buyers ask for is <a href=\"/litime-vs-eco-worthy-24v/\">LiTime vs Eco-Worthy 24V</a>.</p>",
            ]),
            ("How to choose in a three-maker class", [
                "<ul><li><b>Start at the floor:</b> sort by $/Wh (the table already is) and note who holds it this week.</li>"
                "<li><b>Then check the two specs that actually bite:</b> continuous discharge for your load, and low-temperature charge protection for your climate.</li>"
                "<li><b>Then the expansion rule:</b> parallel banks should stay one brand and model, so pick the maker you can re-order next year.</li></ul>",
                "<p>And run the outsider check before any of it: two 12V batteries in series sometimes undercut the whole native class - the math is on the <a href=\"/series-vs-native-24v/\">series vs native 24V</a> page.</p>",
            ]),
        ],
        "faqs": [
            ("Who competes with LiTime in 24V LiFePO4?",
             "In the native 24V class this tracker reads live, two makers: Eco-Worthy ({eco_worthy_n} models) and SunGoldPower ({sungoldpower_n} models). Other brands sell 24V through marketplaces or as 12V pairs, which are covered by the series comparison instead."),
            ("Are the alternatives cheaper than LiTime?",
             "Sometimes - that is the point of pricing them live. LiTime's floor today is {litime_min_price} (${litime_min_ppw}/Wh); Eco-Worthy's is {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh). The table shows the current order."),
            ("Can I parallel a LiTime 24V with an Eco-Worthy 24V?",
             "Makers advise against mixing brands in a parallel bank - BMS behavior and charge curves differ. Choose one maker for the bank and expand with the same model."),
        ],
        "related": ["cheapest-24v-lifepo4-battery", "litime-vs-eco-worthy-24v", "series-vs-native-24v"],
    },
]

_RACK4_SRC = ("<p class='note'>Sources, read December 18 to 29, 2026: EG4, "
              "<a href=\"https://eg4electronics.com/categories/batteries/lifepower4-48v-v2/\" rel=\"nofollow noopener\">LifePower4 48V v2</a> and "
              "<a href=\"https://eg4electronics.com/categories/batteries/eg4-ll-s-48v-100ah-lithium-iron-phosphate-battery/\" rel=\"nofollow noopener\">LL-S 48V 100Ah</a>; "
              "<a href=\"https://sokbattery.com/sk48v100n-48v100ah-server-rack-lifepo4-battery.html\" rel=\"nofollow noopener\">SOK SK48V100N</a>; "
              "<a href=\"https://www.ruixubattery.com/product-page/rx-lfp48v100-19-rack-mounted-3u-module-ul1973-certified\" rel=\"nofollow noopener\">RUiXU RX-LFP48100</a> and its "
              "<a href=\"https://dealer.ruixubattery.com/products/lithiflex/\" rel=\"nofollow noopener\">LithiFlex spec page</a>. "
              "SOK and RUiXU prices are dated and don't refresh. Listing status changes, so check the current certificate for the exact model before a permit.</p>")

GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "cheapest-server-rack-battery",
        "updated": "2026-12-08",
        "title": "Cheapest Server Rack Battery from ${minppw}/Wh ({year})",
        "desc": "The cheapest 48V server rack battery per watt-hour, priced live from the makers' stores ({n} models, refreshed {date}): the floor is {cheap_title} at {cheap_price} (${cheap_ppw}/Wh).",
        "h1": "The Cheapest Server Rack Battery, Ranked by Cost per Watt-Hour",
        "blurb": "Rack modules are a commodity format, so $/Wh is nearly the whole story: the live floor, and the three specs that can still make the cheapest the wrong buy.",
        "lede": "Server rack batteries are the most standardized product in home storage - a 51.2V 100Ah module is 5.12kWh in a 19-inch case from every maker - which makes price per watt-hour close to the whole comparison. Today's floor is the <b>{cheap_title}</b> at <b>{cheap_price}, ${cheap_ppw}/Wh</b>, against a median of ${medppw}/Wh across the {n} models below. A 10.24kWh bank (two modules) costs {low10k} at the floor against {med10k} at the median. The table is live as of {date}; the exceptions follow it.",
        "filter": "all",
        "table_heading": "All server rack batteries, cheapest $/Wh first",
        "sections": [
            ("Why $/Wh decides this class", [
                "<p>In most battery classes, capacity and features vary enough that a single metric misleads. Rack modules converge: same nominal voltage, same 100Ah step, same rack footprint, similar cycle claims. What is left is price per watt-hour, warranty, and three functional specs (heating, communication, listings) covered below. The $/kWh framing of the same ranking is on the <a href=\"/server-rack-battery-price-per-kwh/\">price per kWh</a> page.</p>",
            ]),
            ("The cheapest by brand, today", [
                "<p>Eco-Worthy's floor is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh). SunGoldPower, the class's volume maker here with {sungoldpower_n} models, floors at the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). LiTime's rack entry is the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh). Floors are read from the makers' own stores and rebuilt several times a day; a single promotion reorders this class regularly.</p>",
            ]),
            ("When the cheapest rack battery is the wrong buy", [
                "<ul><li><b>Permitted installs:</b> a UL 9540 system listing paired with your inverter can be worth more than the $/Wh gap - see the <a href=\"/server-rack-battery-ul-listing/\">UL listing guide</a>.</li>"
                "<li><b>Cold rooms:</b> a self-heating model costs more per Wh and saves the bank's chargeability all winter - see the <a href=\"/rack-battery-winter-heating-guide/\">winter heating guide</a>.</li>"
                "<li><b>Closed-loop communication:</b> if your inverter supports it and the cheap module does not speak its protocol, you lose accurate state-of-charge.</li></ul>",
                "<p>Buyers benchmarking against the dealer-sold standard should also read the <a href=\"/eg4-ll-s-alternatives/\">EG4 LL-S alternatives</a> page, and anyone watching for a drop rather than a floor should use the <a href=\"/deals/\">deals page</a>.</p>",
            ]),
        ],
        "faqs": [
            ("What is the cheapest server rack battery right now?",
             "The {cheap_title} at {cheap_price} (${cheap_ppw}/Wh) in the maker's own store as of {date}. The table above ranks the whole class live."),
            ("How much does a 10kWh rack bank cost at today's prices?",
             "10.24kWh, the energy of two 100Ah modules, comes to {low10k} at the cheapest tracked $/Wh and {med10k} at the class median. That is for batteries only, before rack, inverter and electrical work."),
            ("Are all server rack batteries the same size?",
             "The standard module is a 3U or 4U 19-inch rack case at 51.2V 100Ah (5.12kWh). Depth and weight vary by maker, and a few models are sold as wall-mount/rack hybrids - check the product page's dimensions against your rack before ordering."),
        ],
        "related": ["eg4-ll-s-alternatives", "server-rack-battery-price-per-kwh", "server-rack-battery-vs-powerwall-cost"],
    },
    {
        "slug": "eg4-ll-s-alternatives",
        "updated": "2026-12-29",
        "title": "EG4 LL-S Alternatives: Maker-Direct Server Rack Batteries Priced Live by $/Wh",
        "desc": "The EG4 LL-S is the rack benchmark and sells through dealers. The maker-direct alternatives, priced live by $/Wh from the brands' own stores ({n} models, refreshed {date}).",
        "h1": "EG4 LL-S Alternatives, Priced Live per Watt-Hour",
        "blurb": "The benchmark sells through dealers; these maker-direct rack modules are priced live by $/Wh, with the support and listing trade-offs stated.",
        "lede": "The EG4 LL-S is the server rack battery other modules get compared to - and like the rest of EG4's line it sells through dealers, so this tracker cannot price it live from a maker's store and it is not a row in the table below. The alternatives are: <b>{n} maker-direct rack modules ranked by $/Wh, from ${minppw}/Wh (the {cheap_title}, {cheap_price}) against a ${medppw}/Wh median</b>, every price read from the brand's own store {date}. This page weighs what the dealer benchmark's price buys against what the table offers instead.",
        "filter": "all",
        "table_heading": "Maker-direct server rack alternatives, ranked by $/Wh",
        "sections": [
            ("What the LL-S benchmark's price buys", [
                "<p>The LL-S's reputation rests on a listed, well-documented module, deep integration with EG4's inverter line, and a dealer network that can supply and support a whole system. For a permitted, grid-tied install built around EG4 inverters, that ecosystem is a genuine feature and this page will not pretend otherwise. The alternative path trades the ecosystem for price transparency and direct purchase: same chemistry, same rack format, a live $/Wh you can verify today.</p>",
            ]),
            ("The alternatives, brand by brand", [
                "<p><b>Eco-Worthy</b> holds the class floor more often than anyone: its cheapest rack module is the {eco_worthy_cheap_title} at {eco_worthy_min_price} (${eco_worthy_min_ppw}/Wh) - its Cubix100 line is compared head-to-head with LiTime's rack entry on the <a href=\"/eco-worthy-cubix100-vs-litime-comflex/\">Cubix100 vs ComFlex</a> page. <b>SunGoldPower</b> brings the deepest rack catalog here ({sungoldpower_n} models), floor the {sungoldpower_cheap_title} at {sungoldpower_min_price} (${sungoldpower_min_ppw}/Wh). <b>LiTime's</b> rack module is the {litime_cheap_title} at {litime_min_price} (${litime_min_ppw}/Wh). The class floor overall is tracked on the <a href=\"/cheapest-server-rack-battery/\">cheapest server rack battery</a> page.</p>",
            ]),
            ("EG4 vs SOK vs RUiXU, the names not in the table", [
                "<p>Three rack modules buyers compare most don't sell through a store feed this site reads. All three are 51.2V 100Ah (5.12kWh) and rated 100A, so <b>warranty, heating and paperwork separate them</b>:</p>",
                "<table><thead><tr><th></th><th>EG4 LL-S / LifePower4 v2</th><th>SOK SK48V100N</th><th>RUiXU RX-LFP48100</th></tr></thead><tbody>"
                "<tr><td>Price on December 29, 2026</td><td>None on EG4's site</td><td class='num'>$899 each, minimum 4 (pre-order)</td><td class='num'>$1,059 (pre-order)</td></tr>"
                "<tr><td>$/kWh at that price</td><td>n/a</td><td class='num'>$176</td><td class='num'>$207</td></tr>"
                "<tr><td>Warranty</td><td>10 years (LifePower4 v2)</td><td>5-year limited</td><td>10 years</td></tr>"
                "<tr><td>Self-heating</td><td>Not mentioned</td><td>Built in</td><td>Separate -H model</td></tr>"
                "<tr><td>Inverter communication</td><td>CAN and RS485 (LifePower4 v2)</td><td>CAN and RS485</td><td>CAN and RS485; page names Victron, Sol-Ark, SMA, Growatt, Deye, Luxpower, Schneider and others</td></tr>"
                "<tr><td>UL status the maker states</td><td>UL 1973 and UL 9540A on both, each with a UL 9540 certificate for use with the EG4 18kPV</td><td>No UL 1973, by SOK's own statement; IEC 62619 instead</td><td>UL 1973, UL 9540A</td></tr>"
                "</tbody></table>",
                "<p>SOK is the one to look at for an unheated garage if you need at least four modules and your install doesn't call for a UL 1973 battery; the <a href=\"/rack-battery-winter-heating-guide/\">winter heating guide</a> covers the heated models in our table. RUiXU publishes the longest named inverter list, which matters if you want closed-loop communication with something other than EG4; check it against the <a href=\"/inverter-compatibility/\">inverter compatibility guide</a>.</p>",
                _RACK4_SRC,
            ]),
            ("Who should stay with the benchmark", [
                "<ul><li><b>EG4 inverter owners</b> who want the documented, listed pairing and one support throat for the system.</li>"
                "<li><b>Permitted grid-tied installs</b> where the inspector's comfort with the listed combination matters - check the alternatives' listings on the <a href=\"/server-rack-battery-ul-listing/\">UL listing guide</a> before assuming equivalence.</li>"
                "<li><b>Existing LL-S banks</b> - never mix brands in a parallel bank.</li></ul>",
                "<p>For EG4 against SOK, Ruixu and Eco-Worthy on warranty, heating, comms and UL status, see <a href=\"/eg4-vs-sok-vs-ruixu-vs-eco-worthy/\">EG4 vs SOK vs Ruixu vs Eco-Worthy</a>. For off-grid, backup and price-led builds, the table is the shortlist: pick by $/Wh, then verify heating and protocol against your inverter and your room. How a rack bank's cost stacks against an installed wall battery is worked out on the <a href=\"/server-rack-battery-vs-powerwall-cost/\">rack vs Powerwall cost</a> page, and the same comparison for EG4's other rack line is on our sister site: <a href=\"https://48vlifepo4battery.com/eg4-lifepower4-alternatives/\">LifePower4 alternatives</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Why isn't the EG4 LL-S in the table?",
             "This tracker prices maker-store listings. EG4 sells through dealers, so there is no live maker-store price to read; rather than scrape a dealer price that varies by seller, the LL-S is the benchmark in the text and the table prices the maker-direct alternatives."),
            ("Is EG4 better than SOK?",
             "They trade strengths. EG4's LifePower4 v2 has a 10-year warranty and names UL 1973 and UL 9540A, but EG4 lists no price of its own. SOK's SK48V100N has heating built in and was $899 each in fours on December 29, 2026, with a 5-year warranty. SOK's own page says it does not have UL 1973 certification."),
            ("What is the cheapest LL-S alternative?",
             "By $/Wh today, the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh). Feature-for-feature matching depends on heating, protocol and listings - the cheapest page and the UL guide break those down."),
            ("Can an alternative rack battery work with an EG4 inverter?",
             "Many EG4 inverters accept third-party batteries over CAN/RS485 or by voltage-based settings, but the listed pairings and warranty posture are EG4's call. Check the inverter manual's battery list and, for a permitted install, your inspector's expectations before mixing brands."),
        ],
        "related": ["cheapest-server-rack-battery", "server-rack-battery-price-per-kwh", "server-rack-battery-ul-listing"],
    },
]

# ---------- GSC gap wave (2026-12-08) ----------
# Pages for query clusters that GSC shows landing on the wrong page:
# 48V wholesale/vendor queries (homepage) and the rack "what is" / "used"
# queries (/about/). Plan: research/gsc-gap-content-plan-2026-12-08.md.
# Numbers are live placeholders only; no brand placeholders on purpose, so a
# brand leaving the catalog can never leave a block unformatted.

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "wholesale-48v-lifepo4-batteries",
        "updated": "2026-12-29",
        "title": "Wholesale 48V LiFePO4 Batteries from ${minppw}/Wh ({year})",
        "desc": "What a fair wholesale price for a 48V LiFePO4 battery looks like: the live maker-direct floor (${minppw}/Wh) and median (${medppw}/Wh) across {n} models, a bulk ladder from 5kWh to 51kWh, and how to check a vendor quote. Refreshed {date}.",
        "h1": "Wholesale 48V LiFePO4 Batteries: Bulk Prices per kWh and the Vendor Math",
        "blurb": "Most 48V brands sell maker-direct, so the maker-store $/Wh is the wholesale benchmark: the live floor, a bulk ladder to 51kWh, and how to check any vendor's quote.",
        "lede": "For 48V LiFePO4 batteries, &quot;wholesale&quot; mostly means the maker's own price: the brands tracked here sell direct from their own stores, so there is usually no distributor markup to strip out. That makes the live maker-store price per watt-hour the benchmark any bulk or vendor quote has to beat. Today it runs from <b>${minppw}/Wh</b> at the floor to <b>${medppw}/Wh</b> at the median across the {n} 48V models we track. The bulk ladder, what makers charge for their own 2-packs and 4-packs, the vendor checklist and the cases where a quote beats the store follow.",
        "filter": "picks:wholesale-48v-lifepo4-batteries",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "Home storage batteries to check a quote against: each maker's cheapest, and the multi-packs",
        "sections": [
            ('What "wholesale" actually means for 48V LiFePO4', [
                "<p>In most product categories a wholesale price is the distributor's price, a step below retail. For 48V LiFePO4 batteries the chain is shorter: the brands in this tracker build or source the packs and sell them from their own web stores, often with free shipping and the same price an installer pays for a single unit. The maker-store price is already close to the bottom of the chain.</p>",
                "<p>So the wholesale benchmark is the maker's own price, read in $/Wh. The floor today is <b>${minppw}/Wh</b> (the {cheap_title} at {cheap_price}) and the median across {n} models is <b>${medppw}/Wh</b>, every figure read from the makers' own stores on {date}. A supplier offering &quot;wholesale&quot; pricing above the median is offering retail with a different label; one beating the floor by a wide margin deserves the checks further down. Why $/Wh is the unit is shown step by step on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page.</p>",
            ]),
            ("The bulk ladder: 5kWh to 51kWh at floor vs median", [
                "<p>Bulk buying for 48V storage is usually counted in 5.12kWh steps, the energy of one 48V 100Ah module. Each rung below is that much storage times the live floor and median $/Wh, batteries only. The floor can belong to a bigger battery, so a single 100Ah module may cost more than the first row says:</p>",
                "<table><thead><tr><th>Bank size</th><th>Modules (48V 100Ah)</th><th>At the floor (${minppw}/Wh)</th><th>At the median (${medppw}/Wh)</th></tr></thead><tbody>"
                "<tr><td>5.12kWh</td><td class='num'>1</td><td class='num'>{low5k}</td><td class='num'>{med5k}</td></tr>"
                "<tr><td>10.24kWh</td><td class='num'>2</td><td class='num'>{low10k}</td><td class='num'>{med10k}</td></tr>"
                "<tr><td>20.48kWh</td><td class='num'>4</td><td class='num'>2× the 10.24kWh row</td><td class='num'>2× the 10.24kWh row</td></tr>"
                "<tr><td>51.2kWh</td><td class='num'>10</td><td class='num'>5× the 10.24kWh row</td><td class='num'>5× the 10.24kWh row</td></tr>"
                "</tbody></table>",
                "<p>The gap between the two columns is the money at stake when choosing a supplier. On a single module it is a few hundred dollars; at 51.2kWh it is five times the 10.24kWh gap, often the price of extra modules. The ladder uses one $/Wh across every rung on purpose: most maker stores charge the same for the tenth battery as the first. The next section checks the makers that do sell packs. The single-module step is priced on its own on the <a href=\"/48v-100ah-lifepo4-battery/\">48V 100Ah page</a>.</p>",
            ]),
            ("Comparing a vendor or supplier quote against this table", [
                "<p>Whether the quote comes from a distributor, a factory-direct seller or an installer, convert it to the same unit before judging it.</p>",
                "<ul><li><b>Convert to $/Wh.</b> Divide the quoted price per unit by the pack's watt-hours (volts × amp-hours: 51.2V × 100Ah = 5,120Wh). Compare that to the floor (${minppw}/Wh) and median (${medppw}/Wh) above. A quote for a whole bank divides by the bank's total watt-hours.</li>"
                "<li><b>Add the freight.</b> Maker stores often ship single units free; a pallet quote may not include freight, liftgate delivery or a residential surcharge. Add them before comparing, or ask for a delivered price.</li>"
                "<li><b>Price the warranty, not just the cells.</b> Check who honors the warranty (the maker or the reseller), for how many years and cycles, and whether you ship a 100 lb module back at your cost. A cheaper quote with a reseller-only warranty is a different product from the same model bought direct.</li>"
                "<li><b>Check comms and listings.</b> Confirm the module's CAN/RS485 protocol is on your inverter's compatibility list and that the listings your inspector expects (UL 1973 for the module, UL 9540 for the system) apply to the exact model quoted.</li>"
                "<li><b>Match the model across the bank.</b> Modules in a parallel bank should be the same brand, model and age, so a bulk order is also a decision about what you can add later.</li></ul>",
                "<p>A quote that lands well under the floor after freight and warranty are counted is worth a second look: ask for the cell grade, manufacture date and a spec sheet. The <a href=\"/cheapest-48v-lifepo4-battery/\">cheapest 48V LiFePO4 battery</a> page explains when the lowest $/Wh is still the wrong buy.</p>",
            ]),
            ("When a bulk quote beats buying maker-direct", [
                "<p>There are real cases where a quote beats the store, and none of them is a fixed discount we can promise:</p>",
                "<ul><li><b>Pallet freight.</b> Shipping several modules on one pallet to one address can cost less per module than the store's single-unit shipping, especially where the store charges freight on heavy packs. Ask for the delivered total.</li>"
                "<li><b>Installer and dealer accounts.</b> Solar installers and electrical contractors often have trade accounts with distributors or makers. Their price is negotiated, so the only way to know if it beats the table is to get the quote and convert it to $/Wh.</li>"
                "<li><b>Dealer-only brands.</b> Some 48V brands (EG4 is the best-known example) sell only through dealers, so a dealer quote is the only way to buy them; this tracker does not list a price for them. The comparison against maker-direct modules is on the <a href=\"/eg4-lifepower4-alternatives/\">EG4 LifePower4 alternatives</a> page.</li>"
                "<li><b>Bundled systems.</b> A quote that includes the inverter, rack and cabling can beat buying the parts separately even when the batteries alone cost more. Ask for the battery line itemized so you can compare it with this table.</li></ul>",
                "<p>When none of those apply, a single buyer is usually best served by the maker stores: watch the table and the <a href=\"/deals/\">deals page</a>, and buy the whole bank at once so every module matches.</p>",
            ]),
        ],
        "faqs": [
            ("What is a fair wholesale price for a 48V LiFePO4 battery?",
             "Measure it in price per watt-hour. Across the {n} maker-direct models we track, the floor today is ${minppw}/Wh and the median is ${medppw}/Wh, so 5.12kWh of storage, the energy of one 48V 100Ah module, comes to about {low5k} at the floor and {med5k} at the median. The floor can belong to a bigger battery, so a single module may cost more than that. A quote near the floor after freight is a fair wholesale price; one above the median is retail pricing."),
            ("Where do installers buy 48V LiFePO4 batteries?",
             "From three places: the makers' own stores (the same listings in this table), distributor or dealer trade accounts (the only route for dealer-only brands such as EG4), and system bundles that include the inverter. Which is cheapest depends on the quote; convert each to $/Wh, add freight, and compare against this page's floor and median."),
            ("How many 48V batteries are on a pallet?",
             "It varies by maker, module size and how the pallet is packed, so there is no standard count to plan around. Ask the seller for the pallet quantity and the delivered price. The number that matters more is the per-kWh cost: divide the delivered pallet price by its total kWh and compare that with the live $/Wh range on this page."),
        ],
        "related": ["cheapest-48v-lifepo4-battery", "price-per-watt-hour", "48v-100ah-lifepo4-battery"],
    },
]

_SPLIT_SRC = ("<p class='note'>Sources, read December 22, 2026: EG4, <a href=\"https://eg4electronics.com/wp-content/uploads/2024/04/EG4%C2%AE-LL-S-100AH-User-Manual.pdf\" rel=\"nofollow noopener\">LL-S 100Ah manual</a> (version 2.3.3) and <a href=\"https://signaturesolar.com/content/documents/EG4/1511009-manual.pdf\" rel=\"nofollow noopener\">LL 100Ah manual</a>; Vatrer, <a href=\"https://www.vatrerpower.com/pages/warranty-policy\" rel=\"nofollow noopener\">warranty policy</a> (updated July 1, 2026); Eco-Worthy, <a href=\"https://af.eco-worthy.com/wp-content/uploads/2026/04/%EF%BC%88%E5%B7%B2%E5%8E%8B%E7%BC%A9%EF%BC%893U%E5%A0%86%E5%8F%A0%E7%94%B5%E6%B1%A0-48100-%E6%99%AE%E9%80%9A%E7%AB%AF%E5%AD%90-%E8%93%9D%E7%89%99-JBD-%E7%A9%BA%E5%BC%80-%E4%B8%80%E6%8A%A0-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C.pdf\" rel=\"nofollow noopener\">51.2V 100Ah 3U manual</a>; "
              "Victron, <a href=\"https://www.victronenergy.com/media/pg/The%5FWiring%5FUnlimited%5Fbook/en/battery-bank-wiring.html\" rel=\"nofollow noopener\">Wiring Unlimited, battery bank wiring</a> and <a href=\"https://www.victronenergy.com/upload/documents/Datasheet-Orion-Tr-DC-DC-converters-isolated-100-250-400W-EN-.pdf\" rel=\"nofollow noopener\">Orion-Tr isolated datasheet</a>; Mike Builds, <a href=\"https://www.youtube.com/watch?v=cmHeaSFJd9c\" rel=\"nofollow noopener\">DE 51.2V 100Ah teardown</a> (April 25, 2026). "
              "Forum threads on DIY Solar Power Forum: <a href=\"https://diysolarforum.com/threads/q-rebuild-48v-as-12v.129417/\" rel=\"nofollow noopener\">Rebuild 48V as 12V</a> (August 2026), <a href=\"https://diysolarforum.com/threads/advice-on-dissassembling-server-rack-batteries.103152/\" rel=\"nofollow noopener\">disassembling server rack batteries</a> (April 2025) and <a href=\"https://diysolarforum.com/threads/use-24v-and-12v-from-48v-16s-lifepo4.45661/\" rel=\"nofollow noopener\">24V and 12V from a 48V 16S pack</a> (August 2022). "
              "We have not taken a rack battery apart ourselves.</p>")

GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "what-is-a-server-rack-battery",
        "updated": "2026-12-22",
        "title": "What Is a Server Rack Battery? 48V Rack Modules Explained, Priced Live",
        "desc": "A server rack battery is a 48V (51.2V) LiFePO4 module in a 19-inch rack case with a BMS that talks CAN/RS485 to the inverter. What it is, what it is used for, how it differs from a wall battery, and sizing basics. {n} modules priced live, {date}.",
        "h1": "What Is a Server Rack Battery?",
        "blurb": "The 48V LiFePO4 module in a 19-inch rack case: what it is, what it powers, how it differs from wall batteries and golf cart packs, and how to size a bank.",
        "lede": "A server rack battery is a <b>48V (51.2V nominal) LiFePO4 battery module built into a 19-inch rack-mount case</b>, usually 3U or 4U tall, with a battery management system (BMS) that can talk to a solar inverter over CAN or RS485. The standard module is 100Ah, or <b>5.12kWh</b>, and modules stack in a rack and connect in parallel to build bigger banks. They are used for home solar storage, backup power and off-grid systems, and they are often the cheapest way to buy lithium storage: the {n} modules we track start at ${minppw}/Wh today, with a median of ${medppw}/Wh.",
        # No ranked table: this page used to repeat the homepage's. A short one,
        # each maker's cheapest, is computed in content_compare.py.
        "sections": [
            ("What a server rack battery is", [
                "<p>The name comes from the case, not the use. The module is built to the same 19-inch width as networking and server equipment, so it slides into a standard equipment rack or a purpose-built battery cabinet. Inside are 16 LiFePO4 cells in series (16 × 3.2V = 51.2V) and a BMS that protects the cells from over-charge, over-discharge, over-current and, on many models, charging in the cold.</p>",
                "<ul><li><b>Voltage:</b> 51.2V nominal, sold as &quot;48V&quot; because it plugs into 48V inverters.</li>"
                "<li><b>Capacity:</b> 100Ah (5.12kWh) is the standard module; some makers also sell larger or smaller sizes.</li>"
                "<li><b>Height:</b> typically 3U or 4U (one U is 1.75 inches); depth and weight vary by maker.</li>"
                "<li><b>Communication:</b> CAN and RS485 ports so the BMS can send charge limits and state of charge to the inverter (closed-loop), plus DIP switches to address each module in a bank.</li>"
                "<li><b>Chemistry:</b> LiFePO4 (lithium iron phosphate), chosen for cycle life and thermal stability.</li></ul>",
            ]),
            ("What server rack batteries are used for", [
                "<p><b>Solar storage:</b> storing daytime solar for the evening, paired with a hybrid inverter. <b>Backup power:</b> keeping essential circuits running through outages, charged from the grid or solar. <b>Off-grid systems:</b> cabins, homesteads and workshops with no grid connection, where the bank is the whole supply. The same module serves all three; only the bank size and the inverter change. Despite the name, they are rarely used to back up actual server racks, which usually run on UPS systems.</p>",
            ]),
            ("How it differs from a wall battery, a golf cart pack and raw cells", [
                "<table><thead><tr><th>Option</th><th>What it is</th><th>Main trade-off</th></tr></thead><tbody>"
                "<tr><td>Server rack battery</td><td>48V LiFePO4 module with BMS and inverter comms, stacked in a rack</td><td>Usually the lowest $/Wh; you pick and wire the inverter</td></tr>"
                "<tr><td>Wall battery</td><td>Packaged home battery, often sold with its own inverter and installation</td><td>Neater and one warranty, but a much higher installed cost per kWh</td></tr>"
                "<tr><td>Golf cart pack</td><td>48V LiFePO4 pack built for a vehicle's controller and tray</td><td>Rated for motor current, usually without inverter comms or rack mounting</td></tr>"
                "<tr><td>Raw cells (DIY)</td><td>Loose LiFePO4 cells you assemble with your own BMS and busbars</td><td>Can be cheaper per Wh, but you do the assembly, balancing and protection</td></tr>"
                "</tbody></table>",
                "<p>The installed-system comparison is worked out with live prices on the <a href=\"/server-rack-battery-vs-powerwall-cost/\">rack battery vs Powerwall cost</a> page.</p>",
            ]),
            ("Sizing basics: 5.12kWh per 100Ah module", [
                "<p>Every 48V 100Ah module holds 51.2V × 100Ah = 5,120Wh. Bank size is a multiple of that: two modules make 10.24kWh, four make 20.48kWh. At today's prices 5.12kWh comes to {low5k} at the lowest tracked $/Wh and {med5k} at the median, and 10.24kWh to {low10k} and {med10k}, batteries only.</p>",
                "<p>To size a bank, add up the watts of what must stay on, multiply by the hours you need, and divide by 5,120Wh. The full worksheet is on the <a href=\"/how-many-server-rack-batteries/\">how many server rack batteries</a> page, the cost of each size is on the <a href=\"/server-rack-battery-price-per-kwh/\">server rack battery price per kWh</a> page, and the lowest-priced module today is on the <a href=\"/cheapest-server-rack-battery/\">cheapest server rack battery</a> page. Wiring a bank up is covered in the <a href=\"/server-rack-battery-setup-guide/\">setup guide</a>.</p>",
            ]),
            ("Can you split a 48V server rack battery into 12V or 24V?", [
                "<p><b>Sometimes, but it means rebuilding the battery, and a converter or a 12V battery is usually the better answer.</b> It can work when the cells are joined with bolted busbars. When the busbars are welded, plan on not doing it. Either way, expect to lose the warranty: all three makers we checked exclude or disclaim it.</p>",
                "<p>The arithmetic is simple. A 48V rack module is 16 cells of 3.2V in series, so a 100Ah module can become:</p>",
                "<table><thead><tr><th>Target</th><th>Cell groups</th><th>Each new pack</th><th>In parallel</th></tr></thead><tbody>"
                "<tr><td>24V (25.6V)</td><td>2 groups of 8</td><td class='num'>25.6V 100Ah</td><td class='num'>25.6V 200Ah</td></tr>"
                "<tr><td>12V (12.8V)</td><td>4 groups of 4</td><td class='num'>12.8V 100Ah</td><td class='num'>12.8V 400Ah</td></tr>"
                "</tbody></table>",
                "<p>The energy stays at 5.12kWh. The current does not: 5,000W is about 98A at 51.2V, 195A at 25.6V and 391A at 12.8V, so the cables, fuses and busbars have to be sized again.</p>",
                "<ul><li><b>Bolted or welded?</b> This decides it, so ask before you buy. EG4's LL manual says its cells have \"laser welded connections\". A teardown of a DE-brand 51.2V 100Ah module found busbars that appear to be bolted, with one bar joining two groups of 8. On welded packs, the forum advice is to cut or mill the bars, with a real chance of ruining the cell terminals.</li>"
                "<li><b>One BMS per new pack.</b> The original manages 16 cells in series. Each new group needs its own, rated for the current it will carry. You also lose the CAN or RS485 link to the inverter.</li>"
                "<li><b>Warranty.</b> EG4's LL-S manual says opening the battery without authorization voids it. Vatrer excludes packs that were opened, modified or disassembled. Eco-Worthy's manual says it is not responsible for damage from unauthorized disassembly.</li>"
                "<li><b>Safety.</b> The terminals inside stay live with the breaker off, and a dropped tool can short them. EG4 warns of shock and fire from incorrect reassembly, and its LL-S also has two fire-extinguishing modules inside. If you have not built a LiFePO4 pack before, don't start with this one.</li></ul>",
                "<p><b>Never tap 12V or 24V from the middle of the pack.</b> Running a wire from the 4th or 8th cell looks like a shortcut, but it drains those cells and not the rest. Victron's wiring guide says a load on the midpoint of a battery bank creates an imbalance far larger than a balancer can fix, and the battery feeding it fails early.</p>",
                "<p><b>What to do instead:</b></p>",
                "<table><thead><tr><th>Your 12V or 24V loads</th><th>Better answer</th></tr></thead><tbody>"
                "<tr><td>Lights, fans, pump, fridge, up to about 360W at once</td><td>Keep the 48V module and add a 48V-to-12V converter. Victron's Orion-Tr 48/12-30 gives 30A (360W) at 87% efficiency, so 1,000Wh of 12V use takes about 1,150Wh from the battery</td></tr>"
                "<tr><td>The whole system runs on 12V</td><td>Buy 12V batteries: <a href=\"https://12vlifepo4battery.com/cheapest-12v-lifepo4-battery/\">cheapest 12V LiFePO4 batteries</a>, priced live per Wh</td></tr>"
                "<tr><td>The whole system runs on 24V</td><td>Buy 24V batteries: <a href=\"https://24vlifepo4battery.com/cheapest-24v-lifepo4-battery/\">cheapest 24V LiFePO4 batteries</a>, priced live per Wh</td></tr>"
                "</tbody></table>",
                "<p>Splitting makes the most sense for someone who already builds packs and has a bolted module out of warranty. If that module is second-hand, run the <a href=\"/used-server-rack-batteries/\">used battery checklist</a> first.</p>",
                _SPLIT_SRC,
            ]),
        ],
        "faqs": [
            ("What is a server rack battery?",
             "A 48V (51.2V) LiFePO4 battery module in a 19-inch rack-mount case, usually 3U or 4U, with a BMS that communicates with the inverter over CAN or RS485. The standard module is 100Ah, 5.12kWh, and modules connect in parallel to build larger banks for solar storage, backup and off-grid power."),
            ("Why is it called a server rack battery?",
             "Because the case is built to the 19-inch standard used for server and network racks, so modules mount in a standard equipment rack or battery cabinet. The batteries are mostly used for home solar and backup, not for servers."),
            ("How much does a server rack battery cost?",
             "Priced by energy, the {n} modules we track run from ${minppw}/Wh to a median of ${medppw}/Wh today, so 5.12kWh, the energy of one 100Ah module, comes to about {low5k} at the low end and {med5k} at the median, from the makers' own stores as of {date}."),
            ("Can you turn a 48V server rack battery into a 12V battery?",
             "Only by rebuilding it: 16 cells split into four groups of four, each with its own BMS, wired in parallel. It is realistic only if the busbars are bolted, and opening the case can void the warranty. For small 12V loads, use a 48V-to-12V converter instead."),
            ("Can I take 12V from part of a 48V battery?",
             "No. A wire from the middle of the pack drains some cells and not others, and the balancer cannot keep up. Use a DC-DC converter across the full 48V, so every cell shares the load."),
        ],
        "related": ["server-rack-battery-price-per-kwh", "how-many-server-rack-batteries", "cheapest-server-rack-battery"],
    },
    {
        "slug": "used-server-rack-batteries",
        "updated": "2026-12-29",
        "title": "Used Server Rack Batteries: Risks, Pre-Buy Checklist and the Price Rule vs New",
        "desc": "Buying a used server rack battery: the risks (unknown cycles, no warranty, BMS mismatch, swollen cells), a pre-buy test checklist, and our price rule against the cheapest new module, refreshed {date}.",
        "h1": "Used Server Rack Batteries: When They Are Worth It, and When New Wins",
        "blurb": "Unknown cycle history, no warranty, comms mismatches: the risks, the tests to run before paying, and a price rule anchored to the cheapest new module.",
        "lede": "A used server rack battery can be a bargain or a dead module with a nice case, and from the outside they look the same. The risks are unknown cycle history, no transferable warranty, a BMS that does not talk to your inverter, and cells that have swollen. The price has to cover those risks, and the thing to beat is a new battery with a warranty. New-battery prices are unavailable right now: no single rack battery is in stock at the makers' own stores we track. Our rule of thumb follows, after the checklist.",
        "filter": "wh4800_5600",
        "ctx_filter": "all",
        "stats": False,
        "table_heading": "The new batteries a used one has to beat",
        "sections": [
            ("The risks of buying used", [
                "<ul><li><b>Unknown cycle history.</b> A LiFePO4 module's life is counted in cycles, and a used one may have spent years cycling daily in a hot garage. Without the BMS's logs, you are buying unknown remaining capacity.</li>"
                "<li><b>No warranty.</b> Maker warranties are usually tied to the original buyer and proof of purchase. Assume a used module has none.</li>"
                "<li><b>BMS and comms mismatch.</b> Older firmware or a protocol your inverter does not support means no closed-loop communication, and mixing a used module into an existing bank of a different model is not advised.</li>"
                "<li><b>Swollen or damaged cells.</b> A bulging case, a cell-gap rattle, corrosion on terminals or a burnt smell are reasons to walk away, whatever the price.</li>"
                "<li><b>Shipping and handling.</b> A 100 lb module shipped by a private seller may not be packed or declared as a lithium battery should be.</li></ul>",
            ]),
            ("Pre-buy checklist", [
                "<table><thead><tr><th>Check</th><th>Pass looks like</th></tr></thead><tbody>"
                "<tr><td>Rested voltage when full</td><td>About 53–54V after a full charge and rest, per the <a href=\"https://48vlifepo4battery.com/48v-lifepo4-voltage-chart/\">48V LiFePO4 voltage chart</a></td></tr>"
                "<tr><td>Capacity test</td><td>A measured discharge at a steady load, compared with the 5.12kWh nameplate; ask the seller to show it or run it before paying</td></tr>"
                "<tr><td>BMS readout</td><td>Cell voltages close to each other, cycle count and state of health visible in the maker's app or software</td></tr>"
                "<tr><td>Comms check</td><td>The module's CAN/RS485 protocol is on your inverter's list, and it connects</td></tr>"
                "<tr><td>Physical condition</td><td>Flat case sides, clean terminals, no swelling, no burn marks, no rattle</td></tr>"
                "<tr><td>Model and age</td><td>Brand, model and manufacture date known, so you can match it or add to it later</td></tr>"
                "</tbody></table>",
            ]),
            ("The price rule: well below the new floor, or buy new", [
                "<p>Our stated rule of thumb, not a market statistic: <b>a used rack module priced above about 70% of the cheapest new module's $/Wh is rarely worth it.</b> Use the capacity it tested at, not the number on the label. The table does the sum from today's cheapest new battery.</p>",
                # the ceiling table goes here: _used_ceiling in content_compare.py
                "<p>The reasoning: a new module comes with a multi-year warranty, full cycle life, current firmware and a seller who will take it back. A used one has none of those. The discount has to pay for that missing warranty and the capacity already used up, and at prices close to new it does not. New-module prices move with sales, so recheck the table below on the day you buy. The full price spread is on the <a href=\"/server-rack-battery-price-per-kwh/\">server rack battery price per kWh</a> page and the current floor on the <a href=\"/cheapest-server-rack-battery/\">cheapest server rack battery</a> page.</p>",
            ]),
            ("When used makes sense", [
                "<p>A used module is a reasonable buy when it is tested, the price clears the rule above with room to spare, and it goes into a standalone or experimental system where the missing warranty is acceptable: a workshop bank, a test bench, or a second bank kept separate from your main one. For a home backup bank you depend on, new modules of one model are the safer path. New to the format? Start with <a href=\"/what-is-a-server-rack-battery/\">what a server rack battery is</a>.</p>",
                "<p>Buying one to break into 12V or 24V packs? Check whether the busbars are bolted or welded before you pay: <a href=\"/what-is-a-server-rack-battery/#can-you-split-a-48v-server-rack-battery-into-12v-or-24v\">splitting a 48V rack battery</a> covers what it takes and when a converter is the better buy.</p>",
            ]),
        ],
        "faqs": [
            ("Is it safe to buy a used server rack battery?",
             "It can be if the module passes a physical inspection (no swelling, damage or corrosion), a capacity test and a BMS check, and comes from a seller who can tell you its history. Without those, you are buying an unknown, and a damaged lithium module is a safety risk, not just a bad deal."),
            ("How much should a used server rack battery cost?",
             "Our rule of thumb is no more than about 70% of the cheapest new module's price per watt-hour, measured against tested capacity. New-battery prices are unavailable right now, so check a maker's store for the price to beat."),
            ("Can I add a used module to my existing rack battery bank?",
             "Only if it is the same brand and model, and ideally similar age. Mixing models or very different ages in a parallel bank makes modules share load unevenly and can cause communication errors. A used module of a different model belongs in a separate bank."),
        ],
        "related": ["what-is-a-server-rack-battery", "server-rack-battery-price-per-kwh", "cheapest-server-rack-battery"],
    },
]

# LiFePO4 runtime and sizing calculator (2026-12-12 as the 12V runtime
# calculator; 2026-12-18 rebuilt in place as the network's one general
# runtime tool for 12V, 24V and 48V, with a load list, solar refill check,
# shareable result links and a citation box). Same single method as the
# fridge and CPAP guides (85% usable; 10% DC-converter loss; 15% inverter
# loss), so the calculator and the worked tables can never disagree. The
# URL is unchanged. The 48V bank calculator keeps the "how many 48V
# batteries" question (whole-home kWh, 80% usable), and the 24V trolling
# calculator keeps the motor question, so the sister pages answer different
# searches. The JS block contains no {placeholders}; fmt() leaves it
# untouched. Live $/Wh per voltage reaches the script through data-
# attributes on the form string, which fmt() does fill; the script hides
# every cost once the price snapshot is more than 72 hours old.
_RTC_PRESETS = [
    ("Custom load (type the watts)", "", "dc"),
    ("12V compressor fridge, cool day", 18, "dc"),
    ("12V compressor fridge, hot day", 29, "dc"),
    ("Full-size home fridge, through an inverter", 53, "ac"),
    ("CPAP, therapy only", 20, "conv"),
    ("CPAP with heated humidifier and tube", 75, "conv"),
    ("Starlink Mini, light use, DC", 25, "dc"),
    ("Starlink Mini, through an inverter", 40, "ac"),
    ("Laptop, USB-C car charger", 30, "conv"),
    ("Laptop, AC brick through an inverter", 60, "ac"),
    ("Diesel heater, low setting", 15, "dc"),
    ("Diesel heater, high setting", 40, "dc"),
    ("LED lights, a few fixtures", 10, "dc"),
    ("LED lights, whole van or cabin", 20, "dc"),
    ("Roof vent fan", 30, "dc"),
    ("30lb trolling motor, mid speed", 180, "dc"),
    ("100W HF radio, 10% transmit", 43, "dc"),
]
_RTC_PRESET_JS = "[" + ",".join(
    "['%s',%s,'%s']" % (n, w if w != "" else 0, p) for n, w, p in _RTC_PRESETS) + "]"

_RTC_FORM = (
    "<form id='rtc' class='calc' action='#' onsubmit='return false' "
    "data-p12='{ppw_12v_min},{ppw_12v_med},{ppw_12v_n}' data-p24='{ppw_24v_min},{ppw_24v_med},{ppw_24v_n}' "
    "data-p48='{ppw_48v_min},{ppw_48v_med},{ppw_48v_n}'>"
)

_RTC_FIELDS = (
    "<fieldset class='rtc-v'><legend><b>1. System voltage</b></legend>"
    "<label><input type='radio' name='rtc-v' value='12' checked> 12V (12.8V nominal)</label> "
    "<label><input type='radio' name='rtc-v' value='24'> 24V (25.6V)</label> "
    "<label><input type='radio' name='rtc-v' value='48'> 48V (51.2V)</label></fieldset>"
    "<fieldset><legend><b>2. Your loads</b> (pick a typical figure or type your own average watts)</legend>"
    "<div id='rtc-loads'></div>"
    "<p><button type='button' id='rtc-add' class='btn-ghost'>Add another load</button></p></fieldset>"
    "<fieldset><legend><b>3. The battery</b></legend>"
    "<p><label for='rtc-ah'>Amp-hours per battery (for the runtime answer)</label><br><input id='rtc-ah' type='number' min='0' step='any' inputmode='decimal' value='100'></p>"
    "<p><label for='rtc-n'>Batteries in parallel</label><br><input id='rtc-n' type='number' min='1' step='1' inputmode='numeric' value='1'></p>"
    "<p><label for='rtc-d'>Days between charges (for the bank size answer)</label><br><input id='rtc-d' type='number' min='0' step='any' inputmode='decimal' value='1'></p></fieldset>"
    "<fieldset><legend><b>4. Solar refill</b> (optional)</legend>"
    "<p><label for='rtc-pv'>Solar panel watts you have or plan (0 for none)</label><br><input id='rtc-pv' type='number' min='0' step='any' inputmode='decimal' value='0'></p>"
    "<p><label for='rtc-psh'>Peak sun hours a day where you use it (about 4 for much of the US in spring and fall, 2 to 3 in a northern winter)</label><br><input id='rtc-psh' type='number' min='0' max='12' step='any' inputmode='decimal' value='4'></p></fieldset>"
    "</form>"
    "<div id='rtc-out' class='calc-out' aria-live='polite'><p><b>Result:</b> turn on JavaScript to see live results, or use the formula: hours = nominal volts × Ah × 0.85 × (1 for DC, 0.9 through a DC converter, 0.85 through an inverter) ÷ watts, with 12.8V, 25.6V or 51.2V as the nominal volts. A 50W DC load on a 12V 100Ah battery: 12.8 × 100 × 0.85 ÷ 50 = about 21.8 hours.</p></div>"
    "<p><button type='button' id='rtc-share' class='btn-ghost'>Copy a link to these results</button> <input id='rtc-link' type='text' readonly aria-label='Link to these results' hidden></p>"
)

_RTC_STYLE = (
    "<style>.calc fieldset{border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:12px 0}"
    ".calc legend{padding:0 6px}.calc select,.calc input[type=number]{width:100%;max-width:440px}.calc p{margin:10px 0}"
    ".rtc-v label{display:inline-block;margin:4px 14px 4px 0}"
    ".rtc-row{display:grid;grid-template-columns:2fr 1fr 1fr 1fr 1.6fr auto;gap:8px;align-items:end;padding:8px 0;border-bottom:1px dashed var(--line)}"
    ".rtc-row label{font-size:13px}.rtc-row input,.rtc-row select{width:100%}"
    "@media(max-width:700px){.rtc-row{grid-template-columns:1fr 1fr}.rtc-row .rp{grid-column:1/-1}}"
    ".btn-ghost{border:1px solid var(--line);background:#fff;border-radius:10px;padding:7px 12px;font:inherit;cursor:pointer}"
    "#rtc-link{width:100%;max-width:560px;margin-top:6px}"
    ".calc-out{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:14px 0;background:#fff}.calc-out table{margin:8px 0}"
    ".cite textarea{width:100%;min-height:64px;font:13px/1.4 ui-monospace,monospace}</style>"
)

_RTC_JS = r"""<script>(function(){var f=document.getElementById('rtc'),out=document.getElementById('rtc-out'),list=document.getElementById('rtc-loads');if(!f||!out||!list)return;
function q(id){return document.getElementById(id);}
function nv(el,d){var v=parseFloat(el.value);return isFinite(v)&&v>=0?v:d;}
function r1(x){return Math.round(x*10)/10;}
function fmtN(x){return Math.round(x).toString().replace(/\B(?=(\d{3})+(?!\d))/g,',');}
function dur(h){if(!isFinite(h))return 'no limit';if(h>=48)return (h/24).toFixed(1)+' days';return h.toFixed(1)+' hours';}
var PRE=__PRESETS__;
var NOM={'12':12.8,'24':25.6,'48':51.2};
var EFF={dc:1,conv:0.9,ac:0.85};
var CLS={'12':[[100,'/12v-100ah-lifepo4-battery/'],[200,'/12v-200ah-lifepo4-battery/'],[314,'/12v-314ah-lifepo4-battery/']],
'24':[[100,'https://24vlifepo4battery.com/24v-100ah-lifepo4-battery/'],[200,'https://24vlifepo4battery.com/24v-200ah-lifepo4-battery/'],[230,'https://24vlifepo4battery.com/24v-230ah-lifepo4-battery/']],
'48':[[100,'https://48vlifepo4battery.com/48v-100ah-lifepo4-battery/'],[200,'https://48vlifepo4battery.com/48v-200ah-lifepo4-battery/'],[314,'https://48vlifepo4battery.com/48v-314ah-lifepo4-battery/']]};
var INV={'12':'/what-size-inverter-for-12v-lifepo4-battery/','24':'https://24vlifepo4battery.com/what-size-inverter-for-24v-lifepo4-battery/','48':'https://48vlifepo4battery.com/what-size-inverter-for-48v-battery-bank/'};
function prices(v){var a=(f.getAttribute('data-p'+v)||'').split(','),lo=parseFloat(a[0]),md=parseFloat(a[1]),n=parseInt(a[2],10);
var ts=q('fetched'),age=ts?Date.now()-Date.parse(ts.getAttribute('data-ts')):NaN;
if(!(age>=0&&age<=72*36e5)||!(lo>0))return null;return {lo:lo,md:md>0?md:lo,n:n>0?n:0};}
function volt(){var c=f.querySelector('input[name=rtc-v]:checked');return c?c.value:'12';}
function addRow(w,h,n,p,pre){var d=document.createElement('div');d.className='rtc-row';var o='';
for(var i=0;i<PRE.length;i++){o+='<option value="'+i+'">'+PRE[i][0]+(PRE[i][1]?' (about '+PRE[i][1]+'W)':'')+'</option>';}
d.innerHTML='<select class="rp" aria-label="Typical load">'+o+'</select>'
+'<label>Average watts<input class="rw" type="number" min="0" step="any" inputmode="decimal"></label>'
+'<label>Hours a day<input class="rh" type="number" min="0" max="24" step="any" inputmode="decimal"></label>'
+'<label>How many<input class="rq" type="number" min="0" step="1" inputmode="numeric"></label>'
+'<label>Powered<select class="rpa"><option value="dc">DC, straight off the battery</option><option value="conv">DC converter (about 10% loss)</option><option value="ac">Inverter, for AC (about 15% loss)</option></select></label>'
+'<button type="button" class="btn-ghost rx" aria-label="Remove this load">Remove</button>';
d.querySelector('.rw').value=w;d.querySelector('.rh').value=h;d.querySelector('.rq').value=n;d.querySelector('.rpa').value=p;if(pre)d.querySelector('.rp').value=pre;
d.querySelector('.rp').addEventListener('change',function(){var x=PRE[parseInt(this.value,10)];if(!x||!x[1])return;d.querySelector('.rw').value=x[1];d.querySelector('.rpa').value=x[2];calc();});
d.querySelector('.rx').addEventListener('click',function(){d.parentNode.removeChild(d);if(!list.children.length)addRow(0,24,1,'dc');calc();});
list.appendChild(d);}
function rows(){var r=[],els=list.querySelectorAll('.rtc-row');for(var i=0;i<els.length;i++){var e=els[i];
r.push({w:nv(e.querySelector('.rw'),0),h:Math.min(nv(e.querySelector('.rh'),24),24),n:nv(e.querySelector('.rq'),1),p:e.querySelector('.rpa').value});}return r;}
function calc(){var v=volt(),nom=NOM[v],L=rows(),daily=0,inst=0,acw=0;
for(var i=0;i<L.length;i++){var x=L[i];if(!(x.w>0)||!(x.n>0))continue;var e=EFF[x.p]||1;daily+=x.w*x.h*x.n/e;inst+=x.w*x.n/e;if(x.p==='ac')acw+=x.w*x.n;}
if(!(inst>0)){out.innerHTML='<p><b>Result:</b> enter at least one load with its average watts.</p>';return;}
var ah=nv(q('rtc-ah'),100),nb=Math.max(1,Math.round(nv(q('rtc-n'),1))),d=nv(q('rtc-d'),1),pv=nv(q('rtc-pv'),0),psh=nv(q('rtc-psh'),4);
var usable=nom*ah*nb*0.85,need=daily*d/(nom*0.85),P=prices(v),C=CLS[v],rowsH='',pick='';
for(var j=0;j<C.length;j++){var a=C[j][0],cnt=need>0?Math.ceil(need/a):0,wh=cnt*a*nom;
if(!pick&&need>0&&need<=a)pick='<a href="'+C[j][1]+'">one '+v+'V '+a+'Ah battery</a>';
rowsH+='<tr><td><a href="'+C[j][1]+'">'+v+'V '+a+'Ah</a> ('+fmtN(a*nom)+' Wh)</td><td class="num">'+cnt+'</td><td class="num">'+(wh/1000).toFixed(1)+' kWh</td>'+(P?'<td class="num">$'+fmtN(wh*P.lo)+' to $'+fmtN(wh*P.md)+'</td>':'')+'</tr>';}
var big=C[C.length-1],nbig=Math.ceil(need/big[0]);
if(need>0&&!pick)pick=nbig+' × '+v+'V '+big[0]+'Ah batteries in parallel';
var h='<p><b>Energy from the battery each day:</b> '+fmtN(daily)+' Wh (all loads at once: '+fmtN(inst)+' W).</p>';
h+='<p><b>Runtime on '+(nb>1?nb+' × ':'')+v+'V '+r1(ah)+'Ah</b> ('+fmtN(usable)+' Wh usable): '+(daily>0?'<b>'+dur(usable/daily*24)+'</b> of your daily pattern, or ':'')+'<b>'+dur(usable/inst)+'</b> with every load running at once.</p>';
if(need>0){h+='<p><b>Bank for '+d+' day'+(d===1?'':'s')+' between charges:</b> <b>'+fmtN(Math.ceil(need))+' Ah at '+v+'V</b>. Smallest build: '+pick+'.</p>';
h+='<table><thead><tr><th>Build it from</th><th>Batteries</th><th>Bank nameplate</th>'+(P?'<th>Batteries only, floor to median $/Wh</th>':'')+'</tr></thead><tbody>'+rowsH+'</tbody></table>';}
if(pv>0||daily>0){var harvest=pv*psh*0.75,arr=psh>0?daily/(psh*0.75):Infinity;
h+='<p><b>Solar:</b> to refill one day of use takes about <b>'+(isFinite(arr)?fmtN(arr)+' W of panels':'more sun hours than entered')+'</b> at '+r1(psh)+' peak sun hours.'+(pv>0?' Your '+fmtN(pv)+' W should put back about '+fmtN(harvest)+' Wh a day, '+(daily>0?Math.round(harvest/daily*100)+'% of what you use':'')+'.':'')+'</p>';}
if(acw>0)h+='<p><b>Inverter:</b> your AC loads add up to '+fmtN(acw)+' W running. Size the inverter for that plus start-up surge; see <a href="'+INV[v]+'">what size inverter for a '+v+'V battery</a>.</p>';
if(v==='12'&&nbig>=3&&!(need<=big[0]))h+='<p class="note">At this size a 24V or 48V system is usually simpler and cheaper to wire: switch the voltage above, or read <a href="https://48vlifepo4battery.com/48v-vs-12v-for-solar/">48V vs 12V for solar</a>.</p>';
if(v==='48')h+='<p class="note">Sizing a whole home from a utility bill? The <a href="https://48vlifepo4battery.com/48v-battery-bank-calculator/">48V battery bank calculator</a> works from daily kWh with 80% usable headroom.</p>';
h+='<p class="note">Planning estimate on the method below (85% usable; 10% DC-converter and 15% inverter loss; solar at 75% of panel rating). '+(P?'Costs use today\'s '+v+'V $/Wh range across '+P.n+' tracked models in the 100Ah to 314Ah range, batteries only. ':'Battery costs are hidden because the price snapshot is missing or more than 72 hours old. ')+'Measure your real draw with a meter for the exact answer.</p>';
out.innerHTML=h;}
function state(){var L=rows(),s=[];for(var i=0;i<L.length;i++)s.push([L[i].w,L[i].h,L[i].n,L[i].p].join('_'));
return 'v='+volt()+'&ah='+nv(q('rtc-ah'),100)+'&n='+nv(q('rtc-n'),1)+'&d='+nv(q('rtc-d'),1)+'&pv='+nv(q('rtc-pv'),0)+'&psh='+nv(q('rtc-psh'),4)+'&l='+s.join('~');}
function restore(){var hs=location.hash.replace(/^#/,'');if(hs.indexOf('l=')<0)return false;var o={};
hs.split('&').forEach(function(kv){var i=kv.indexOf('=');if(i>0)o[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1));});
if(NOM[o.v]){var r=f.querySelector('input[name=rtc-v][value="'+o.v+'"]');if(r)r.checked=true;}
['ah','n','d','pv','psh'].forEach(function(k){var x=parseFloat(o[k]);if(isFinite(x)&&x>=0)q('rtc-'+k).value=x;});
var parts=(o.l||'').split('~'),added=0;for(var i=0;i<parts.length&&i<20;i++){var a=parts[i].split('_'),w=parseFloat(a[0]),h=parseFloat(a[1]),n=parseFloat(a[2]),p=EFF[a[3]]?a[3]:'dc';
if(isFinite(w)&&w>=0){addRow(w,isFinite(h)?h:24,isFinite(n)?n:1,p);added++;}}return added>0;}
q('rtc-add').addEventListener('click',function(){addRow(0,24,1,'dc');calc();});
q('rtc-share').addEventListener('click',function(){var url=location.href.split('#')[0]+'#'+state(),inp=q('rtc-link'),b=this;inp.value=url;inp.hidden=false;
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(url).then(function(){b.textContent='Link copied';},function(){inp.select();});}else{inp.select();}
if(history.replaceState)history.replaceState(null,'','#'+state());});
if(!restore()){addRow(18,24,1,'dc',1);addRow(10,5,1,'dc',12);}
f.addEventListener('input',calc);f.addEventListener('change',calc);
var ts=q('fetched');if(ts){var ex=Date.parse(ts.getAttribute('data-ts'))+72*36e5+1-Date.now();if(ex>0&&ex<=72*36e5+1)setTimeout(calc,ex);}
calc();})();</script>""".replace("__PRESETS__", _RTC_PRESET_JS)

_RTC_CITE = (
    "<div class='cite'><p>This calculator is free to use and to link to. If it helped you or your readers, a link is the best thanks. Copy the line below into a post, forum reply or resource page:</p>"
    "<textarea readonly aria-label='Link code for this calculator'>&lt;a href=&quot;https://12vlifepo4battery.com/battery-runtime-calculator/&quot;&gt;LiFePO4 battery runtime and sizing calculator (12V, 24V, 48V)&lt;/a&gt;</textarea>"
    "<p>To share a specific setup, fill in the calculator and press <b>Copy a link to these results</b>: the link reopens the calculator with the same voltage, loads, battery and solar figures, so a reader sees exactly what you saw.</p>"
    "<p>To cite the method, the page title and URL are enough: <i>LiFePO4 Battery Runtime and Sizing Calculator, 12vlifepo4battery.com, updated December 18, 2026.</i> Every assumption is listed in the method section above, so a reader can check the arithmetic by hand.</p></div>"
)

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "battery-runtime-calculator",
        "updated": "2026-12-18",
        "title": "LiFePO4 Battery Runtime Calculator: 12V, 24V and 48V Hours and Bank Size",
        "desc": "Free LiFePO4 runtime and battery bank size calculator for 12V, 24V and 48V: add your loads, get hours per charge, the amp-hours you need and the solar to refill it, with the formula shown and a shareable result link. Prices refreshed {date}.",
        "h1": "LiFePO4 Battery Runtime and Sizing Calculator (12V, 24V, 48V)",
        "blurb": "Add your loads and get hours per charge, the amp-hours your bank needs at 12V, 24V or 48V, and the solar to refill it. The formula is on the page.",
        "lede": "<b>Runtime (hours) = nominal volts × amp-hours × 0.85 usable ÷ load in watts</b>, using 12.8V for a 12V battery, 25.6V for 24V and 51.2V for 48V, then take off about 15% if the load runs through an inverter. So a 12V 100Ah LiFePO4 battery runs a steady 50W DC load for about <b>21.8 hours</b>, and a 24V 100Ah runs it for twice that. To size a bank, run the formula backwards: <b>amp-hours needed = watt-hours per day × days between charges ÷ (nominal volts × 0.85)</b>. The calculator below does both for a whole list of loads, checks how much solar refills it, and gives you a link to share the result. The live table under it prices the {n} tracked 12V models from 100Ah to 314Ah (cheapest stored energy today: <b>${minppw}/Wh</b>).",
        "filter": "ah90_330",
        "table_heading": "12V LiFePO4 batteries from 100Ah to 314Ah, ranked by $/Wh",
        "sections": [
            ("The calculator", [_RTC_FORM, _RTC_FIELDS, _RTC_STYLE, _RTC_JS]),
            ("The method, stated once", [
                "<p>Every number on this page, and in the calculator, comes from one method, the same one behind this site's <a href='/12v-100ah-lifepo4-battery/#fridge-runtime'>fridge runtime guide</a>, its <a href='/battery-runtime-calculator/#runtime-table'>runtime tables</a> and the <a href='/12v-battery-for-cpap/'>CPAP battery guide</a>:</p>",
                "<ol><li><b>Nameplate energy</b> = nominal volts × amp-hours. LiFePO4 cells are 3.2V each, so a 12V battery (4 cells) is 12.8V, a 24V battery (8 cells) is 25.6V and a 48V battery (16 cells) is 51.2V. A 12V 100Ah holds 1,280Wh; a 24V 100Ah holds 2,560Wh; a 48V 100Ah holds 5,120Wh.</li>"
                "<li><b>Usable energy</b> = nameplate × 0.85. LiFePO4 tolerates deep cycling, but planning at 85% leaves a reserve for the BMS low-voltage cutoff, cold mornings and an ageing pack.</li>"
                "<li><b>Daily energy from the battery</b> = for each load, watts × hours a day × how many, divided by its conversion factor: 1.0 for a DC load wired straight to the battery, 0.9 through a DC converter (a CPAP's power supply, a USB-C car charger), 0.85 through an inverter for AC appliances.</li>"
                "<li><b>Runtime</b> = usable Wh ÷ daily Wh, in days of your normal pattern, or usable Wh ÷ the combined draw with everything on at once, in hours.</li>"
                "<li><b>Bank size</b> = daily Wh × days between charges ÷ (nominal volts × 0.85), rounded up to a real battery: 100Ah, 200Ah or 314Ah at 12V and 48V, 100Ah, 200Ah or 230Ah at 24V.</li>"
                "<li><b>Solar refill</b> = panel watts × peak sun hours × 0.75. The 0.75 is a deliberately conservative planning figure for what reaches the battery as stored energy after heat, dirt, wiring, controller and charging losses. The panel watts needed to refill one day of use is daily Wh ÷ (peak sun hours × 0.75).</li></ol>",
                "<p>The input that matters most is <b>average</b> watts, not the nameplate. A fridge's compressor cycles on and off, so a 45W 12V fridge averages about 18W in a cool room; the <a href='/12v-100ah-lifepo4-battery/#fridge-runtime'>fridge guide</a> works through that duty-cycle math. A plug-in energy meter or a battery monitor's shunt reading over a day or two replaces every typical figure in the load list. Peukert's effect, the capacity loss at high current that matters a lot for lead-acid, is small for LiFePO4 at the currents these loads draw, so the method leaves it out; cold is the bigger real-world factor, and the <a href='/lifepo4-cold-weather-charging/'>cold-weather charging guide</a> covers it.</p>",
            ]),
            ("Worked examples", [
                "<table><thead><tr><th>Setup</th><th>Watt-hours a day from the battery</th><th>Days between charges</th><th>Ah needed</th><th>Smallest single battery</th></tr></thead><tbody>"
                "<tr><td>12V: compressor fridge, 18W average, DC</td><td class='num'>432</td><td class='num'>2</td><td class='num'>~80</td><td><a href='/12v-100ah-lifepo4-battery/'>12V 100Ah</a></td></tr>"
                "<tr><td>12V: home fridge, 53W average, through an inverter</td><td class='num'>1,496</td><td class='num'>1</td><td class='num'>~138</td><td><a href='/12v-200ah-lifepo4-battery/'>12V 200Ah</a></td></tr>"
                "<tr><td>12V: CPAP with heated humidifier, 75W for 8 hours, DC converter</td><td class='num'>667</td><td class='num'>3 nights</td><td class='num'>~184</td><td><a href='/12v-200ah-lifepo4-battery/'>12V 200Ah</a></td></tr>"
                "<tr><td>12V: mixed van loads, 50W average all day, DC</td><td class='num'>1,200</td><td class='num'>2</td><td class='num'>~221</td><td><a href='/12v-314ah-lifepo4-battery/'>12V 314Ah</a></td></tr>"
                "<tr><td>24V: RV, 1,500Wh a day of AC loads through an inverter</td><td class='num'>1,765</td><td class='num'>2</td><td class='num'>~163</td><td><a href='https://24vlifepo4battery.com/24v-200ah-lifepo4-battery/'>24V 200Ah</a></td></tr>"
                "<tr><td>48V: cabin, 4,000Wh a day through an inverter</td><td class='num'>4,706</td><td class='num'>2</td><td class='num'>~217</td><td><a href='https://48vlifepo4battery.com/48v-314ah-lifepo4-battery/'>48V 314Ah</a></td></tr>"
                "</tbody></table>",
                "<p>Each row is the formula above and nothing else. Three patterns show up quickly. Days between charges multiplies everything, so solar or a DC-DC charger that refills the bank daily can halve the battery you need: the 12V van row needs about 400W of panels at 4 peak sun hours to refill each day (1,200 ÷ (4 × 0.75)), and the <a href='/12v-lifepo4-battery-for-solar/'>solar sizing guide</a> covers the refill side. An inverter costs about 15% before the appliance even starts, which is why DC versions of fridges and fans stretch a battery further. And the same energy needs half the amp-hours at 24V and a quarter at 48V, which is why big banks move up in voltage; the <a href='https://24vlifepo4battery.com/12v-vs-24v-vs-48v-solar-system/'>12V vs 24V vs 48V comparison</a> works through when that pays. For a full van audit with more margin built in (it plans at 80% usable rather than 85%), use the <a href='/van-life-battery-sizing/'>van-life sizing worksheet</a>.</p>",
            ]),
            ("From amp-hours to a battery", [
                "<p>Once you have an amp-hour figure, round up to a real capacity class. On this site the tracked 12V classes are 100Ah, 200Ah and 314Ah, and the live table below ranks every model in them by price per watt-hour. 24V and 48V results link to the matching pages on our sister trackers, <a href='https://24vlifepo4battery.com/'>24vlifepo4battery.com</a> and <a href='https://48vlifepo4battery.com/'>48vlifepo4battery.com</a>, which rank those batteries the same way. Bigger classes usually cost less per Wh because one case and one BMS carry more energy; the cheapest stored energy in this 12V range today is ${minppw}/Wh ({cheap_title} at {cheap_price}). If the answer is more than one battery, build the bank from identical units bought together; the <a href='/add-different-capacity-lifepo4-battery/'>mixed-capacity page</a> explains why adding a different size later causes trouble. The other checks before you buy (low-temperature charging, BMS current, monitoring) are on the <a href='/how-to-choose/'>buying guide</a>.</p>",
            ]),
            ("Link to or cite this calculator", [_RTC_CITE]),
        ],
        "faqs": [
            ("How do I calculate how long a LiFePO4 battery will last?",
             "Multiply the nominal voltage (12.8V for 12V, 25.6V for 24V, 51.2V for 48V) by the amp-hours and by 0.85 for usable capacity, then divide by the load's average watts. Take off about 15% if the load runs through an inverter, or 10% through a DC converter. A 12V 100Ah battery running a 50W DC load lasts about 12.8 × 100 × 0.85 ÷ 50 = 21.8 hours."),
            ("How many amp-hours do I need?",
             "Add up the watt-hours your loads use in a day (watts × hours each), dividing each load by its conversion factor (1 for DC, 0.9 through a DC converter, 0.85 through an inverter). Multiply by the days between charges, then divide by the nominal voltage × 0.85: 10.88 at 12V, 21.76 at 24V or 43.52 at 48V. Round up to the next battery class."),
            ("How long will a 24V or 48V 100Ah LiFePO4 battery last?",
             "A 24V 100Ah battery holds 2,560Wh, about 2,176Wh usable, so it runs a 100W DC load for about 21.8 hours or about 18.5 hours through an inverter. A 48V 100Ah holds 5,120Wh, about 4,352Wh usable: about 43.5 hours at 100W DC, or about 37 hours through an inverter."),
            ("How much solar do I need to recharge my battery?",
             "Divide the watt-hours you use a day by peak sun hours × 0.75. A van using 1,200Wh a day in a place with 4 peak sun hours needs about 1,200 ÷ 3 = 400W of panels to put back one day's use. In a northern winter with 2 peak sun hours, the same use needs about 800W, or a bank big enough to bridge the gap."),
            ("Can I share or link to my calculator results?",
             "Yes. Press 'Copy a link to these results' under the calculator. The link stores your voltage, loads, battery and solar figures in the address, so anyone who opens it sees the same setup and numbers. Nothing is sent to us or saved anywhere; the figures live only in the link."),
            ("Does an inverter reduce battery runtime?",
             "Yes, by roughly 15%: conversion losses plus the inverter's own idle draw. Running a load on DC where a DC version exists, such as a 12V compressor fridge, avoids that loss entirely."),
        ],
        "related": ["van-life-battery-sizing", "how-long-will-a-12v-lifepo4-battery-run", "how-long-will-12v-100ah-run-a-fridge", "12v-lifepo4-battery-for-solar", "12v-200ah-lifepo4-battery"],
    },
]

# Templated runtime pages, "how long will a 12V <capacity> battery run a
# <appliance>" (2026-12-13, growth experiment on a test site): one hub plus
# 23 load x capacity pages, generated in content_runtime_matrix.py on the
# same single method as the calculator above. Matrix pages carry
# "card": False so the homepage lists only the hub.
# Folded Dec 22, 2026 (Jay: "Fold them in"): the hub and the 23 matrix
# pages are no longer generated; their tables live on the three capacity
# pages and the calculator page (see content_runtime_matrix.py).

# 48V battery bank size calculator (2026-12-14, growth experiment on a test
# site; rolls the 12V runtime calculator out to the 48V flagship). Uses the
# 48V site's own sizing method from the off-grid guide (nameplate = daily
# kWh x days / 0.8 usable), so the calculator and the off-grid sizing table
# agree. The JS block contains no {placeholders}; fmt() leaves it untouched.
# Live $/Wh reaches the script through data- attributes on the form string,
# which fmt() does fill.
GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "48v-battery-bank-calculator",
        "updated": "2026-12-14",
        "title": "How Many 48V LiFePO4 Batteries Do I Need? Battery Bank Size Calculator",
        "desc": "Free 48V battery bank calculator: enter your daily kWh and the days the bank must carry you, and get the nameplate kWh plus how many 48V 100Ah, 200Ah or 314Ah batteries that takes, with a dated battery-cost benchmark when available.",
        "h1": "How Many 48V Batteries Do I Need? 48V Battery Bank Size Calculator",
        "blurb": "Daily kWh and days of autonomy in, number of 48V 100Ah, 200Ah or 314Ah batteries out, with a batteries-only benchmark when recent prices are available. The formula is on the page.",
        "lede": "<b>Nameplate kWh needed = daily kWh × days the bank must carry you ÷ 0.8</b>, then divide by one battery's energy: 5.12kWh for a 48V 100Ah, 10.24kWh for a 200Ah, about 16.1kWh for a 314Ah, and round up. So a home using 10kWh a day that wants two sunless days needs 25kWh of nameplate: <b>five 48V 100Ah batteries</b>, three 200Ah or two 314Ah. The calculator below does that math for your numbers and shows a dated comparison benchmark when recent prices are available.",
        "filter": "ah90_330",
        "table_heading": "48V LiFePO4 batteries from 100Ah to 314Ah, ranked by $/Wh",
        "sections": [
            ("The calculator", [
                "<form id='bbc' class='calc' action='#' onsubmit='return false' data-low='{minppw}' data-med='{medppw}'>",
                "<p><label for='bbc-use'><b>Start from a typical household</b> (optional; the same planning figures as the <a href='/off-grid-48v-battery-bank/'>off-grid sizing table</a>)</label><br>"
                "<select id='bbc-use'><option value=''>Pick a starting point, or type your own kWh below</option>"
                "<option value='3'>Weekend cabin or outage essentials: lights, fridge, internet, phones (about 3kWh a day)</option>"
                "<option value='8'>Frugal full-time home, gas heat and cooking (about 8kWh a day)</option>"
                "<option value='15'>Homestead with well pump, workshop, laundry (about 15kWh a day)</option>"
                "<option value='25'>Comfort off-grid with mini-splits or EV top-ups (about 25kWh a day)</option>"
                "</select></p>"
                "<p><label for='bbc-kwh'><b>Energy used per day</b> (kWh)</label><br><input id='bbc-kwh' type='number' min='0' step='any' inputmode='decimal' value='10'></p>"
                "<p><label for='bbc-d'><b>Days the bank must carry you</b> (outage length, or sunless days off-grid)</label><br><input id='bbc-d' type='number' min='0' step='any' inputmode='decimal' value='2'></p>"
                "<p><label><input id='bbc-inv' type='checkbox'> <b>Add inverter loss</b> (about 15%; tick it if your kWh figure is the 120/240V side, such as a utility bill)</label></p>"
                "</form>"
                "<div id='bbc-out' class='calc-out' aria-live='polite'><p><b>Result:</b> turn on JavaScript to see live results, or use the formula: nameplate kWh = daily kWh × days ÷ 0.8, then divide by 5.12 (100Ah), 10.24 (200Ah) or 16.08 (314Ah) and round up. 10kWh a day for 2 days: 10 × 2 ÷ 0.8 = 25kWh, so five 48V 100Ah batteries.</p></div>",
                "<style>.calc select,.calc input[type=number]{width:100%;max-width:460px}.calc p{margin:10px 0}.calc-out{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:14px 0;background:#fff}.calc-out table{margin:8px 0}</style>",
                "<script>(function(){var f=document.getElementById('bbc'),out=document.getElementById('bbc-out');if(!f||!out)return;"
                "function q(id){return document.getElementById(id);}"
                "function num(id,d){var v=parseFloat(q(id).value);return isFinite(v)&&v>=0?v:d;}"
                "var low=parseFloat(f.getAttribute('data-low')),med=parseFloat(f.getAttribute('data-med'));"
                "function usd(x){return '$'+Math.round(x).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');}"
                "var CLS=[[5120,'/48v-100ah-lifepo4-battery/','48V 100Ah (5.12kWh)'],[10240,'/48v-200ah-lifepo4-battery/','48V 200Ah (10.24kWh)'],[16077,'/48v-314ah-lifepo4-battery/','48V 314Ah (about 16.1kWh)']];"
                "function calc(){var k=num('bbc-kwh',0),d=num('bbc-d',1),inv=q('bbc-inv').checked;"
                "if(!(k>0)||!(d>0)){out.innerHTML='<p><b>Result:</b> enter the kWh you use per day and the number of days.</p>';return;}"
                "var need=k*1000*d/0.8/(inv?0.85:1),rows='',big=false;var ts=q('fetched'),age=ts?Date.now()-Date.parse(ts.getAttribute('data-ts')):NaN;var showCost=age>=0&&age<=72*36e5&&isFinite(low)&&low>0;"
                "for(var i=0;i<CLS.length;i++){var n=Math.ceil(need/CLS[i][0]),wh=n*CLS[i][0];if(n>16)big=true;"
                "rows+='<tr><td><a href=\\''+CLS[i][1]+'\\'>'+CLS[i][2]+'</a></td><td class=\\'num\\'>'+n+'</td><td class=\\'num\\'>'+(wh/1000).toFixed(1)+' kWh</td>'"
                "+(showCost?'<td class=\\'num\\'>'+usd(wh*low)+(isFinite(med)&&med>0?' to '+usd(wh*med):'')+'</td>':'')+'</tr>';}"
                "var costHead=showCost?'<th>Battery cost benchmark</th>':'';"
                "out.innerHTML='<p><b>Nameplate needed:</b> <b>'+(need/1000).toFixed(1)+' kWh</b> ('+k+' kWh a day × '+d+' day'+(d===1?'':'s')+' ÷ 0.8 usable'+(inv?' ÷ 0.85 inverter':'')+').</p>'"
                "+'<table><thead><tr><th>Build it from</th><th>Batteries</th><th>Bank nameplate</th>'+costHead+'</tr></thead><tbody>'+rows+'</tbody></table>'"
                "+(big?'<p class=\\'note\\'>More than 16 batteries in one class: most models list a parallel limit between 4 and 16 units, so check the product page, or use the larger class.</p>':'')"
                "+'<p class=\\'note\\'>'+(showCost?'Illustrative estimate based on the dated tracked 48V models below, not a quote for this capacity class. Batteries only.':'Price estimate unavailable: the snapshot is missing, invalid or more than 72 hours old. Battery sizing above is unchanged.')+'</p>';}"
                "q('bbc-use').addEventListener('change',function(){if(!this.value)return;q('bbc-kwh').value=this.value;calc();});"
                "f.addEventListener('input',calc);f.addEventListener('change',calc);var priceTs=q('fetched');if(priceTs){var priceExpiry=Date.parse(priceTs.getAttribute('data-ts'))+72*36e5+1-Date.now();if(priceExpiry>0&&priceExpiry<=72*36e5+1)setTimeout(calc,priceExpiry);}calc();})();</script>",
            ]),
            ("The method, stated once", [
                "<p>Every number in the calculator comes from the same sizing rule as this site's <a href='/off-grid-48v-battery-bank/'>off-grid 48V battery bank</a> guide, so the two can never disagree:</p>",
                "<ol><li><b>Energy to cover</b> = kWh used per day × the days the bank must carry you. For a grid-tied home that is the outage you plan for; off-grid it is the run of sunless days before the generator starts.</li><li><b>Nameplate needed</b> = energy to cover ÷ 0.8. Planning to use about 80% of rated capacity leaves headroom for the BMS cutoff, cold mornings and an ageing bank, and it extends cycle life on a bank that cycles daily.</li><li><b>Batteries</b> = nameplate needed ÷ one battery's energy, rounded up. A 48V battery is 51.2V nominal, so a 100Ah holds 5.12kWh, a 200Ah holds 10.24kWh and a 314Ah holds about 16.1kWh.</li><li><b>Inverter loss</b> (optional): if your daily kWh is measured on the AC side, such as a utility bill or a smart-panel reading, divide by 0.85 as well, the same inverter figure this battery network uses for runtime tables.</li></ol>",
                "<p>The input that matters most is the daily kWh, and the best source is a measurement: a utility bill's monthly kWh divided by the days in the period, a smart meter's daily chart, or an energy monitor on the panel. For a backup bank, total only the circuits you will actually run during an outage, which is usually far less than the bill.</p>",
            ]),
            ("Worked examples", [
                "<table><thead><tr><th>Use case</th><th>kWh per day</th><th>Days</th><th>Nameplate needed</th><th>48V 100Ah</th><th>48V 200Ah</th><th>48V 314Ah</th></tr></thead><tbody>"
                "<tr><td>Outage essentials for one day</td><td class='num'>3</td><td class='num'>1</td><td class='num'>3.75kWh</td><td class='num'>1</td><td class='num'>1</td><td class='num'>1</td></tr>"
                "<tr><td>Weekend cabin</td><td class='num'>3</td><td class='num'>2</td><td class='num'>7.5kWh</td><td class='num'>2</td><td class='num'>1</td><td class='num'>1</td></tr>"
                "<tr><td>Frugal full-time home</td><td class='num'>8</td><td class='num'>2</td><td class='num'>20kWh</td><td class='num'>4</td><td class='num'>2</td><td class='num'>2</td></tr>"
                "<tr><td>10kWh-a-day home</td><td class='num'>10</td><td class='num'>2</td><td class='num'>25kWh</td><td class='num'>5</td><td class='num'>3</td><td class='num'>2</td></tr>"
                "<tr><td>Homestead</td><td class='num'>15</td><td class='num'>2</td><td class='num'>37.5kWh</td><td class='num'>8</td><td class='num'>4</td><td class='num'>3</td></tr>"
                "</tbody></table>",
                "<p>Each row is the formula above and nothing else. Two patterns stand out. Days multiply everything, so an array big enough to refill the bank on a short winter day does more for an off-grid home than another battery (the batteries sold for that job are on the <a href='/solar-storage-batteries/'>solar storage page</a>). And rounding up favours the bigger classes at some sizes: 25kWh takes five 100Ah modules (25.6kWh) or two 314Ah batteries (32.2kWh), so compare the bank totals, not just the count.</p>",
            ]),
            ("From a count to a bank you can buy", [
                "<p>Once you have a count, compare the classes on price per watt-hour, not price per box. Bigger 48V batteries usually cost less per Wh because one case and one BMS carry more energy; the dated table below compares tracked models when prices are fresh. Modules win on redundancy and let you grow 5.12kWh at a time; single large batteries win on wiring and cost. That trade-off is laid out on the <a href='/48v-314ah-lifepo4-battery/'>48V 314Ah page</a>, and the wiring and matching rules for more than one battery are in the <a href='/48v-lifepo4-series-parallel-guide/'>48V series and parallel guide</a>. Build a parallel bank from one brand and model bought together, and check that the battery's comms protocol is on your inverter's list; inverter sizing is on the <a href='/what-size-inverter-for-48v-battery-bank/'>what size inverter</a> page. For outage-only backup with a grid connection, the <a href='/whole-home-battery-backup/'>whole-home backup guide</a> sizes the bank against outage loads instead of daily cycling.</p>",
            ]),
        ],
        "faqs": [
            ("How many 48V batteries do I need?",
             "Multiply the kWh you use per day by the days the bank must carry you, divide by 0.8, then divide by one battery's energy and round up: 5.12kWh for a 48V 100Ah, 10.24kWh for a 200Ah, about 16.1kWh for a 314Ah. A home using 10kWh a day that wants two days of autonomy needs 25kWh of nameplate: five 100Ah, three 200Ah or two 314Ah batteries."),
            ("How many kWh is a 48V 100Ah battery?",
             "A 48V LiFePO4 battery is 51.2V nominal, so 51.2V × 100Ah = 5.12kWh of nameplate energy. Planning at 80% usable gives about 4.1kWh per battery per cycle."),
            ("How big a 48V battery bank do I need to run a house?",
             "Start from your daily kWh: a utility bill's monthly kWh divided by the days in the billing period. For whole-home backup through an outage, multiply by the outage days, divide by 0.8 for usable headroom and by 0.85 for inverter loss. For essentials only, total just the circuits you will run, which is often 3 to 8kWh a day."),
            ("Why does the calculator divide by 0.8?",
             "Planning to use about 80% of rated capacity leaves a reserve for the BMS low-voltage cutoff, cold weather and capacity lost as the bank ages, and shallower daily cycles extend LiFePO4 cycle life. It is the same figure this site's off-grid sizing table uses."),
            ("Is it better to buy several 48V 100Ah batteries or one big 314Ah battery?",
             "Several modules give redundancy (one can fail while the rest keep running) and let you grow in 5.12kWh steps. One large battery is usually cheaper per watt-hour and simpler to wire. Compare the live $/Wh of each class in the table on this page before you choose."),
        ],
        "related": ["off-grid-48v-battery-bank", "whole-home-battery-backup", "48v-314ah-lifepo4-battery"],
    },
]

# Golf cart lithium Ah + range calculator (2026-12-15, growth experiment on a
# test site; audience research 2026-12-14, Buggies Gone Wild threads). Two Ah
# answers side by side: the forum's 1/3 rule (quoted, labelled as a rule of
# thumb) and an energy match (lead-acid at 50% depth vs lithium at the site's
# 80% usable). No miles-per-Ah constant is printed: range comes from the
# reader's own Wh per mile or from two cited forum reports. It names no pack:
# the feed has no discharge ratings, so it can't tell which ones fit a cart.
# The script block has no {placeholders}; fmt() leaves it untouched.
GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "golf-cart-lithium-battery-calculator",
        "picks": False,  # the feed has no current limits, so no pack can be named as the one to buy for the cart just entered
        "updated": "2026-12-30",
        "title": "Golf Cart Lithium Battery Calculator: How Many Ah Replace Your Lead-Acid Set?",
        "desc": "Free golf cart lithium calculator: enter your lead-acid set, battery current and daily miles to get the 48V lithium Ah you need, your range, and the discharge rating to look for. Prices of 48V golf packs refreshed {date}.",
        "h1": "Golf Cart Lithium Battery Calculator: How Many Ah Replace Your Lead-Acid Set?",
        "blurb": "Old lead-acid set, battery current and daily miles in; lithium Ah, range and minimum discharge rating out.",
        "lede": "Golf cart forums use a rule of thumb: <b>about one third of your lead-acid amp-hours in lithium gives the same range</b> (\"180 ah LA = 60 ah lithium\"). Matching usable energy instead, with lead-acid at half depth and lithium at 80%, lands higher: <b>about 100Ah for a common set of six 8V 170Ah batteries</b>, which is close to what one installer who has converted about 20 carts recommends (\"90aH minimum, 105aH is better\" if you live 2 or more miles from the course). The calculator below works both numbers for your cart, estimates range from your own watt-hours per mile, and names the continuous discharge rating to look for.",
        "filter": "golf",
        "table_heading": "48V golf cart lithium packs, ranked by $/Wh",
        "sections": [
            ("The calculator", [
                "<form id='gcc' class='calc' action='#' onsubmit='return false'>"
                "<p><label for='gcc-n'><b>Lead-acid batteries in the cart now</b></label><br><input id='gcc-n' type='number' min='1' step='1' inputmode='numeric' value='6'></p>"
                "<p><label for='gcc-v'><b>Volts per battery</b></label><br><select id='gcc-v'><option value='6'>6V</option><option value='8' selected>8V</option><option value='12'>12V</option></select></p>"
                "<p><label for='gcc-ah'><b>Amp-hours per battery</b> (on the label; 20-hour rating)</label><br><input id='gcc-ah' type='number' min='0' step='any' inputmode='decimal' value='170'></p>"
                "<p><label for='gcc-a'><b>Most amps your controller can draw from the battery</b> (optional). Count every mode that is switched on: a peak or boost mode can go above the battery limit in its settings. The manual or the maker can tell you. The number printed on a controller is often its motor amps, so don't use that one</label><br><input id='gcc-a' type='number' min='0' step='any' inputmode='decimal' placeholder='amps from the battery'></p>"
                "<p><label for='gcc-mi'><b>Miles you need on one charge</b> (optional; your longest day, round trip)</label><br><input id='gcc-mi' type='number' min='0' step='any' inputmode='decimal' placeholder='for example 12'></p>"
                "<p><label for='gcc-lam'><b>Miles the lead-acid set gave when it was healthy</b> (optional; the best source for your cart's energy use)</label><br><input id='gcc-lam' type='number' min='0' step='any' inputmode='decimal' placeholder='for example 20'></p>"
                "<p><label for='gcc-w'><b>Or watt-hours per mile</b> (optional; used only if the box above is empty)</label><br><select id='gcc-w'><option value=''>I don't know</option>"
                "<option value='220'>About 220 Wh a mile (one forum report: 30Ah pack, about 7 miles at 15 to 19 mph, mostly flat)</option>"
                "<option value='128'>About 128 Wh a mile or less (one forum report: 100Ah, at least 40 miles, flat neighbourhood roads)</option>"
                "<option value='custom'>Type my own</option></select> <input id='gcc-wc' type='number' min='0' step='any' inputmode='decimal' placeholder='Wh per mile' style='display:none;margin-top:6px'></p>"
                "<p><label><input id='gcc-h' type='checkbox'> <b>Hills, heavy loads or lifted with big tires</b> (adds a 20% reserve to the Ah for your miles; a planning margin, not a measured figure)</label></p>"
                "</form>"
                "<div id='gcc-out' class='calc-out' aria-live='polite'><p><b>Result:</b> turn on JavaScript to see live results, or use the method below: lead-acid Ah ÷ 3 for the forum rule; batteries × volts × Ah × 0.5 ÷ 40.96 for the energy match. Six 8V 170Ah batteries: 170 ÷ 3 ≈ 57Ah by the rule, 8,160Wh × 0.5 ÷ 40.96 ≈ 100Ah by energy.</p></div>",
                "<style>.calc select,.calc input[type=number]{width:100%;max-width:460px}.calc p{margin:10px 0}.calc-out{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:14px 0;background:#fff}.calc-out table{margin:8px 0}</style>",
                r"""<script>(function(){
var f=document.getElementById("gcc"),out=document.getElementById("gcc-out");if(!f||!out)return;
function q(id){return document.getElementById(id);}
function num(id){var v=parseFloat(q(id).value);return isFinite(v)&&v>0?v:0;}
function r1(x){return (Math.round(x*10)/10).toString();}
q("gcc-w").addEventListener("change",function(){q("gcc-wc").style.display=this.value==="custom"?"":"none";});
function calc(){
var n=num("gcc-n"),v=parseFloat(q("gcc-v").value),ah=num("gcc-ah"),amps=num("gcc-a"),mi=num("gcc-mi"),lam=num("gcc-lam"),hills=q("gcc-h").checked;
if(!(n>0)||n%1||!(ah>0)){out.innerHTML="<p><b>Result:</b> enter how many lead-acid batteries the cart has, as a whole number, and their amp-hours.</p>";return;}
var setV=n*v,laWh=setV*ah,usableLi=51.2*0.8;
var ruleAh=ah*(setV/48)/3,energyAh=laWh*0.5/usableLi;
var whpm=0,src="";
if(lam>0){whpm=laWh*0.5/lam;src="from the "+r1(lam)+" miles your lead-acid set gave: "+Math.round(laWh*0.5)+"Wh usable ÷ "+r1(lam);}
else{var sel=q("gcc-w").value;if(sel==="custom"){whpm=num("gcc-wc");src="your figure";}else if(sel){whpm=parseFloat(sel);src="a single forum report, so treat it as a rough guide";}}
var needAh=(mi>0&&whpm>0)?mi*whpm/usableLi*(hills?1.2:1):0;
var target=needAh>0?needAh:energyAh;
var h="";
if(setV!==48)h+="<p class='note'>Your set is "+setV+"V. The Ah figures below are for a 48V pack, so use them only as a guide and buy a pack made for "+setV+"V. The packs in the table on this page are 48V.</p>";
h+="<p><b>Your lead-acid set:</b> "+n+" × "+v+"V × "+r1(ah)+"Ah = <b>"+setV+"V, "+Math.round(laWh).toLocaleString("en-US")+"Wh</b> on the label, about "+Math.round(laWh*0.5).toLocaleString("en-US")+"Wh usable at half depth.</p>";
h+="<table><thead><tr><th>Method</th><th>48V lithium Ah</th></tr></thead><tbody>"
+"<tr><td>Forum rule of thumb (one third of lead-acid Ah)</td><td class='num'>"+Math.round(ruleAh)+"Ah</td></tr>"
+"<tr><td>Energy match (lead-acid 50% usable, lithium 80% usable)</td><td class='num'>"+Math.round(energyAh)+"Ah</td></tr>"
+(needAh>0?"<tr><td>For "+r1(mi)+" miles at "+Math.round(whpm)+" Wh a mile"+(hills?", plus 20% reserve":"")+"</td><td class='num'><b>"+Math.round(needAh)+"Ah</b></td></tr>":"")
+"</tbody></table>";
if(whpm>0){h+="<p><b>Range estimate</b> at "+Math.round(whpm)+" Wh a mile, "+src+". 60Ah about "+Math.round(60*usableLi/whpm)+" miles, 100Ah about "+Math.round(100*usableLi/whpm)+" miles, 150Ah about "+Math.round(150*usableLi/whpm)+" miles, using 80% of the pack.</p>";}
else{h+="<p class='note'>Add the miles your lead-acid set gave, or a watt-hours-per-mile figure, to see range in miles.</p>";}
if(amps>0){h+="<p><b>Discharge rating to look for:</b> a pack (or a parallel set of one model) whose <b>continuous</b> rating is at least <b>"+Math.ceil(amps)+"A</b>, the most your controller can draw from the battery. A short peak rating does not count. "+(setV===48?"If the pack's page also gives a power limit for carts, the pack has to meet that too. As an estimate, those amps are about "+(Math.ceil(amps*51.2/10)*10).toLocaleString("en-US")+"W at the pack's nominal 51.2V, and more at a higher voltage, so check the most watts your cart draws from the battery over its whole voltage range before you buy. ":"")+"If the pack you want is rated lower, choose a pack or a set with a higher rating. Turning the controller's battery limit down is an option only if the controller's maker confirms that the limit then holds in every mode, a peak mode included.</p>";}
else{h+="<p class='note'>Add the most amps your controller can draw from the battery to see the discharge rating to look for. Forum figure for a stock cart: up to about 150 to 160A on a hard start, about 60A cruising.</p>";}
if(setV===48)h+="<p><b>What to look for:</b> one 48V pack of at least <b>"+Math.ceil(target)+"Ah</b>"+(amps>0?" rated for at least <b>"+Math.ceil(amps)+"A continuous</b>":"")+", or a parallel set of one model that adds up to it. The <a href='/golf-cart-batteries/'>golf cart battery guide</a> lists the packs we track with their prices and the continuous ratings we have checked. Confirm both limits, amps and power, on the pack's own page before you order.</p>";
h+="<p class='note'>Planning estimate on the method below. Lead-acid capacity falls with age and heavy current, so a tired set gave less than its label; your own range on the old set is the best input.</p>";
out.innerHTML=h;}
f.addEventListener("input",calc);f.addEventListener("change",calc);
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",calc);else calc();})();</script>""",
            ]),
            ("Where the two Ah numbers come from", [
                "<p>The question in nearly every conversion thread is the same: my lead-acid set was so many amp-hours, how much lithium do I need? There are two honest ways to answer it, and the calculator shows both.</p>",
                "<ol><li><b>The forum rule of thumb: one third.</b> On Buggies Gone Wild, a reply to a 2003 EZGO TXT owner put it plainly: <a href='https://buggiesgonewild.com/showthread.php?p=1988346' rel='nofollow noopener' target='_blank'>\"You need about 1/3 the ah in lithium of what your LA batteries were to give equal range. Example, 180 ah LA = 60 ah lithium.\"</a> (Capt. Lenny, 2024-05-31). The owner, who had six 8V 170Ah batteries, did the math: \"The 1/3rd # should be about 60ah.\" It is a rule people use because lead-acid gives up far less than its label under a cart's heavy current, but it is a rule of thumb, not a measurement.</li>"
                "<li><b>The energy match.</b> Multiply out the old set (batteries × volts × Ah), take half of it as usable, because deep-cycle lead-acid is normally run to about half depth to protect its life, and divide by what a 48V lithium pack gives per amp-hour at the 80% usable this site uses for every 48V sizing page (51.2V × 0.8 = 40.96Wh per Ah). Six 8V 170Ah batteries: 8,160Wh × 0.5 ÷ 40.96 ≈ <b>100Ah</b>.</li></ol>",
                "<p>The gap between the two is the real-world wiggle room, and installers tend to buy toward the top of it. One who has converted about 20 carts wrote that if the owner plays golf and lives 2 or more miles from the course, <a href='https://www.buggiesgonewild.com/showthread.php?t=195675' rel='nofollow noopener' target='_blank'>\"I will recommend 90aH minimum, 105aH is better\"</a>, and that closer to the course \"they can get away with 60aH batteries\" (Evans224, 2024-05-05). He also notes an EZGO RXV \"needs at least 90aH because of the stupid motor braking system.\"</p>",
            ]),
            ("Range: why there is no miles-per-amp-hour number here", [
                "<p>Range depends on speed, hills, tires, weight and stop-and-go, so any single \"miles per Ah\" figure is a guess. The calculator uses <b>watt-hours per mile</b> instead, and the best source is your own cart: the miles your lead-acid set gave when it was healthy, divided into its usable energy. If you do not know it, two forum reports give a rough band, and they are only that:</p>",
                "<ul><li>About <b>220Wh a mile</b>: \"I got about 7 miles on a 30ah epoch running 15-19mph in an RXV on mostly flat land\" (TheCartBoy, <a href='https://buggiesgonewild.com/showthread.php?p=1988346' rel='nofollow noopener' target='_blank'>Buggies Gone Wild</a>, 2024-05-31). A 48V 30Ah pack holds 1,536Wh; ÷ 7 miles ≈ 220Wh a mile, assuming the pack was run close to empty.</li>"
                "<li>About <b>128Wh a mile or less</b>: four 12V 100Ah lithium batteries, \"a range of at least 40 miles\" on \"flat roads\" in south Florida (zipperman19, same thread, 2024-06-01). Four 12.8V × 100Ah = 5,120Wh; ÷ 40 miles = 128Wh a mile, and less if the range is longer.</li></ul>",
                "<p>Those two carts differ by more than 1.5 times in energy per mile, which is exactly why the calculator asks for your own number first. Once you have it, range is simple: pack Ah × 51.2V × 0.8 ÷ watt-hours per mile.</p>",
            ]),
            ("The discharge rating matters as much as the Ah", [
                "<p>Lead-acid never refuses current; it just sags. A lithium pack's BMS allows more than the continuous rating only for a short time, if at all, and then cuts off (one LiTime pack is rated 100A continuous and 200A for two minutes), so a pack with plenty of Ah can still shut the cart down on a hill. In a 2022 thread about a 48V 100Ah pack with a 100A BMS, an experienced member answered: <a href='https://www.buggiesgonewild.com/showthread.php?t=187889' rel='nofollow noopener' target='_blank'>\"100 amp BMS that battery will never work in a golf cart. You'll constantly be tripping the BMS and shutting the cart down, especially with a 500A alltrax.\"</a> (CP241, 2022-11-29). The same member's numbers for a stock cart: \"up to about 150-160 amps from a hard heavy accel from a stop. Cruising amperage in the 60 amp range at full speed.\"</p>",
                "<p>So the check is: the pack's <b>continuous</b> discharge rating should be at least the most your controller can draw from the battery, with every mode that is switched on counted. The number printed on the controller can be something else: Alltrax's <a href='https://alltraxinc.com/wp-content/uploads/2018/05/Doc113-002-E_XCT-SRX-Toolkit-Manual-1.pdf' rel='nofollow noopener' target='_blank'>programming manual</a> has one setting for the maximum motor amps and another for the maximum battery amps, plus a Peak Amp Mode that lets the controller pull 15% over its maximum rating whenever it is under 50C. The 300A of its <a href='https://alltraxinc.com/ncx-products/' rel='nofollow noopener' target='_blank'>NCX300 stock replacement</a> is a peak, with 125A as the one-hour rating. If the manual doesn't say how much the controller can take from the battery with such a mode on, ask its maker. On the pack's side, a short peak rating (\"300A for 1 second\") is not a continuous rating. The thread's fix for a pack that is rated lower is to turn the controller's current limit down. Do that only if the controller's maker confirms that the battery limit then holds in every mode.</p>",
                "<p>Read the pack's page for a power limit as well. LiTime rates its 60Ah pack at 120A, but the same page gives 4,000W as the most for an electric cart, which is about 78A at 51.2V. "
                "The <a href='/golf-cart-batteries/'>golf cart battery guide</a> shows both limits for each pack we have checked. The pack, or the parallel set, has to meet both.</p>",
            ]),
            ("Before you order", [
                "<p>The Ah and the discharge rating pick the pack; the charger decides whether the conversion works. A lead-acid charger without a LiFePO4 profile will fight the pack's BMS at every charge, which is mistake number one in the <a href='/golf-cart-lithium-conversion-mistakes/'>golf cart lithium conversion mistakes</a> guide, and the settings a 48V lithium pack needs (58.4V cap, no equalization) are in the <a href='/how-to-charge-48v-lifepo4-battery/'>48V LiFePO4 charging guide</a>. For the full list of golf packs and their buying notes, see the <a href='/golf-cart-batteries/'>48V LiFePO4 golf cart batteries</a> page; if the cart will charge in a cold garage, confirm low-temperature charge protection on the product page, and read the <a href='/golf-cart-lithium-winter-storage/'>winter storage guide</a> before the first cold season.</p>",
            ]),
        ],
        "faqs": [
            ("How many amp-hours of lithium do I need to replace my golf cart's lead-acid batteries?",
             "Golf cart forums use a rule of thumb of about one third of the lead-acid amp-hours (180Ah lead-acid to about 60Ah lithium). Matching usable energy, with lead-acid at half depth and lithium at 80%, gives more: about 100Ah of 48V lithium for six 8V 170Ah batteries. Installers often buy toward the higher number if the cart travels a few miles each way."),
            ("Is a 100Ah lithium battery enough for a 48V golf cart?",
             "For most stock carts used for golf and neighbourhood driving, a 48V 100Ah pack matches or beats a six-battery lead-acid set on usable energy. Range still depends on speed, hills and tires, so work it from your cart's watt-hours per mile, and check that the pack's continuous discharge rating covers the most your controller draws from the battery."),
            ("How far will a 48V 100Ah lithium battery go in a golf cart?",
             "Divide its usable energy, about 4,100Wh at 80% of 5,120Wh, by your cart's watt-hours per mile. Two forum reports put carts at roughly 128 to 220Wh a mile, which would mean about 19 to 32 miles, but carts vary that much, so your own lead-acid range is the better input."),
            ("What BMS or discharge rating does a golf cart lithium battery need?",
             "At least the most your controller can draw from the battery, as a continuous rating and not a short peak. Count every mode that is switched on, because a peak mode can go above the battery limit in the settings, and don't use the motor amps printed on the controller. If the battery's maker also gives a power limit for carts, it has to cover the same draw. One forum member puts a stock cart at up to about 150 to 160A on hard acceleration and about 60A cruising, and warns that a 100A BMS will keep tripping in a cart."),
            ("Can I use the calculator for a 36V cart?",
             "The Ah methods work at any voltage, but the packs in the table are 48V. For a 36V cart, use the Ah figures as a guide and buy a pack built for 36V."),
        ],
        "related": ["golf-cart-batteries", "golf-cart-battery-cost", "golf-cart-lithium-conversion-mistakes", "how-to-charge-48v-lifepo4-battery"],
    },
]

# CPAP compatibility notes are editorial only, not battery recommendations.
GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "24v-battery-for-cpap",
        "updated": "2026-12-15",
        "title": "24V Battery for CPAP: What to Confirm Before Relying on Backup Power",
        "desc": "Check model-specific CPAP power compatibility and verified runtime before relying on a battery away from home. A voltage or capacity label alone is not enough.",
        "h1": "24V Power for CPAP: Verify Compatibility and Runtime First",
        "blurb": "What to check with your equipment supplier before depending on backup power for a CPAP.",
        "lede": "A battery's voltage and capacity alone do not tell you whether it can safely power your CPAP or last through the night. We do not recommend a battery or promise a runtime here. Confirm the exact setup with your equipment supplier before relying on it.",
        "editorial_only": True,
        "sections": [
            ("Check the exact device and power source", [
                "<p>Use the instructions for your machine and a power configuration supported by its manufacturer. A shared voltage label is not proof of compatibility. For example, <a href=\"https://www.resmed.com/en-us/products/cpap/battery-and-power-converters/\">ResMed lists power accessories by device</a>; its Air11 DC converter manual specifies a suitable vehicle auxiliary outlet. That is not an endorsement of arbitrary battery packs or adapters.</p>",
            ]),
            ("Verify runtime with your usual therapy settings", [
                "<p>Ask your equipment supplier how to test an approved setup at home with your usual treatment settings, and plan backup power before travelling. If you have an energy estimate, count only complete nights and allow a reserve. Do not change treatment settings to extend runtime.</p>",
                "<p>See the <a href=\"https://12vlifepo4battery.com/12v-battery-for-cpap/\">12V CPAP power checklist</a> for the same safeguards at that voltage.</p>",
            ]),
        ],
        "faqs": [
            ("Can a battery's voltage or capacity label prove it will run my CPAP?",
             "No. Confirm compatibility and test an approved setup with your equipment supplier before relying on it. A capacity label does not establish runtime."),
        ],
    },
]

# ---------- Placement + code guide (2026-12-15, growth worker) ----------
# Graduated from the Ideas row "Server rack: where can I legally put a rack
# battery?" (r/SolarDIY 'Battery Placement issues'). Code facts are the model
# residential rules (2021 IRC R328 / NFPA 855 ch. 15), sourced and dated in
# the page; local adoption varies, and the copy says so.
_PLACEMENT_SRC = ("<p class='note'>Sources, checked December 15, 2026: UL's summary of the 2021 IRC R328 and NFPA 855 "
                  "residential limits (<a href=\"https://code-authorities.ul.com/wp-content/uploads/sites/46/2021/08/ESS-Separation-Max-Quantities-2021-Residential-Requirements-002_TLrev_08272021-002.pdf\">UL Code Authorities, 2021</a>), "
                  "the Town of Woodside residential ESS handout (<a href=\"https://www.woodsideca.gov/DocumentCenter/View/94/Energy-Storage-system-3-foot-separation-requirements-PDF\">same rules numbered R327 in California</a>) "
                  "and San Francisco Fire Department Administrative Bulletin 5.12 (<a href=\"https://www.sf-fire.org/512-energy-storage-systems-r-3-occupancies\">a local version with higher outdoor limits</a>). "
                  "Model code text is not law until your state or city adopts it, and many amend it.</p>")

GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "where-to-install-server-rack-battery",
        "updated": "2026-12-15",
        "title": "Where Can You Put a Server Rack Battery? Garage, Basement, Outdoors and the Code Limits",
        "desc": "Where US residential code lets a server rack battery bank go: garages and outdoors up to 80kWh, basements and utility rooms up to 40kWh, never a bedroom. The 3-foot rules, the heat alarm and what to ask your inspector. Live rack prices refreshed {date}.",
        "h1": "Where to Put a Server Rack Battery: The Room-by-Room Code Rules",
        "blurb": "Garage, basement, utility room, outside wall or shed: what the model residential code allows, the kWh caps per location, and the 3-foot rules.",
        "lede": "Under the model US residential rules (the 2021 International Residential Code, section R328, and NFPA 855 chapter 15), a home battery bank can go in <b>a garage, an accessory building, on an exterior wall or outdoors (up to 80kWh in aggregate), or in a basement, utility room or storage space (up to 40kWh)</b>. It <b>cannot</b> go in a bedroom, in a closet or space that opens into a bedroom, or in ordinary living space. Each unit is capped at 20kWh and units sit 3 feet apart unless the maker's UL 9540A test shows they can be closer. A typical 48V 100Ah rack module stores 5.12kWh, so the 40kWh indoor cap is about seven modules and the 80kWh garage cap about fifteen. Your city may have adopted a different edition or amended it, so treat this as the question list for your inspector, not the final answer.",
        # No ranked table, same reason as the guide above on what these are.
        "sections": [
            ("Location by location: what the model code allows", [
                "<table><thead><tr><th>Location</th><th>Allowed?</th><th>Aggregate cap (model code)</th><th>What else applies</th></tr></thead><tbody>"
                "<tr><td>Attached or detached garage</td><td>Yes</td><td>80kWh</td><td>Barriers where a car could hit it; heat alarm interconnected with the house smoke alarms</td></tr>"
                "<tr><td>Shed, barn or other detached accessory structure</td><td>Yes</td><td>80kWh</td><td>Same unit spacing; freezing is your problem, not the code's (see below)</td></tr>"
                "<tr><td>Exterior wall or outdoors on the ground</td><td>Yes</td><td>80kWh</td><td>At least 3 feet from doors and windows that open into the house; an outdoor-rated enclosure</td></tr>"
                "<tr><td>Basement, utility room, storage space</td><td>Yes</td><td>40kWh</td><td>Finished or noncombustible walls and ceiling; bare wood framing gets 5/8-inch Type X drywall</td></tr>"
                "<tr><td>Bedroom, or a closet or space opening into one</td><td><b>No</b></td><td>None</td><td>Prohibited outright</td></tr>"
                "<tr><td>Living room, office, other habitable space</td><td><b>No</b></td><td>None</td><td>Not on the allowed list</td></tr>"
                "</tbody></table>",
                "<p>The caps are per area, not per house. A 30kWh bank in the basement and a 60kWh bank in the garage each fit the total for their own area. The code also covers the listing, the size of each unit and the space between units, so each bank has to meet those too. Some jurisdictions go further in either direction: San Francisco's fire department, for example, allows more energy outdoors and in detached buildings set well back from property lines, while others add rules of their own. Ask before you buy, because the location decides how many modules you can actually use.</p>",
            ]),
            ("The 20kWh unit cap and the 3-foot spacing, for rack banks", [
                "<p>The model code caps an individual energy storage unit at 20kWh and wants units 3 feet apart. A maker's UL 9540A fire test report can support closer spacing. It doesn't raise the 20kWh cap: a bigger unit, or a bank over the limits above, goes by section 1207 of the International Fire Code instead. Rack banks make this the confusing part: four 5.12kWh modules in one cabinet total 20.48kWh, just over the line, and whether your inspector treats the cabinet or each module as the unit is a local call. Two practical moves: ask the battery maker whether it has a UL 9540A report covering your module count and spacing, and ask the inspector how they count a rack before you fill one.</p>",
                "<p>The same listing question runs underneath all of this: residential code generally expects the system to be listed to UL 9540, not only the module to UL 1973. What each of those standards covers is on our <a href=\"/server-rack-battery-ul-listing/\">UL listing guide</a>.</p>",
            ]),
            ("Garage installs: barriers and the heat alarm", [
                "<p>The garage is where most rack banks end up, and it carries two rules a basement does not. First, a bank in a location subject to vehicle damage needs approved barriers, which in practice means bollards or a wheel stop between the parking space and the rack; mounting the bank out of the car's path is the cheaper fix where the wall allows it. Second, a room with an energy storage system needs smoke alarm coverage, and in a garage (where smoke alarms false-alarm) that means a listed heat alarm or detector interconnected with the house's smoke alarms, so a hot battery wakes the bedrooms.</p>",
                "<p>Garages also freeze. A LiFePO4 bank must not charge below 0&deg;C / 32&deg;F, which matters most for solar-fed banks in unheated garages and sheds; when the heater premium is worth paying is worked out on our <a href=\"/rack-battery-winter-heating-guide/\">self-heating guide</a>.</p>",
            ]),
            ("Outdoors and on exterior walls", [
                "<p>Outdoor installs keep the bank at least 3 feet from doors and windows that open directly into the house, so a battery fire does not vent into the living space. Most server rack modules are built for an indoor rack, not for weather, so an outdoor bank also needs an enclosure the maker approves for outdoor use, plus the temperature range from the spec sheet: summer heat shortens LiFePO4 life just as winter blocks charging.</p>",
            ]),
            ("The questions to take to your building department", [
                "<ul><li>Which edition of the residential code (and NFPA 855) is adopted here, and with what local amendments?</li>"
                "<li>Is a permit needed for my install (grid-tied, backup-only or off-grid), and does an off-grid outbuilding change that?</li>"
                "<li>Do you count a rack cabinet as one unit or each module as a unit for the 20kWh cap and the 3-foot spacing?</li>"
                "<li>Will you accept the battery maker's UL 9540A report for closer spacing?</li>"
                "<li>Does the system need a UL 9540 listing for my exact battery and inverter pairing?</li>"
                "<li>What heat detection and vehicle protection do you want to see in a garage?</li></ul>",
                "<p>Once you know how many kWh the location allows, the <a href=\"/how-many-server-rack-batteries/\">sizing guide</a> turns that into a module count, and the <a href=\"/server-rack-battery-setup-guide/\">setup guide</a> covers addresses, comms cables and the first power-up.</p>",
                _PLACEMENT_SRC,
            ]),
        ],
        "faqs": [
            ("Can I put a server rack battery in my basement?",
             "Under the model residential code, yes: basements, utility rooms and storage spaces are allowed locations, with an aggregate cap of 40kWh (about seven 5.12kWh modules) and finished or noncombustible walls and ceiling. Unfinished wood framing gets 5/8-inch Type X drywall. Your city's adopted code decides the final answer."),
            ("Can a home battery go in a bedroom or closet?",
             "No. The model residential code prohibits energy storage systems in sleeping rooms and in closets or spaces that open directly into sleeping rooms, and does not list other habitable rooms as allowed locations."),
            ("How many kWh of batteries can I put in my garage?",
             "The model code allows up to 80kWh in an attached or detached garage, about fifteen 5.12kWh rack modules, with each unit capped at 20kWh and units 3 feet apart unless the maker's UL 9540A report allows closer spacing. Expect barriers if a car could hit the bank and a heat alarm interconnected with the house smoke alarms."),
            ("How far does an outdoor battery have to be from a window?",
             "At least 3 feet from doors and windows that open directly into the house, under the model residential code. Some jurisdictions add distances from property lines as well."),
        ],
        "related": ["server-rack-battery-ul-listing", "rack-battery-winter-heating-guide", "server-rack-battery-setup-guide"],
    },
]


# Dec 15, 2026 search-demand pass (Semrush US, checked 2026-12-15): pages for
# queries with real monthly volume and no page of their own yet. Volumes at
# the time: "lifepo4 battery charger" 5,400 and "12v lithium battery charger"
# 2,400; "lifepo4 vs lithium ion" 720; "12v 50ah lithium battery" 320 plus
# "12v 50ah lifepo4 battery" 170; "24v 200ah lithium battery" 170 plus
# "24v 200ah lifepo4 battery" 210. Runtime figures use this site's method
# (V x Ah x 0.85 usable / average watts), never another publisher's numbers.

_CHARGER_SRC = ("<p class='note'>Sources, checked December 15, 2026: LiTime, \"Ultimate Guide to Charging a "
                "LiFePO4 Battery\" (August 25, 2025), for the DC-DC, solar-controller, lead-acid-charger and "
                "0V wake-up guidance; the per-maker 12V settings on this site's "
                "<a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> (checked November 24, 2026). "
                "The 24V and 48V ranges are the 12V range scaled by cell count (8 and 16 cells instead of 4). "
                "Your battery's own manual overrides every figure here.</p>")

_LFP_SRC = ("<p class='note'>Source for the chemistry table: Battery University, BU-216 \"Summary Table of "
            "Lithium-based Batteries\" (last updated January 15, 2024), read December 15, 2026. Its figures are "
            "typical cell-level ranges for each chemistry, not ratings for any battery sold on this site.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "12v-50ah-lifepo4-battery",
        "updated": "2026-12-15",
        "title": "12V 50Ah LiFePO4 Battery Prices: Small Packs Ranked by $/Wh",
        "desc": "Every 12V 50Ah-class LiFePO4 battery in the makers' own stores, ranked by price per watt-hour, with runtimes for a trolling motor, fridge and lights. Refreshed {date}.",
        "h1": "12V 50Ah LiFePO4 Batteries, Priced per Watt-Hour",
        "blurb": "The kayak, fish-finder and light-duty size: 640Wh in a case you can carry one-handed, ranked live by $/Wh.",
        "lede": "A 12V 50Ah LiFePO4 battery stores <b>640Wh</b> (12.8V × 50Ah) and is far lighter than a 100Ah pack, which is why it is the usual pick for kayaks, small trolling motors, fish finders and light camping loads. The maker stores we track list <b>{n} models in the 40-60Ah class</b> today, from <b>${minppw}/Wh</b> up to ${maxppw}/Wh. The cheapest stored energy right now is the {cheap_title} at {cheap_price}.",
        "filter": "ah40_60",
        "table_heading": "12V 40-60Ah LiFePO4 batteries, ranked by $/Wh",
        "sections": [
            ("What 640Wh runs", [
                "<p>These runtimes use the same method as every runtime page on this site: 12.8V × 50Ah × 85% usable gives about <b>544Wh delivered</b> to a 12V DC load, divided by the load's average watts. Treat them as planning figures, because real draw depends on the device and how you use it.</p>",
                "<table><thead><tr><th>Load (average draw)</th><th>12V 50Ah</th><th>12V 100Ah, for comparison</th></tr></thead><tbody>"
                "<tr><td>30lb trolling motor, full speed (about 360W)</td><td class='num'>~1.5 hrs</td><td class='num'>~3 hrs</td></tr>"
                "<tr><td>30lb trolling motor, mid speed (about 180W)</td><td class='num'>~3 hrs</td><td class='num'>~6 hrs</td></tr>"
                "<tr><td>12V compressor fridge, cool day (about 18W average)</td><td class='num'>~30 hrs</td><td class='num'>~60 hrs</td></tr>"
                "<tr><td>Starlink Mini on 12V DC, light use (about 25W)</td><td class='num'>~22 hrs</td><td class='num'>~44 hrs</td></tr>"
                "<tr><td>A few 12V LED fixtures (about 10W)</td><td class='num'>~54 hrs</td><td class='num'>~109 hrs</td></tr>"
                "</tbody></table>",
                "<p>The pattern is simple enough: a 50Ah pack does half of whatever a 100Ah pack does. If the 100Ah column is what you actually need, the <a href=\"/12v-100ah-lifepo4-battery/\">100Ah table</a> is usually cheaper per watt-hour, and the <a href=\"/battery-runtime-calculator/\">runtime calculator</a> works the same math for other loads.</p>",
            ]),
            ("Why small packs cost more per watt-hour", [
                "<p>Every battery carries a case, terminals and a BMS whatever its size, so those fixed costs weigh more on a 640Wh pack than on a 1,280Wh one. That is why the $/Wh column on this page usually sits above the 100Ah and 200Ah tables, and why the comparison that matters here is between small packs rather than against the big ones. You are paying for weight and size, which is a fair thing to pay for on a kayak or in a fish house.</p>",
                "<p>Within the class, check the listing before you compare: some 50Ah packs are sold with Bluetooth monitoring or a trolling-motor case, and the 45Ah U1 pack uses a different case size from the 50Ah packs. The Wh column keeps them comparable on energy, and the $/Wh column ranks them on cost.</p>",
            ]),
            ("Three checks before you buy a 50Ah pack", [
                "<ul><li><b>BMS current.</b> The pack's continuous discharge rating has to cover your motor's maximum draw. A 30lb motor at full speed pulls about 30A, so check the listing's rating against your motor's amp chart before you buy.</li>"
                "<li><b>Cold charging.</b> LiFePO4 must not be charged below 0°C / 32°F. For ice fishing or early-season mornings, look for low-temperature charge protection, as the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a> explains.</li>"
                "<li><b>Charger.</b> A small pack wants a small lithium-profile charger, roughly 10-25A for 50Ah. The <a href=\"/lifepo4-battery-charger/\">charger guide</a> covers what to look for.</li></ul>",
            ]),
        ],
        "faqs": [
            ("How many watt-hours is a 12V 50Ah LiFePO4 battery?",
             "640Wh nominal (12.8V × 50Ah). On this site's planning method about 85% of that, roughly 544Wh, is counted as delivered to a 12V DC load."),
            ("How long will a 12V 50Ah lithium battery run a trolling motor?",
             "About 1.5 hours at full speed and about 3 hours at mid speed for a 30lb thrust motor (roughly 360W and 180W). Speed matters more than anything else, so most anglers get a full morning by running mid speed."),
            ("Is a 12V 50Ah LiFePO4 battery worth it over 100Ah?",
             "Only if weight or size decides it. A 50Ah pack usually costs more per watt-hour than a 100Ah pack, so if you have the room and can carry it, the 100Ah class gives more energy for the money. The two tables are live on this site, so compare them the same day."),
            ("What charger do I need for a 12V 50Ah LiFePO4 battery?",
             "A lithium-profile charger with 14.2-14.6V absorption and no equalization, sized around 10-25A for a 50Ah pack. Check the maximum charge current on your battery's spec sheet."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "compact-batteries", "marine-trolling-motor-batteries"],
    },
    {
        "slug": "lifepo4-battery-charger",
        "updated": "2026-12-15",
        "title": "LiFePO4 Battery Charger: Which Type You Need and How to Size It",
        "desc": "What makes a charger safe for a LiFePO4 battery: the voltage settings for 12V, 24V and 48V, how many amps to buy, and when a DC-DC, solar or lead-acid charger works.",
        "h1": "LiFePO4 Battery Chargers: Which One You Need",
        "blurb": "The five kinds of charger that can fill a LiFePO4 pack, the settings each must hold, and the amp size to buy.",
        "lede": "Any charger that holds a <b>LiFePO4 profile</b> can charge a LiFePO4 battery: about <b>14.2-14.6V absorption for a 12V pack</b> (28.4-29.2V for 24V, 56.8-58.4V for 48V), <b>no equalization or desulfation mode</b>, and a charge current inside the maker's limit. The charger you need depends on where the energy comes from, wall power, a vehicle alternator or solar panels, and the amp size depends on the battery's capacity. This page covers both, so you can buy one charger and not two.",
        "filter": None,
        "sections": [
            ("The settings a LiFePO4 charger must hold", [
                "<table><thead><tr><th>Battery</th><th>Absorption (charge) voltage</th><th>Float</th><th>Equalization</th></tr></thead><tbody>"
                "<tr><td>12V (12.8V, 4 cells)</td><td>14.2-14.6V, 14.4V typical</td><td>Off, or about 13.5V for standby use</td><td><b>Off</b></td></tr>"
                "<tr><td>24V (25.6V, 8 cells)</td><td>28.4-29.2V, 28.8V typical</td><td>Off, or about 27.0V for standby use</td><td><b>Off</b></td></tr>"
                "<tr><td>48V (51.2V, 16 cells)</td><td>56.8-58.4V, 57.6V typical</td><td>Off, or about 54.0V for standby use</td><td><b>Off</b></td></tr>"
                "</tbody></table>",
                "<p>A charger labeled \"lithium\" is not automatically right, because some lithium modes target other lithium chemistries with different voltages. Look for a mode that names LiFePO4 (or LFP), or one where you can set absorption and float yourself. The maker-by-maker 12V figures, with sources, are on the <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a>.</p>",
            ]),
            ("Which kind of charger, by power source", [
                "<table><thead><tr><th>Charger type</th><th>Charges from</th><th>What to check</th></tr></thead><tbody>"
                "<tr><td>AC battery charger</td><td>Wall outlet or generator</td><td>A LiFePO4 mode, the right voltage class, and amps sized to the bank</td></tr>"
                "<tr><td>RV converter/charger</td><td>Shore power</td><td>A lithium or LiFePO4 setting; older units without one charge more slowly and may not fill the pack</td></tr>"
                "<tr><td>Inverter/charger</td><td>Shore power or generator, through the inverter</td><td>A user-set battery profile with absorption and float voltages</td></tr>"
                "<tr><td>DC-DC charger</td><td>A vehicle alternator</td><td>A LiFePO4 mode and a current rating your alternator can supply</td></tr>"
                "<tr><td>Solar charge controller (MPPT)</td><td>Solar panels</td><td>A LiFePO4 profile or custom voltages, with float off or set low</td></tr>"
                "</tbody></table>",
                "<p><b>The alternator case is the one people get wrong.</b> LiTime's charging guide notes that an alternator's output swings between roughly 12V and 15V, which can damage a LiFePO4 battery when it is wired straight across, and it recommends a DC-DC charger with a LiFePO4 mode charging at about 0.2C. A DC-DC charger also limits the current, which protects the alternator from a lithium bank that will happily accept everything it can make. How big a charger your alternator can feed is worked out, with fuse and cable sizes, in <a href=\"/what-size-dc-dc-charger/\">what size DC-DC charger you need</a>.</p>",
            ]),
            ("How many amps to buy", [
                "<p>Charge current is quoted as a fraction of capacity, written C. A 100Ah battery charged at 0.2C takes 20A. Most of the makers on this site allow about 0.5C on their 12V 100Ah packs, and lower rates are gentler, so the sensible range for everyday charging is roughly 0.2C to 0.5C. Your battery's spec sheet sets the ceiling.</p>",
                "<table><thead><tr><th>Battery capacity</th><th>Gentle (0.2C)</th><th>Fast (0.5C)</th><th>Hours from empty at 0.2C</th></tr></thead><tbody>"
                "<tr><td>50Ah</td><td class='num'>10A</td><td class='num'>25A</td><td class='num'>~5</td></tr>"
                "<tr><td>100Ah</td><td class='num'>20A</td><td class='num'>50A</td><td class='num'>~5</td></tr>"
                "<tr><td>200Ah</td><td class='num'>40A</td><td class='num'>100A</td><td class='num'>~5</td></tr>"
                "<tr><td>314Ah</td><td class='num'>~63A</td><td class='num'>~157A</td><td class='num'>~5</td></tr>"
                "</tbody></table>",
                "<p>Paralleled batteries add up: two 100Ah packs in parallel are a 200Ah bank and size like one. A bank in series charges at the string's voltage, so a 24V bank built from two 12V packs needs a 24V LiFePO4 charger, as the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a> explains.</p>",
            ]),
            ("Can you use a lead-acid charger?", [
                "<p>Sometimes, for a while. A lead-acid charger whose charge voltage lands in the range above, with equalization and desulfation switched off, will charge a LiFePO4 pack, though older units may stop short of full. The problems are the extras: equalization and desulfation pulses push the voltage higher than LiFePO4 wants, and LiTime's guide warns a lead-acid charger should not exceed 14.6V on a 12V pack. If your charger can't turn those modes off, it is the wrong charger.</p>",
                "<p>There is a second catch. If a pack's BMS has shut it off after a deep discharge, the terminals can read close to 0V, and LiTime notes that many lead-acid chargers see that as a dead battery and refuse to start. Chargers with a lithium \"wake-up\" or 0V function can restart a pack in that state, which is worth having if the battery will sit in storage or run flat on the water. How to wake a pack in that state, step by step, is in the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a>.</p>",
            ]),
            ("Cold-weather charging", [
                "<p>No charger setting makes it safe to charge LiFePO4 below 0°C / 32°F. Packs with low-temperature protection block charging in the cold and resume once they warm up, and self-heating packs warm themselves from the charger first. If your battery lives in an unheated garage, boat or trailer, that feature matters more than the charger, and the <a href=\"/heated-batteries/\">heated batteries</a> page ranks the packs that have it.</p>",
                _CHARGER_SRC,
            ]),
        ],
        "faqs": [
            ("Do LiFePO4 batteries need a special charger?",
             "They need a charger that holds a LiFePO4 profile: 14.2-14.6V absorption on a 12V pack, no equalization, and a current inside the maker's limit. Many chargers sold for lead-acid have a LiFePO4 mode; a charger without one can work only if its voltages fit and its equalization and desulfation modes can be switched off."),
            ("What voltage should a 12V LiFePO4 charger be set to?",
             "14.4V absorption is the common middle of the 14.2-14.6V range most makers publish. Float is optional; about 13.5V is fine for standby use, or turn float off."),
            ("What size charger do I need for a 100Ah LiFePO4 battery?",
             "20A (0.2C) refills it from empty in about 5 hours; up to 50A (0.5C) is allowed by most makers on their 12V 100Ah packs and takes about 2 hours. Check your battery's spec sheet for its maximum charge current."),
            ("Can I charge a LiFePO4 battery from my car's alternator?",
             "Use a DC-DC charger with a LiFePO4 mode between the alternator and the battery. Wiring the battery straight to the alternator exposes it to unregulated voltage and lets it pull more current than the alternator is built to supply."),
        ],
        "related": ["12v-lifepo4-charging-guide", "12v-lifepo4-series-parallel-guide", "heated-batteries"],
    },
    {
        "slug": "lifepo4-vs-lithium-ion",
        "updated": "2026-12-15",
        "title": "LiFePO4 vs Lithium-Ion: Which Battery Chemistry Fits Which Job",
        "desc": "LiFePO4 vs lithium-ion (NMC) compared on voltage, energy density, heat tolerance and cycle life, and why almost every 12V drop-in battery is LiFePO4.",
        "h1": "LiFePO4 vs Lithium-Ion: The Differences That Matter",
        "blurb": "Both are lithium-ion. One is lighter, the other is more forgiving and matches 12V systems exactly. The table and the reasons.",
        "lede": "LiFePO4 (lithium iron phosphate, or LFP) <b>is a lithium-ion battery</b>; the name says which cathode it uses. When people say \"lithium-ion\" they usually mean the nickel-based chemistries in phones, laptops, power tools and many EVs, most often NMC. <b>NMC packs more energy into less weight. LiFePO4 is more tolerant of heat and abuse, and its 3.2V cells add up to 12.8V, a near-exact match for 12V lead-acid systems.</b> That second point is why every battery in the table below is LiFePO4.",
        "filter": "top15",
        "table_heading": "The 15 cheapest 12V LiFePO4 batteries by $/Wh right now",
        "sections": [
            ("The two chemistries side by side", [
                "<table><thead><tr><th></th><th>LiFePO4 (LFP)</th><th>NMC lithium-ion</th></tr></thead><tbody>"
                "<tr><td>Nominal cell voltage</td><td>3.20-3.30V</td><td>3.60-3.70V</td></tr>"
                "<tr><td>Full-charge cell voltage</td><td>3.65V</td><td>4.20V</td></tr>"
                "<tr><td>Specific energy (cell)</td><td>90-120 Wh/kg</td><td>150-220 Wh/kg</td></tr>"
                "<tr><td>Thermal runaway temperature</td><td>About 270°C</td><td>About 210°C</td></tr>"
                "<tr><td>Typical cycle life in the table</td><td>1,000-2,000</td><td>1,000-2,000</td></tr>"
                "<tr><td>Where you find it</td><td>Drop-in 12V/24V/48V batteries, home storage, many power stations</td><td>Phones, laptops, power tools, e-bikes, many EVs</td></tr>"
                "</tbody></table>",
                _LFP_SRC,
            ]),
            ("Why 12V drop-in batteries are LiFePO4", [
                "<p>It comes down to arithmetic. Four LiFePO4 cells in series make 12.8V nominal and about 14.6V fully charged, which lines up with the 12V lead-acid world: the same inverters, converters, trolling motors and charge controllers work with little or no change. NMC doesn't divide that way. Three NMC cells give about 10.8-11.1V nominal, too low, and four give about 14.4-14.8V nominal and 16.8V at full charge, too high for 12V equipment.</p>",
                "<p>The same cell counts scale up: 8 LiFePO4 cells make a 24V-class (25.6V) battery and 16 make the 48V-class (51.2V) modules that home inverters expect. That neat fit, plus LFP's tolerance for heat, is why battery makers build their drop-in and rack batteries on it, and it is why this tracker compares LiFePO4 packs against each other on price per watt-hour.</p>",
            ]),
            ("Where NMC still wins", [
                "<p>Weight and size. At 150-220 Wh/kg against 90-120 Wh/kg at the cell level, an NMC pack carries the same energy with noticeably less cell weight. That matters for anything you carry or ride: phones, laptops, power tools, e-bikes and cars with range targets. It matters much less for a battery that sits in an RV bay, a boat or a garage, where a few extra pounds cost nothing.</p>",
                "<p>For a battery that lives in a vehicle or a house, LiFePO4's advantages count for more: a higher thermal runaway temperature, a flat voltage curve that keeps motors and inverters at full output until the pack is nearly empty, and a voltage that fits existing 12V, 24V and 48V systems.</p>",
            ]),
            ("What to read on a spec sheet", [
                "<ul><li><b>Cycle life.</b> Battery University's general table gives both chemistries 1,000-2,000 cycles, while battery makers publish their own ratings, often much higher. A cycle figure only compares fairly when it states the depth of discharge and the capacity left at the end, so check for both.</li>"
                "<li><b>Cold charging.</b> Neither chemistry should be charged below freezing. On LiFePO4 packs, look for low-temperature charge protection or self-heating if the battery lives somewhere cold.</li>"
                "<li><b>Price per watt-hour.</b> Capacities vary so much that sticker prices mislead. The <a href=\"/how-to-choose/\">how-to-choose page</a> covers the rest of the checklist.</li></ul>",
            ]),
        ],
        "faqs": [
            ("Is LiFePO4 a lithium-ion battery?",
             "Yes. LiFePO4 (lithium iron phosphate) is one lithium-ion chemistry, named for its cathode. In everyday use, \"lithium-ion\" usually means the nickel-based chemistries such as NMC that power phones, laptops and many EVs."),
            ("Which is safer, LiFePO4 or lithium-ion?",
             "LiFePO4 is the more heat-tolerant chemistry: Battery University's summary table puts its thermal runaway temperature at about 270°C against about 210°C for NMC. Any battery still needs a working BMS, the right charger and sensible installation."),
            ("Why is LiFePO4 heavier than lithium-ion?",
             "It stores less energy per kilogram: about 90-120 Wh/kg at the cell level against 150-220 Wh/kg for NMC. For the same watt-hours, a LiFePO4 pack weighs more, though still far less than lead-acid."),
            ("Can I replace a lead-acid battery with LiFePO4 or lithium-ion?",
             "A 12V LiFePO4 battery is built for exactly that swap, because four cells make 12.8V. Check that your charger or converter has a LiFePO4 profile. NMC cells don't add up to a 12V-compatible voltage, which is why 12V drop-in batteries use LiFePO4."),
        ],
        "related": ["lifepo4-vs-lead-acid-cost", "how-to-choose", "12v-lifepo4-voltage-chart"],
    },
]

GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "24v-200ah-lifepo4-battery",
        "updated": "2026-12-15",
        "title": "24V 200Ah LiFePO4 Battery Prices: The 5kWh Class Ranked by $/Wh",
        "desc": "Every 24V 200Ah-class LiFePO4 battery in the makers' own stores, 200Ah and 230Ah Group 8D packs, ranked live by price per watt-hour. Refreshed {date}.",
        "h1": "24V 200Ah LiFePO4 Batteries, Priced per Watt-Hour",
        "blurb": "5,120-5,888Wh in one case: the 200Ah and 230Ah packs side by side, so the extra 30Ah is priced honestly.",
        "lede": "A 24V 200Ah LiFePO4 battery stores <b>5,120Wh</b> (25.6V × 200Ah), and the Group 8D packs sold as 230Ah store <b>5,888Wh</b>. Shoppers search for \"200Ah\", but many of the packs the makers sell in this size are 230Ah, so this page puts both in one table. Today it holds <b>{n} listings from ${minppw}/Wh</b>; the cheapest stored energy is the {cheap_title} at {cheap_price}.",
        "filter": "ah180_230",
        "table_heading": "24V 200Ah-class LiFePO4 batteries (180-235Ah), ranked by $/Wh",
        "sections": [
            ("200Ah or 230Ah: compare the watt-hours", [
                "<p>The label tells you the amp-hours; the Wh column tells you the energy. A 230Ah pack holds 15% more than a 200Ah pack, so at the same sticker price it is the better buy, and it only has to cost less than 15% more to tie on value. That is exactly what the $/Wh column works out for you, which is why the table is sorted by it and not by price.</p>",
                "<p>The other thing to check is the case. Packs in this class are mostly sold in the Group 8D format, a long, heavy case for truck, RV and off-grid battery boxes. Measure the space you have against the dimensions on the maker's page, because an 8D pack won't drop into a tray built for a Group 31.</p>",
            ]),
            ("What 5kWh runs on a 24V system", [
                "<p>On this site's planning method (25.6V × Ah × 85% usable, divided by average watts), a 200Ah pack delivers about 4,350Wh to a DC load and a 230Ah pack about 5,000Wh. Through an inverter, take off about another 15%.</p>",
                "<table><thead><tr><th>Average DC load</th><th>24V 200Ah</th><th>24V 230Ah</th></tr></thead><tbody>"
                "<tr><td>250W average</td><td class='num'>~17 hrs</td><td class='num'>~20 hrs</td></tr>"
                "<tr><td>500W average</td><td class='num'>~9 hrs</td><td class='num'>~10 hrs</td></tr>"
                "<tr><td>1,000W average</td><td class='num'>~4 hrs</td><td class='num'>~5 hrs</td></tr>"
                "</tbody></table>",
                "<p>For a 24V trolling motor, this class is more than a day on the water; the <a href=\"/trolling-motor-batteries/\">trolling motor page</a> covers the lighter packs most boats use, and the <a href=\"/24v-trolling-motor-battery-runtime-calculator/\">runtime calculator</a> shows the hours for your motor and pace.</p>",
            ]),
            ("One 200Ah pack or two 100Ah packs?", [
                "<table><thead><tr><th></th><th>1 × 200Ah-class</th><th>2 × 100Ah in parallel</th></tr></thead><tbody>"
                "<tr><td>Energy</td><td>5,120-5,888Wh</td><td>5,120Wh</td></tr>"
                "<tr><td>Wiring</td><td>One pack, one cable pair</td><td>Two packs, a busbar or matched cables</td></tr>"
                "<tr><td>Handling</td><td>One heavy two-hand lift</td><td>Two lighter lifts</td></tr>"
                "<tr><td>If one pack fails</td><td>The bank is down</td><td>Half the capacity remains</td></tr>"
                "</tbody></table>",
                "<p>The single pack wins on simplicity and the pair wins on redundancy and handling. Price decides most of the rest: the next table adds it up both ways, and the <a href=\"/24v-100ah-lifepo4-battery/\">24V 100Ah page</a> lists every smaller pack. If you are building a 24V bank from 12V batteries instead, the <a href=\"/series-vs-native-24v/\">series vs native 24V page</a> covers that trade-off.</p>",
            ]),
        ],
        "faqs": [
            ("How many kWh is a 24V 200Ah LiFePO4 battery?",
             "5.12kWh nominal (25.6V × 200Ah). A 230Ah Group 8D pack is 5.89kWh. Some listings use 24V instead of 25.6V in the math, which understates the energy slightly, so go by the watt-hours."),
            ("How much does a 24V 200Ah lithium battery cost?",
             "The cheapest in the maker stores we track is {cheap_price} (${cheap_ppw}/Wh) for the {cheap_title}, as of {date}. The table above is refreshed several times a day."),
            ("Is a 24V 230Ah battery better than 200Ah?",
             "It stores 15% more energy, so it is better value whenever it costs less than 15% more. The $/Wh column in the table makes that comparison for you."),
            ("What charger do I need for a 24V 200Ah LiFePO4 battery?",
             "A 24V LiFePO4 charger with about 28.4-29.2V absorption and no equalization. Around 40A (0.2C) refills a 200Ah pack from empty in about 5 hours; check the maker's maximum charge current."),
        ],
        "related": ["24v-230ah-lifepo4-battery", "24v-100ah-lifepo4-battery", "charging-24v-lifepo4-battery"],
    },
]

# 24V trolling motor runtime calculator (2026-12-16, growth experiment on a
# test site; rolls the 12V runtime and 48V bank calculators out to the 24V
# site). Same 85% usable planning figure as the 12V calculator. Max-draw
# presets are Minn Kota's published figures (checked 2026-12-16); the
# throttle presets are labeled planning assumptions, not maker data. The JS
# block contains no {placeholders}; fmt() leaves it untouched.
_TM_SRC = ("<p class='note'>Sources, checked December 16, 2026: Minn Kota's "
           "<a href=\"https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/44251283735703-Fuse-Size-Current-Draw-and-Power-Cable-Extension-Requirements\">fuse size and current draw table</a> "
           "(70 lb: 42A, 80 lb: 56A, QUEST 24V: 60A maximum draw at 24V; maximum draw occurs only intermittently and is not a continuous load) and "
           "<a href=\"https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/6470890831895\">Trolling Motor Power Considerations</a> "
           "(110Ah per battery for 6 to 8 hours as a general rule; the battery's continuous discharge rating must cover the motor's maximum draw; "
           "brushed motors on lithium should stay at speed 8.5 or lower). Other makers publish their own figures; use your motor's manual if it is not a Minn Kota.</p>")

_TM80_SRC = ("<p class='note'>Sources, read December 18 to 22, 2026: Minn Kota's draw table (linked at the end of this guide); MotorGuide's "
             "<a href=\"https://www.motorguide.com/content/dam/motorguide/owners-resources/sell-sheets/MG_SellSheet_Xi5Freshwater_1-9-23.pdf\" rel=\"nofollow noopener\">Xi5 sell sheet</a>; "
             "<a href=\"https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery\" rel=\"nofollow noopener\">LiTime 50Ah TM</a>, "
             "<a href=\"https://www.redodopower.com/products/redodo-24v-50ah-trolling-motor-battery-with-bluetooth\" rel=\"nofollow noopener\">Redodo 50Ah</a>, "
             "<a href=\"https://www.litime.com/products/24v-60ah-trolling-motor-battery-with-bluetooth\" rel=\"nofollow noopener\">LiTime 60Ah</a>, "
             "<a href=\"https://www.litime.com/products/litime-24v-100ah-lifepo4-rv-marine-battery-with-bluetooth\" rel=\"nofollow noopener\">LiTime 100Ah</a>, "
             "<a href=\"https://www.redodopower.com/products/24v-100ah-lifepo4-battery\" rel=\"nofollow noopener\">Redodo 100Ah</a> and "
             "<a href=\"https://www.eco-worthy.com/products/eco-worthy-24v-100ah-bluetooth-lithium-battery-with-soc-led-display-built-in-bms-with-low-temperature-protection\" rel=\"nofollow noopener\">Eco-Worthy 100Ah</a> product pages.</p>")

GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "24v-trolling-motor-battery-runtime-calculator",
        "updated": "2026-12-22",
        "title": "24V Trolling Motor Battery Runtime Calculator: Hours on the Water per Charge",
        "desc": "Free 24V trolling motor runtime calculator: pick your motor's thrust or enter measured amps, set how hard you run it and your battery's amp-hours, and get hours on the water plus the Ah you need. Formula shown. Prices refreshed {date}.",
        "h1": "24V Trolling Motor Battery Runtime Calculator",
        "blurb": "How long a 24V LiFePO4 battery runs a 70 lb, 80 lb or QUEST trolling motor, and how many amp-hours a full day takes. Formula on the page.",
        "lede": "<b>Runtime (hours) = battery amp-hours × 0.85 ÷ the motor's average amp draw.</b> The voltage cancels out because a 24V motor runs on a 24V battery, so only amp-hours and amps matter. At full throttle a 70 lb motor can pull up to 42A (Minn Kota's published maximum), so a 24V 100Ah LiFePO4 battery lasts about <b>2 hours</b> flat out; at a slow trolling pace of about 13A the same battery lasts about <b>6.7 hours</b>. The calculator below works it for your motor, and the live table under it ranks the {n} 24V trolling packs we track by price per watt-hour (cheapest stored energy today: <b>${minppw}/Wh</b>).",
        "filter": "marine",
        "table_heading": "24V LiFePO4 trolling motor batteries, ranked by $/Wh",
        "sections": [
            ("The calculator", [
                "<form id='tmc' class='calc' action='#' onsubmit='return false'>"
                "<p><label for='tmc-motor'><b>Your motor</b> (maximum draw at 24V)</label><br>"
                "<select id='tmc-motor'><option value='42'>70 lb thrust, 24V (up to 42A)</option>"
                "<option value='56'>80 lb thrust, 24V (up to 56A)</option>"
                "<option value='60'>Minn Kota QUEST 24V (up to 60A)</option>"
                "<option value='m'>I measured my own draw in amps</option></select></p>"
                "<p><label for='tmc-use'><b>How you run it</b> (planning assumption, not a maker figure)</label><br>"
                "<select id='tmc-use'><option value='0.3'>Slow trolling or Spot-Lock in calm water (about 30% of max)</option>"
                "<option value='0.5'>Mixed speeds, some wind or current (about 50% of max)</option>"
                "<option value='1'>Wide open all day (100% of max, worst case)</option></select></p>"
                "<p id='tmc-mrow' hidden><label for='tmc-amps'><b>Measured average draw</b> (amps)</label><br><input id='tmc-amps' type='number' min='0' step='any' inputmode='decimal' value='15'></p>"
                "<p><label for='tmc-ah'><b>Battery capacity</b> (amp-hours at 24V)</label><br><input id='tmc-ah' type='number' min='0' step='any' inputmode='decimal' value='100'></p>"
                "<p><label for='tmc-hrs'><b>Hours you want on the water</b></label><br><input id='tmc-hrs' type='number' min='0' max='24' step='any' inputmode='decimal' value='8'></p>"
                "</form>"
                "<div id='tmc-out' class='calc-out' aria-live='polite'><p><b>Result:</b> turn on JavaScript to see live results, or use the formula: hours = Ah × 0.85 ÷ average amps. A 70 lb motor at full throttle (42A) on a 24V 100Ah battery: 100 × 0.85 ÷ 42 = about 2.0 hours.</p></div>",
                "<style>.calc select,.calc input{width:100%;max-width:440px}.calc p{margin:10px 0}.calc-out{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:14px 0;background:#fff}.calc-out table{margin:8px 0}</style>",
                "<script>(function(){var f=document.getElementById('tmc'),out=document.getElementById('tmc-out');if(!f||!out)return;"
                "function q(id){return document.getElementById(id);}"
                "function num(id,d){var v=parseFloat(q(id).value);return isFinite(v)&&v>=0?v:d;}"
                "function hrs(h){return h.toFixed(1)+' hours';}"
                "var CLS=[[50,'/trolling-motor-batteries/','24V 50Ah'],[60,'/trolling-motor-batteries/','24V 60Ah'],[100,'/24v-100ah-lifepo4-battery/','24V 100Ah'],[200,'/24v-200ah-lifepo4-battery/','24V 200Ah'],[230,'/24v-230ah-lifepo4-battery/','24V 230Ah']];"
                "function calc(){var m=q('tmc-motor').value,meas=m==='m';q('tmc-mrow').hidden=!meas;q('tmc-use').disabled=meas;"
                "var max=meas?0:parseFloat(m),amps=meas?num('tmc-amps',0):max*parseFloat(q('tmc-use').value),ah=num('tmc-ah',0),want=Math.min(num('tmc-hrs',0),24);"
                "if(!(amps>0)){out.innerHTML='<p><b>Result:</b> enter an average draw in amps.</p>';return;}"
                "var rows='';for(var i=0;i<CLS.length;i++){rows+='<tr><td><a href=\\''+CLS[i][1]+'\\'>'+CLS[i][2]+'</a></td><td class=\\'num\\'>'+hrs(CLS[i][0]*0.85/amps)+'</td></tr>';}"
                "var need=amps*want/0.85,pick='';for(var j=0;need>0&&j<CLS.length;j++){if(need<=CLS[j][0]){pick='<a href=\\''+CLS[j][1]+'\\'>'+CLS[j][2]+'</a>';break;}}"
                "if(need>0&&!pick){pick=Math.ceil(need/100)+' × 24V 100Ah batteries in parallel (or a mix of larger packs)';}"
                "var s='<p><b>Average draw:</b> '+(Math.round(amps*10)/10)+' A. ';"
                "s+=ah>0?'<b>Runtime on your '+ah+'Ah battery:</b> about <b>'+hrs(ah*0.85/amps)+'</b>. ':'';"
                "s+=want>0?'<b>Amp-hours needed for '+want+' hour'+(want===1?'':'s')+':</b> '+Math.ceil(need)+' Ah. <b>Smallest pack that covers it:</b> '+pick+'.':'';"
                "s+='</p><table><thead><tr><th>Battery</th><th>Runtime at '+(Math.round(amps*10)/10)+' A</th></tr></thead><tbody>'+rows+'</tbody></table>';"
                "if(!meas){s+='<p class=\\'note\\'>Check the battery: its BMS continuous discharge rating must be at least '+max+'A, this motor\\'s maximum draw, or it can cut out at full throttle.</p>';}"
                "s+='<p class=\\'note\\'>Planning estimate on the method below (85% of rated Ah usable). Wind, current, boat weight and Spot-Lock time change real draw; a clamp meter on the motor lead gives your own number.</p>';"
                "out.innerHTML=s;}"
                "q('tmc-motor').addEventListener('change',calc);f.addEventListener('input',calc);f.addEventListener('change',calc);calc();})();</script>",
            ]),
            ("The method, stated once", [
                "<ol><li><b>Usable amp-hours</b> = rated Ah × 0.85. LiFePO4 can be run deep, but planning at 85% leaves a reserve for the BMS low-voltage cutoff, cold water and an ageing pack. It is the same figure this network's <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">12V runtime calculator</a> uses.</li>"
                "<li><b>Average draw</b> = the motor's maximum draw × how hard you run it, or your own measured amps. The maximum figures are Minn Kota's published ones: 42A for a 70 lb motor, 56A for an 80 lb motor and 60A for the QUEST 24V. Minn Kota notes that maximum draw happens only intermittently and that it cannot state draws below maximum, because wind, current and boat weight change them.</li>"
                "<li><b>Runtime</b> = usable Ah ÷ average amps. <b>Amp-hours needed</b> = average amps × hours ÷ 0.85.</li></ol>",
                "<p>The throttle presets (30%, 50%, 100% of maximum) are our planning assumptions, not maker data. A cross-check: Minn Kota's general rule of 110Ah per battery for 6 to 8 hours works out to an average of roughly 14 to 18A over the day, about a third of a 70 lb motor's 42A maximum. That is why the slow-trolling preset sits at 30%. If you fish in wind or hold on Spot-Lock against current, use the 50% line or measure your own draw.</p>",
            ]),
            ("Worked examples", [
                "<table><thead><tr><th>Motor and use</th><th>Average draw</th><th>24V 50Ah</th><th>24V 100Ah</th><th>24V 200Ah</th></tr></thead><tbody>"
                "<tr><td>70 lb, slow trolling (30%)</td><td class='num'>~12.6A</td><td class='num'>~3.4 hrs</td><td class='num'>~6.7 hrs</td><td class='num'>~13.5 hrs</td></tr>"
                "<tr><td>70 lb, mixed (50%)</td><td class='num'>~21A</td><td class='num'>~2.0 hrs</td><td class='num'>~4.0 hrs</td><td class='num'>~8.1 hrs</td></tr>"
                "<tr><td>70 lb, wide open</td><td class='num'>42A</td><td class='num'>~1.0 hr</td><td class='num'>~2.0 hrs</td><td class='num'>~4.0 hrs</td></tr>"
                "<tr><td>80 lb, slow trolling (30%)</td><td class='num'>~16.8A</td><td class='num'>~2.5 hrs</td><td class='num'>~5.1 hrs</td><td class='num'>~10.1 hrs</td></tr>"
                "<tr><td>80 lb, mixed (50%)</td><td class='num'>~28A</td><td class='num'>~1.5 hrs</td><td class='num'>~3.0 hrs</td><td class='num'>~6.1 hrs</td></tr>"
                "<tr><td>80 lb, wide open</td><td class='num'>56A</td><td class='num'>~0.8 hr</td><td class='num'>~1.5 hrs</td><td class='num'>~3.0 hrs</td></tr>"
                "</tbody></table>",
                "<p>Each row is the formula above and nothing else. The pattern: for an 8-hour day of slow trolling, a 70 lb motor needs about 119Ah and an 80 lb motor about 159Ah, so a single 24V 100Ah battery is a long morning, not a full day, and the <a href=\"/24v-200ah-lifepo4-battery/\">200Ah class</a> is the one-battery answer for tournament days. Two 24V 100Ah packs in parallel do the same job in lighter lifts.</p>",
            ]),
            ("80 lb motors: check the battery's amp rating, not just its Ah", [
                "<p>Minn Kota's 80 lb motor can draw 56A, and so can MotorGuide's Xi5-80. <b>The 24V 50Ah packs we checked are rated 50A continuous, 6A short of that</b>, even though their makers sell them for motors up to 100 lb. Against each maker's own rating:</p>",
                "<table><thead><tr><th>24V battery</th><th>Continuous discharge</th><th>Against 56A</th></tr></thead><tbody>"
                "<tr><td>LiTime 50Ah TM (Group 24)</td><td class='num'>50A (60A for 30 minutes)</td><td>6A short, covered for 30 minutes</td></tr>"
                "<tr><td>Redodo 50Ah (Group 24)</td><td class='num'>50A (60A for 30 minutes)</td><td>6A short, covered for 30 minutes</td></tr>"
                "<tr><td>LiTime 60Ah (Group 24)</td><td class='num'>60A</td><td>4A spare</td></tr>"
                "<tr><td>LiTime 100Ah, Redodo 100Ah, Eco-Worthy 100Ah</td><td class='num'>100A</td><td>44A spare</td></tr>"
                "</tbody></table>",
                "<p>Minn Kota says maximum draw happens only intermittently, so a 50Ah pack can still run an 80 lb motor at lower speeds. The risk is a cut-out after a long stretch at full power, in wind or current, when you need it most. Minn Kota also specifies a 60A breaker for its 80 lb motor, and heavier cable as the run gets longer: 8 AWG at 5 ft, 6 AWG at 10 to 15 ft, 4 AWG at 20 ft and 2 AWG at 25 ft.</p>",
                _TM80_SRC,
            ]),
            ("Before you buy for a trolling motor", [
                "<ul><li><b>Continuous discharge rating.</b> Minn Kota's guidance is that a lithium battery's continuous discharge rating must cover the motor's maximum draw; a BMS that trips at full throttle shows up as a motor that cuts out or a Spot-Lock that wanders. Check each listing's rating against the 42A, 56A or 60A figure for your motor. For 80 lb motors, the <a href=\"/24v-battery-for-80-lb-trolling-motor/\">80 lb trolling motor battery guide</a> does that pack by pack.</li>"
                "<li><b>Brushed motors on lithium.</b> Minn Kota advises keeping brushed motors at speed 8.5 (85%) or lower on lithium, because LiFePO4 holds a higher voltage than the lead-acid those motors were built around. QUEST motors are built for lithium.</li>"
                "<li><b>Charging.</b> A 24V bank needs a 24V lithium profile on the charger or a 24V bank output on an onboard charger; the <a href=\"/charging-24v-lifepo4-battery/\">24V charging guide</a> has the voltages.</li>"
                "<li><b>One 24V pack or two 12V in series.</b> Both work; the <a href=\"/series-vs-native-24v/\">series vs native 24V guide</a> covers matching and balancing.</li></ul>",
                _TM_SRC,
            ]),
        ],
        "faqs": [
            ("How long will a 24V 100Ah lithium battery run a trolling motor?",
             "About 2 hours at a 70 lb motor's 42A maximum draw, and about 6.7 hours at a slow trolling pace of roughly 13A, using 85% of the rated capacity. The formula is Ah × 0.85 ÷ average amps."),
            ("How many amp-hours do I need for a 24V trolling motor?",
             "Multiply your average draw in amps by the hours you want on the water and divide by 0.85. For 8 hours of slow trolling with a 70 lb motor (about 12.6A), that is about 119Ah, so a 24V 200Ah-class battery or two 100Ah packs in parallel."),
            ("How many amps does a 24V trolling motor draw?",
             "Minn Kota publishes maximum draws of 42A for a 70 lb motor, 56A for an 80 lb motor and 60A for the QUEST 24V. Those maximums occur only intermittently; average draw while trolling is much lower and depends on speed, wind, current and boat weight."),
            ("Can a 24V 50Ah battery run an 80 lb trolling motor?",
             "At lower speeds, yes: about 2.5 hours of slow trolling. At full throttle it can cut out, because the 50Ah packs we checked are rated 50A continuous and Minn Kota's 80 lb motor draws up to 56A. A pack rated 60A or 100A is the safer match."),
            ("Can I use a 24V 50Ah battery for a trolling motor?",
             "Yes for short trips: on the method above a 50Ah pack runs a 70 lb motor about 3.4 hours at a slow pace or about 1 hour wide open. Check that its continuous discharge rating covers your motor's maximum draw, because small packs are often rated lower."),
            ("Why does the calculator use 85% of the battery's capacity?",
             "Planning on 100% leaves nothing for the BMS low-voltage cutoff, cold water or an ageing battery. 85% is the single figure this network uses for every runtime number, so the calculators and guides agree."),
        ],
        "related": ["trolling-motor-batteries", "24v-100ah-lifepo4-battery", "24v-200ah-lifepo4-battery"],
    },
]

_REPAIR_SRC = ("<p class='note'>Sources, checked December 15, 2026: Fogstar's listing for the "
               "<a href=\"https://fogstar.co.uk/products/seplos-mason-48v-280ah-diy-kit-14-3kwh\">Seplos Mason 48V 280Ah DIY kit</a> "
               "(cells sold separately; 16 EVE LF280K or LF304K cells; 200A 16S Seplos BMS; 15 aluminum cell busbars; 14.3kWh, or 15.5kWh with LF304K) and NKON's listing for the "
               "<a href=\"https://www.nkon.nl/en/nkon-ess-pro-51-2v-16-1kwh-thuisbatterij.html\">NKON ESS Pro 51.2V 16.1kWh</a> "
               "(assembled; 16 EVE MB31 314Ah cells, Seplos BMS plus active balancer, 119.5kg, six-year warranty with replacement parts sent for covered faults). "
               "Both are sold in Europe and are not prices this site tracks. Raised by a buyer on r/SolarDIY (November 20, 2026) who could find only these two serviceable 48V options, both larger than the ~10kWh they wanted.</p>")

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "repairable-48v-lifepo4-battery",
        "updated": "2026-12-15",
        "title": "Repairable 48V LiFePO4 Batteries: Replaceable Cells and BMS, and When a Sealed Pack Is Fine",
        "desc": "Which 48V LiFePO4 batteries can actually be repaired: bolted busbars, standard prismatic cells, a swappable BMS and DIY kits like the Seplos Mason, vs sealed packs where a fault is a warranty claim. Live 48V prices refreshed {date}.",
        "h1": "Repairable 48V LiFePO4 Batteries: What Can Be Fixed, and What Can Only Be Replaced",
        "blurb": "Bolted busbars, standard cells and a swappable BMS: the short list of 48V packs you can open and fix, and the modular way to get repairability from sealed batteries.",
        "lede": "Most finished 48V LiFePO4 batteries are <b>sealed products</b>: the cells are welded or glued in, the BMS is wired to them, and a failed cell or BMS is handled as a warranty swap, not a repair. A <b>repairable</b> 48V battery is a different build: 16 standard prismatic cells joined with <b>bolted busbars</b>, a <b>BMS on its own board</b> that unplugs, and a case held with screws. Today that mostly means DIY kits (the Seplos Mason is the common one) or makers who ship replacement parts. The other route is modular: a bank of several 5kWh rack modules, where the repair is pulling one module. The {n} tracked 48V models below start at <b>${minppw}/Wh</b>, and at the lowest and the median price per watt-hour 10.24kWh works out to {low10k} and {med10k}. That is an estimate, not the price of a pair of modules.",
        "filter": "all",
        "table_heading": "48V LiFePO4 batteries tracked today - live prices for the modular route",
        "sections": [
            ("What makes a 48V battery repairable", [
                "<table><thead><tr><th>Part</th><th>Repairable build</th><th>Sealed build</th></tr></thead><tbody>"
                "<tr><td>Cells</td><td>16 standard prismatic cells (EVE LF280K, LF304K and similar) with threaded terminal studs</td><td>Cells laser-welded to busbars or potted in adhesive</td></tr>"
                "<tr><td>Cell links</td><td>Busbars held by nuts, so one cell can be lifted out</td><td>Welded links: removing a cell means cutting and re-welding</td></tr>"
                "<tr><td>BMS</td><td>A separate board on a plug-in balance harness, sold as a spare part</td><td>Board glued or wired permanently to the pack</td></tr>"
                "<tr><td>Case</td><td>Screwed panels, room to work inside</td><td>Sealed or riveted shell</td></tr>"
                "<tr><td>Maker support</td><td>Sells cells, BMS and busbars individually</td><td>Replaces the whole unit under warranty</td></tr>"
                "</tbody></table>",
                "<p>A pack needs all five to be truly serviceable at home. Standard cells alone do not help if they are welded, and a bolted pack is little use if no one sells the matching BMS. Ask the maker two questions before you buy: <b>are the cell links bolted</b>, and <b>do you sell the BMS on its own</b>? If either answer is no, treat it as a sealed battery and judge it on price, warranty length and the maker's swap process.</p>",
            ]),
            ("The two serviceable options buyers keep finding", [
                "<table><thead><tr><th>Option</th><th>How it is built</th><th>Energy</th><th>What to know</th></tr></thead><tbody>"
                "<tr><td>Seplos Mason 280 DIY kit</td><td>Empty case, 200A 16S Seplos BMS, aluminum cell busbars; you add 16 cells</td><td>14.3kWh with EVE LF280K, 15.5kWh with LF304K</td><td>Cells sold separately; you assemble, top-balance and test it. Grade A and B cells differ in terminals, so busbars depend on the cells you buy</td></tr>"
                "<tr><td>NKON ESS Pro</td><td>Assembled pack, 16 EVE MB31 314Ah cells, Seplos BMS plus an active balancer</td><td>16.1kWh</td><td>119.5kg; six-year warranty under which NKON sends replacement parts or swaps the unit</td></tr>"
                "</tbody></table>",
                "<p>Both are European listings and neither is in the live table below, so treat them as reference builds rather than prices. Both are also large: a single 16-cell string of 280Ah to 314Ah cells is 14 to 16kWh, which is more than many buyers want. That is the real catch with serviceable 48V batteries, covered next.</p>",
            ]),
            ("The 10kWh problem, and two ways around it", [
                "<p>Energy in a 48V battery is fixed by the cell size: 16 cells × 3.2V × the cell's amp-hours. That is why serviceable kits jump straight to 14kWh and up. If you want about 10kWh:</p>",
                "<table><thead><tr><th>Cell size (16 in series)</th><th>Pack energy</th></tr></thead><tbody>"
                "<tr><td>100Ah</td><td>5.12kWh</td></tr>"
                "<tr><td>200Ah</td><td>10.24kWh</td></tr>"
                "<tr><td>280Ah</td><td>14.34kWh</td></tr>"
                "<tr><td>314Ah</td><td>16.08kWh</td></tr>"
                "</tbody></table>",
                "<ul><li><b>Build around 200Ah cells.</b> 16 cells of 200Ah make 10.24kWh. Check that the kit's case and busbars fit the cell's size and terminal spacing before you order; kits are usually designed around one cell family.</li><li><b>Go modular instead.</b> Two 5.12kWh rack modules in parallel give the same 10.24kWh. As an estimate, 10.24kWh comes to {low10k} at the lowest price per watt-hour we track, whatever the battery's size, and {med10k} at the median. Neither is the price of a pair you can buy: add up two of the same module in the table below. Each module is sealed, but if one fails you disconnect it, keep running on the other, and send one module back. The <a href=\"/48v-lifepo4-series-parallel-guide/\">parallel guide</a> covers adding and removing modules safely, and the <a href=\"/48v-battery-bank-calculator/\">bank calculator</a> sizes the bank.</li></ul>",
            ]),
            ("Before you open any pack", [
                "<ol><li><b>Read the warranty first.</b> Opening a sealed pack almost always ends its warranty. On a pack still under warranty, the claim is the repair.</li><li><b>Isolate it.</b> Switch off the breaker, disconnect inverter and charger cables, and remove rings and watches. A 48V pack can deliver hundreds of amps into a dropped tool.</li><li><b>Diagnose with the BMS app before tools.</b> Most faults show up as one cell drifting high or low. A cell that will not hold voltage is a cell swap; a BMS that will not wake with healthy cells is a BMS swap.</li><li><b>Match the replacement.</b> Same cell model and grade, charged to within about a tenth of a volt of the others before it goes in. The <a href=\"/how-to-charge-48v-lifepo4-battery/\">charging guide</a> has the voltages.</li><li><b>Re-torque and re-test.</b> Loose busbar nuts are a known cause of heat at terminals; torque to the cell maker's figure and check every cell voltage under load before closing the case.</li></ol>",
                _REPAIR_SRC,
            ]),
        ],
        "faqs": [
            ("Can you replace a cell in a 48V LiFePO4 battery?",
             "Only if the cells are joined with bolted busbars. In DIY-kit style packs you undo two nuts, lift the cell out and fit a matched replacement of the same model and grade, charged to within about 0.1V of the others. In packs with laser-welded busbars, a cell swap means cutting and re-welding, which is a workshop job, so a failed cell is handled as a warranty replacement."),
            ("Can you replace the BMS in a 48V battery?",
             "In serviceable designs, yes: the BMS is a separate board on a plug-in balance harness, and makers like Seplos sell boards on their own. Check the version, because a different BMS generation may not fit the same harness or talk to your inverter. In sealed packs the BMS is part of the unit and not sold separately."),
            ("Is a DIY 48V battery kit cheaper than a finished battery?",
             "Not always. A kit is an empty case and BMS; the 16 cells are the bulk of the cost and are bought separately. Compare the kit plus cells against the live $/Wh of finished batteries in the table on this page, and count your time, a cell top-balance and the lack of a single warranty on the finished pack."),
            ("Which is better for repairability: one big serviceable pack or several sealed modules?",
             "A serviceable pack lets you fix a cell or BMS yourself. A bank of sealed modules lets you keep running while one module goes back under warranty. If you are comfortable with tools and cell matching, the kit route gives the most control; if not, two or more parallel modules give most of the resilience with none of the assembly."),
        ],
        "related": ["48v-lifepo4-series-parallel-guide", "server-rack-batteries", "10kwh-battery"],
    },
]

# Audience research 2026-12-16: RV, boat and cabin owners asking why their
# LiFePO4 stopped charging in a freeze, whether it can stay in the rig all
# winter, and what the BMS does (RVForums, iRV2, Forest River Forums and DIY
# Solar Forum threads, linked in the Notion row). Maker figures below are
# quoted from the makers' own pages; where two Battle Born pages disagree,
# both are shown.
_COLD_SRC = ("<p class='note'>Sources, checked December 16, 2026: Battle Born BB10012 data sheet "
             "(battlebornbatteries.com; charge 25°F to 135°F, discharge -4°F to 135°F, storage -10°F to 140°F, "
             "low-temp cutoff listed without a number) and Battle Born's winterizing FAQ (charge blocked below an "
             "internal 24°F; storage range -15°F to 140°F; store full, above freezing if possible, disconnected). "
             "LiTime, Renogy, Eco-Worthy, SunGoldPower and BLUETTI figures are from this site's "
             "<a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> (makers' pages, checked November 24, 2026). "
             "Your battery's own manual overrides every figure here.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-cold-weather-charging",
        "updated": "2026-12-16",
        "title": "Can You Charge a LiFePO4 Battery Below Freezing? Cold Limits, BMS Cutoffs and Winter Storage",
        "desc": "Why a 12V LiFePO4 stops charging at 32°F, what the low-temp BMS cutoff does to solar and your RV converter, the three fixes, and how to store lithium batteries over winter. Heated packs priced live {date}.",
        "h1": "Charging a LiFePO4 Battery Below Freezing: What Happens and What to Do",
        "blurb": "Charge, discharge and storage limits by maker, why your solar seems to quit on cold mornings, and how to leave lithium in an RV over winter.",
        "lede": "No: a LiFePO4 battery <b>should not be charged below about 0°C / 32°F</b>. It can still <b>discharge</b> well below freezing (Battle Born rates its 100Ah pack to -4°F) and can be <b>stored</b> colder still, but charge current into frozen cells plates lithium and permanently costs capacity. That is why most packs carry a <b>low-temperature cutoff</b> in the BMS: on a cold morning the battery simply refuses the charge, and the solar controller or converter looks broken when it isn't. The fixes are a self-heating battery, a heat pad on a thermostat, or a warm place for the battery. The {n} self-heating 12V models we track start at <b>${minppw}/Wh</b>; the cheapest right now is the {cheap_title} at {cheap_price}.",
        "filter": "heated",
        "table_heading": "Self-heating 12V LiFePO4 batteries, ranked by $/Wh",
        "sections": [
            ("Three temperature limits, not one", [
                "<p>Owners often hear \"lithium doesn't like the cold\" and assume the battery is useless in winter. It isn't. A LiFePO4 pack has three separate limits, and only one of them bites in an ordinary freeze:</p>",
                "<table><thead><tr><th>What the battery is doing</th><th>Typical limit</th><th>Battle Born BB10012, as published</th></tr></thead><tbody>"
                "<tr><td><b>Charging</b></td><td>About 0°C / 32°F and up; most makers' BMS blocks charge below that</td><td>25°F to 135°F on the data sheet; the FAQ says charge is refused below an internal 24°F</td></tr>"
                "<tr><td><b>Discharging</b></td><td>Well below freezing, with less capacity while cold</td><td>-4°F to 135°F</td></tr>"
                "<tr><td><b>Storage</b> (disconnected)</td><td>Colder than either</td><td>-10°F to 140°F on the data sheet; -15°F to 140°F in the FAQ</td></tr>"
                "</tbody></table>",
                "<p>Note the word <i>internal</i>. The BMS reads the cell temperature, not the air. A battery inside a coach or a battery box lags the outdoor temperature by hours, so a 20°F night does not always mean a 20°F battery, and a sunny 40°F afternoon does not mean the cells have warmed yet.</p>",
                "<p>The makers we track draw the charge line in slightly different places:</p>",
                "<table><thead><tr><th>Maker (12V 100Ah class)</th><th>Low-temperature charge behavior, maker's own wording</th></tr></thead><tbody>"
                "<tr><td><a href=\"/brand/litime/\">LiTime</a></td><td>Charging cut off below 0°C / 32°F; resumes at 5°C / 41°F</td></tr>"
                "<tr><td><a href=\"/brand/renogy/\">Renogy</a></td><td>Charging prevented below 32°F / 0°C</td></tr>"
                "<tr><td><a href=\"/brand/eco-worthy/\">Eco-Worthy</a> (low-temp model)</td><td>Charging cut off below -7°C ±5°C (19.4°F ±9°F); resumes above 0°C / 32°F</td></tr>"
                "<tr><td><a href=\"/brand/sungoldpower/\">SunGoldPower</a></td><td>Self-heating: heater on below 33.8°F / 1°C, charge range -20°C to 45°C with heating</td></tr>"
                "<tr><td><a href=\"/brand/bluetti/\">BLUETTI</a> (B1210)</td><td>Charging from 0°C / 32°F; self-heating below 0°C with a charger connected</td></tr>"
                "</tbody></table>",
                "<p>LiTime's gap between cutoff (32°F) and resume (41°F) matters on a marginal day: a battery that stopped charging at dawn may not start again until the cells reach 41°F, well after the air does.</p>",
            ]),
            ("Why your solar or converter seems to stop working", [
                "<p>This is the question RV and cabin owners ask most each winter, usually as \"my batteries won't charge, is the controller broken?\" When the BMS blocks charging, it opens the charge path inside the battery. What you then see depends on the charger:</p>",
                "<ul><li><b>Solar charge controller (MPPT):</b> some controllers see the battery voltage vanish or jump and stop, fault, or retry in a loop, so the panel looks dead on a bright morning. Owners on the DIY Solar Forum describe exactly this cycling behavior. Once the cells warm past the resume point, charging restarts on its own.</li>"
                "<li><b>RV converter on shore power:</b> with the battery refusing charge, the converter keeps running the coach's 12V loads directly, so lights and the furnace fan still work while the battery is not filling. That can make the cutoff invisible until you unplug.</li>"
                "<li><b>DC-DC charger from the alternator:</b> the same refusal, so a cold morning drive may add little until the battery compartment warms.</li></ul>",
                "<p>None of this is a fault. If you want to confirm it, a Bluetooth BMS readout shows cell temperature and a charge-disabled flag, which settles it in seconds. If the BMS says charge is allowed and the battery still won't take current, then check the charger's lithium profile in the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a>. If the battery reads near 0V instead, the cold is not the problem: the pack has gone into low-voltage protection, and the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a> covers bringing it back.</p>",
                "<p>Not every BMS has the cutoff, and owners do report packs that kept accepting charge well below freezing. A pack without it will take the charge and lose capacity quietly, which is worse than a pack that refuses. Check the listing or manual before winter, not after.</p>",
            ]),
            ("Three fixes, cheapest first", [
                "<table><thead><tr><th>Fix</th><th>How it works</th><th>Best for</th><th>Catch</th></tr></thead><tbody>"
                "<tr><td><b>Move it or warm the space</b></td><td>Battery lives inside the heated coach, cabin or house, or comes indoors for the season</td><td>RVs used in winter with the furnace running; anyone storing over winter</td><td>Moving batteries means disconnecting and lifting them; an indoor location still needs proper fusing and venting rules for the rig</td></tr>"
                "<tr><td><b>Heat pad on a thermostat</b></td><td>A 12V silicone pad under or around the battery switches on below a set temperature</td><td>Existing non-heated batteries in a battery box or bay</td><td>The pad draws from the battery or charger, so on a cold, cloudy day it uses energy the battery needed; wire it so it runs from the charge source where you can</td></tr>"
                "<tr><td><b>Self-heating battery</b></td><td>The BMS diverts incoming charge to internal heaters, then charges once the cells pass a safe temperature</td><td>Solar-charged rigs, sheds, ice houses and cabins that sit below freezing</td><td>Higher $/Wh than a standard pack, and the warm-up delays the first charge of the day; it only heats when a charger is connected</td></tr>"
                "</tbody></table>",
                "<p>A self-heating pack is the hands-off answer for a battery that must take solar charge in an unheated space. If the battery only has to <i>run</i> loads in the cold, and charging can wait for shore power or a warm afternoon, a standard pack with a low-temp cutoff is usually enough. The table below ranks the self-heating 12V packs we track by price per watt-hour; the full list, including the non-heated rows, is on the <a href=\"/heated-batteries/\">heated batteries</a> page.</p>",
                "<p>Bigger banks have the same problem at a larger scale. A 48V rack bank in a garage or shed is covered on our sister site's <a href=\"https://serverrackbatteries.com/rack-battery-winter-heating-guide/\">rack battery winter heating guide</a>.</p>",
            ]),
            ("Leaving lithium in an RV over winter", [
                "<ol><li><b>Charge it first.</b> Battle Born recommends storing fully charged, while the general advice in our <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a> is about 50-80% for long storage, so follow your own manual. The one rule that holds for every pack: do not store it empty, because a drained pack that keeps self-discharging can fall far enough to damage cells or put the BMS to sleep.</li>"
                "<li><b>Disconnect it.</b> Use the battery disconnect or remove the main positive cable. RV parasitic loads (propane detector, radio memory, the converter's own draw) can empty a lithium pack over a few months. LiFePO4 does not need a trickle charger in storage.</li>"
                "<li><b>Check the storage limit for your climate.</b> Battle Born advises bringing batteries somewhere warmer if temperatures will drop below -10°F, and warns that the case can crack in extreme cold. In a Minnesota or Canadian winter that means a garage or basement, not the coach.</li>"
                "<li><b>Warm it before the first charge in spring.</b> A battery pulled from a cold rig should reach above freezing before you charge it, which takes longer than you expect for a 25 lb block. Leave it inside overnight.</li></ol>",
                _COLD_SRC,
            ]),
            ("Using lithium in the cold anyway", [
                "<p>Plenty of owners run LiFePO4 all winter: ice fishing, winter camping, a cabin on solar. The working rule is <b>discharge cold, charge warm</b>. Run the flasher, heater fan or lights from a cold battery, then charge it when it is warm, or use a pack that warms itself. The <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a> sizes that day, the <a href=\"/rv-batteries/\">RV batteries</a> page ranks the RV-marketed packs, and the <a href=\"/how-to-choose/\">buying guide</a> lists low-temperature protection among the checks to make before you buy.</p>",
            ]),
        ],
        "faqs": [
            ("Can you charge a LiFePO4 battery below freezing?",
             "Not safely without heating. Charging below about 32°F / 0°C plates lithium on the cells and permanently reduces capacity. Most LiFePO4 batteries have a BMS cutoff that blocks charging in the cold, and self-heating models warm the cells first and then charge."),
            ("Why won't my lithium battery charge when it's cold?",
             "The battery's low-temperature protection is refusing the charge to protect the cells. It resumes once the cells warm past the maker's resume point (LiTime, for example, cuts off below 32°F and resumes at 41°F). Your charger or solar controller is usually fine."),
            ("Can I leave my lithium batteries in my RV over the winter?",
             "Yes, within the maker's storage range: charge them, disconnect them so parasitic loads can't drain them, and check the low limit. Battle Born publishes -10°F on its data sheet and -15°F in its winterizing FAQ, and advises moving batteries somewhere warmer below -10°F."),
            ("Can a LiFePO4 battery power things below freezing?",
             "Yes. Discharge limits are much lower than charge limits; Battle Born rates its 100Ah battery to discharge down to -4°F. Expect less capacity while the cells are cold, which comes back as they warm."),
            ("Is a heated LiFePO4 battery worth it?",
             "It is worth it when the battery must accept solar or alternator charge in an unheated space below freezing. If the battery stays in a heated coach, comes inside for winter, or only needs to run loads in the cold, a standard pack with a low-temperature cutoff is the cheaper buy."),
        ],
        "related": ["heated-batteries", "12v-lifepo4-charging-guide", "ice-fishing-battery-guide"],
    },
]


# Audience research 2026-12-16: rack owners whose new modules won't talk to
# their inverter (DIY Solar Forum threads on EG4 + Eco-Worthy, EG4 3000EHV +
# Ruixu "Error 19", Growatt SPH CAN, linked in the Notion row). This guide
# replaces the two-paragraph /inverter-compatibility/ cluster page (the
# builder skips a cluster whose slug a guide claims). Every code and menu
# number is quoted from the inverter maker's manual; every pairing claim is
# what the battery maker's own page names, dated. Unknown stays unknown.
_COMMS_SRC = ("<p class='note'>Sources, checked December 16, 2026; the error codes and menu numbers were re-read on December 28, 2026 in EG4 6000XP manual v1.7.3, EG4 3000EHV-48 manual v1.3.6 and Growatt SPF 3500/5000 ES manual v4.0. EG4 6000XP manual v1.7.3 "
              "(<a href=\"https://eg4electronics.com/wp-content/uploads/2024/04/EG4-6000XP-Manual.pdf\">eg4electronics.com</a>; setting 3, warning codes 00 and 04, comm port pinout), "
              "EG4 3000EHV-48 manual v1.3.5 (<a href=\"https://eg4electronics.com/wp-content/uploads/2024/05/EG4-3000EHV-48-V2-Manual.pdf\">eg4electronics.com</a>; program 05, warning 19, RS485 pinout), "
              "Growatt SPF 3500/5000 ES manual v4.0 (<a href=\"https://us.growatt.com/upload/file/SPF_3500-5000_ES_User_Manual_EN_202109.pdf\">us.growatt.com</a>; programs 05 and 36, warning 20) "
              "and Growatt USA's off-grid FAQ on warning 20 (<a href=\"https://us.growatt.com/support/faq/off-grid-inverter?page=2\">us.growatt.com</a>); "
              "Eco-Worthy Cubix 100 manual v4.0.0 (port and protocol table) and the "
              "<a href=\"https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973\">Cubix100 Pro V3 listing</a>; "
              "LiTime's <a href=\"https://www.litime.com/products/48v-100ah-lithium-home-storage-battery\">ComFlex Edition</a> and "
              "<a href=\"https://www.litime.com/products/litime-48v-100ah-smart-comflex-lithium-battery\">Smart ComFlex</a> listings; "
              "SunGoldPower's <a href=\"https://sungoldpower.com/products/48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p\">SG48100P</a> and "
              "<a href=\"https://sungoldpower.com/products/sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating\">SGH48100T</a> listings; "
              "Vatrer's <a href=\"https://www.vatrerpower.ca/products/vatrer-48v-100ah-heated-lifepo4-server-rack-battery-with-wifi\">heated WiFi rack listing</a>, "
              "<a href=\"https://www.vatrerpower.com/collections/home-energy-storage-battery\">home storage collection page</a> and "
              "<a href=\"https://www.vatrerpower.de/blogs/knowledges/wechselrichter-kompatibilitat-victron-deye-growatt-mit-vatrer-batterien-koppeln\">Victron/Deye/Growatt pairing guide</a> (German, August 25, 2026). "
              "Makers change firmware and lists; your two manuals override every line here.</p>")

# ---------- Closed-loop matrix: who lists whom, both sides (Dec 28, 2026) ----------
# Tier 1 item 4 of the Dec 28 community deep dive. A cell says what BOTH
# makers publish: the battery maker's listing or manual, and the inverter
# maker's own approved-battery list. Every cell cites the documents read for
# it, including the empty ones, so "not stated" means "we looked here".
# Re-read with the hand prices (every two weeks): lists change monthly.
MATRIX_CHECKED = "Dec 28, 2026"
MX_BOTH, MX_BAT, MX_INV, MX_OPEN = ("Both makers confirm", "Battery maker claims only",
                                    "Inverter maker lists it only", "Open-loop only (no comms)")
MX_NONE = f"Not stated in either maker's published guidance (checked {MATRIX_CHECKED})"
MX_NONE_SCHNEIDER = (f"Not stated in the battery maker's published guidance (checked {MATRIX_CHECKED}); "
                     "Schneider's list could not be reached")
MX_SRC = {
    # battery makers
    "eg4qsg": ("EG4 LifePower4 V2/V3 quick-start guide v1.3.1, compatible inverter list and protocol IDs",
               "https://eg4electronics.com/wp-content/uploads/2024/06/EG4-LifePower4-Quick-Start-Guide.pdf"),
    "eg4lls": ("EG4 LL-S 48V 100Ah spec sheet v1.2.5", "https://eg4electronics.com/wp-content/uploads/2024/04/EG4-LL-48V-100A-Spec-Sheet.pdf"),
    "ewpage": ("Eco-Worthy Cubix100 Pro V3 product page",
               "https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973"),
    "ewman": ("Eco-Worthy Cubix100 Pro V3 manual A-1-V4.01 (October 2026), protocol table",
              "https://cdn.shopify.com/s/files/1/0253/9752/6580/files/Cubix_100_Pro_V3_User_Manual_online_A-1-V4.01.pdf"),
    "vca": ("Vatrer 48V 100Ah heated WiFi rack listing (Vatrer's Canada store)",
            "https://www.vatrerpower.ca/products/vatrer-48v-100ah-heated-lifepo4-server-rack-battery-with-wifi"),
    "vde": ("Vatrer pairing guide for Victron, Deye and Growatt (German, August 25, 2026)",
            "https://www.vatrerpower.de/blogs/knowledges/wechselrichter-kompatibilitat-victron-deye-growatt-mit-vatrer-batterien-koppeln"),
    "ltpage": ("LiTime 48V 100Ah ComFlex product page", "https://www.litime.com/products/48v-100ah-lithium-home-storage-battery"),
    "sghpage": ("SunGoldPower SGH48100T product page", "https://sungoldpower.com/products/sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating"),
    "sghman": ("SunGoldPower SGH48100T manual V-00, protocol table and wiring appendix",
               "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG_48100T_1_-20240730.pdf"),
    "sgppage": ("SunGoldPower SG48100P product page", "https://sungoldpower.com/products/48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p"),
    # inverter makers
    "eg4inv": ("EG4 18kPV battery compatibility list V1.0.1", "https://eg4electronics.com/wp-content/uploads/2024/07/EG4-18kPV-Battery-Compatibility-List.pdf"),
    "victron": ("Victron battery compatibility page (modified September 23, 2026)", "https://www.victronenergy.com/live/battery_compatibility:start"),
    "solark": ("Sol-Ark Low Voltage 48V Battery Integration Guide, TB-00012 Rev 7",
               "https://sol-ark.com/wp-content/uploads/prod-doc/LV_Batt_Integration_Rev7_8May2026.pdf"),
    "growatt": ("Growatt approved LV battery list, Growatt-LV48-0028 (issued December 21, 2026)",
                "https://en.growatt.com/upload/file/Growatt_Approved_LV_Battery_List.pdf"),
    "deye": ("Deye approved battery list DY-LV48-0135 (issued December 18, 2026)",
             "https://www.deyeinverter.com/deyeinverter/2026/12/22/Deye-Approved-Battery-list-DY-LV48-0135.pdf"),
    "srne": ("SRNE HESP4865U140-HUS manual V01, BMS protocol list (SRNE publishes no separate approved list)",
             "https://www.srnesolar.com/userfiles/files/2025/11/28/SRNE_HESP4865U140-HUS(4-6.5kW)_US_120%26240V_Split-Phase_Hybrid_Solar%20Storage%20Inverter_User%20Manual_V01%5B20251101%5D.pdf"),
    "mpp": ("MPP Solar inverter selection guide, supported BMS brands", "https://www.mppsolar.com/v3/inverter-selection-guide-2/"),
}
MX_INVERTERS = ["EG4", "Victron", "Sol-Ark", "Growatt", "Deye", "Schneider", "SRNE", "MPP Solar"]
_INV_SRC = {"EG4": "eg4inv", "Victron": "victron", "Sol-Ark": "solark", "Growatt": "growatt", "Deye": "deye",
            "Schneider": None, "SRNE": "srne", "MPP Solar": "mpp"}
# battery -> (its own sources, {inverter: (class, note, extra battery-side sources)})
# A missing inverter means: neither side names the pair.
MX_ROWS = [
    ("EG4 LifePower4 V2/V3 and LL-S", ["eg4qsg", "eg4lls"], {
        "EG4": (MX_BOTH, "EG4's inverter lists name EG4 LL and LifePower4.", []),
        "Victron": (MX_BAT, "EG4: CAN, protocol ID 6. Victron's page does not list EG4.", []),
        "Sol-Ark": (MX_BAT, "EG4: CAN, protocol ID 3. Sol-Ark's guide does not list EG4 and calls unlisted batteries not certified.", []),
        "Growatt": (MX_BOTH, "Growatt names EG4-LL and LifePower4 (SR-48-100-LP4-IN-02) over CAN; code L51 on SPF models.", []),
        "Deye": (MX_BAT, "EG4: CAN, protocol ID 4. Deye's list has no EG4 row.", []),
        "Schneider": (MX_BAT, "EG4: RS485 only. Schneider's own list could not be reached.", []),
    }),
    ("Eco-Worthy Cubix100 Pro V3", ["ewpage", "ewman"], {
        "EG4": (MX_BAT, "Product page only; the manual's protocol table has no EG4 protocol. EG4's list does not name Eco-Worthy.", []),
        "Victron": (MX_BAT, "Page and manual (CAN). Victron does not list Eco-Worthy.", []),
        "Sol-Ark": (MX_BAT, "Product page only; not in the manual's protocol table. Sol-Ark does not list Eco-Worthy.", []),
        "Growatt": (MX_BAT, "Page and manual (RS485 and CAN). Growatt does not list Eco-Worthy.", []),
        "Deye": (MX_BAT, "Page and manual (RS485 and CAN). Deye does not list Eco-Worthy.", []),
        "SRNE": (MX_BAT, "Page and manual (RS485 and CAN). SRNE's protocol list does not include Eco-Worthy.", []),
    }),
    ("Vatrer 48V 100Ah heated WiFi rack", ["vca"], {
        "EG4": (MX_BAT, "Named on the listing. EG4's list does not name Vatrer.", []),
        "Victron": (MX_BAT, "Listing and pairing guide (CAN, 500 kbps). Victron does not list Vatrer.", ["vde"]),
        "Growatt": (MX_BAT, "Listing and pairing guide (RS485). Growatt does not list Vatrer.", ["vde"]),
        "Deye": (MX_BAT, "Listing and pairing guide (CAN). Deye does not list Vatrer.", ["vde"]),
    }),
    ("LiTime 48V 100Ah ComFlex", ["ltpage"], {
        "Victron": (MX_BAT, "Named on the product page. Victron does not list LiTime.", []),
        "Growatt": (MX_BAT, "Named on the product page. Growatt does not list LiTime.", []),
        "Deye": (MX_BAT, "Named on the product page. Deye does not list LiTime.", []),
    }),
    ("SunGoldPower SGH48100T (self-heating)", ["sghpage", "sghman"], {
        "EG4": (MX_BAT, "Product page only; not in the manual's protocol table. EG4's list does not name SunGoldPower.", []),
        "Victron": (MX_BAT, "Page and manual (CAN group 1). Victron does not list SunGoldPower.", []),
        "Sol-Ark": (MX_BAT, "Page and manual (CAN group 2). Sol-Ark does not list SunGoldPower.", []),
        "Growatt": (MX_BAT, "Page and manual (CAN group 2). Growatt does not list SunGoldPower.", []),
        "Deye": (MX_BAT, "Page and manual (CAN group 2). Deye does not list SunGoldPower by name.", []),
        "Schneider": (MX_BAT, "Page and manual (CAN group 3, custom cable). Schneider's own list could not be reached.", []),
        "MPP Solar": (MX_BAT, "Manual only (RS485 group 1). MPP Solar names other BMS brands.", []),
    }),
    ("SunGoldPower SG48100P", ["sgppage"], {
        "Victron": (MX_BAT, "Named on the product page. Victron does not list SunGoldPower.", []),
        "Growatt": (MX_BAT, "Named on the product page. Growatt does not list SunGoldPower.", []),
        "Deye": (MX_BAT, "Named on the product page. Deye does not list SunGoldPower by name.", []),
        "Schneider": (MX_BAT, "Named on the product page. Schneider's own list could not be reached.", []),
    }),
]


def _mx_links(keys):
    return " ".join(f'<a href="{MX_SRC[k][1]}" rel="nofollow noopener" title="{MX_SRC[k][0]}">[{list(MX_SRC).index(k) + 1}]</a>'
                    for k in keys)


def matrix_cell(bat_src, inverter, cell):
    inv = [_INV_SRC[inverter]] if _INV_SRC[inverter] else []
    if cell is None:
        text = MX_NONE_SCHNEIDER if inverter == "Schneider" else MX_NONE
        return f"<td>{text}. {_mx_links(bat_src + inv)}</td>"
    cls, _note, extra = cell
    return f"<td><b>{cls}</b> {_mx_links(bat_src + extra + inv)}</td>"


def matrix_html():
    """Inverter brands down the side, batteries across: six columns read
    on a phone, eight did not. The per-pair notes sit in a list below."""
    head = "".join(f"<th>{name}</th>" for name, _, _ in MX_ROWS)
    body = "".join(f"<tr><td><b>{i}</b></td>" + "".join(matrix_cell(src, i, cells.get(i)) for _, src, cells in MX_ROWS) + "</tr>"
                   for i in MX_INVERTERS)
    notes = "".join(f"<li><b>{name}.</b> " + " ".join(f"<i>{i}:</i> {cells[i][1]}" for i in MX_INVERTERS if i in cells) + "</li>"
                    for name, _, cells in MX_ROWS)
    srcs = "".join(f'<li><a href="{u}" rel="nofollow noopener">{label}</a></li>' for label, u in MX_SRC.values())
    return (f"<table><thead><tr><th>Inverter \u2193 / battery \u2192</th>{head}</tr></thead><tbody>{body}</tbody></table>"
            f"<p><b>What each claim rests on</b>, battery by battery:</p><ul>{notes}</ul>"
            f"<p class='note'>Numbered sources, all read on {MATRIX_CHECKED}:</p><ol class='note'>{srcs}</ol>")


_MATRIX_SECTION = ("Who lists whom: the two-sided compatibility matrix (checked Dec 28, 2026)", [
    "<p>A battery maker saying its module works with your inverter is half the answer. The other half is whether the "
    "<i>inverter</i> maker lists that battery, because that list is what its support desk and warranty go by. "
    "This matrix reads both sides: each battery maker's own listing or manual, and each inverter maker's own approved-battery list, "
    f"all on {MATRIX_CHECKED}. The cell labels mean:</p>"
    f"<ul><li><b>{MX_BOTH}:</b> the battery maker names the inverter brand and the inverter maker's list names the battery.</li>"
    f"<li><b>{MX_BAT}:</b> the battery maker names the inverter brand; the inverter maker's list does not name the battery.</li>"
    f"<li><b>{MX_INV}:</b> the reverse. We found no such pair this time.</li>"
    f"<li><b>{MX_OPEN}:</b> a maker says the pair works only without communication. No maker said this for these pairs, "
    "but every pair can run open loop on voltage settings (see below).</li>"
    f"<li><b>{MX_NONE}:</b> we read both documents and neither names the other.</li></ul>",
    matrix_html(),
    "<p><b>The asymmetry to know before you buy: EG4 and Sol-Ark.</b> EG4's LifePower4 quick-start guide lists Sol-Ark among its CAN inverters "
    "(protocol ID 3), and its LL-S spec sheet names Sol-Ark too. Sol-Ark's own Low Voltage Battery Integration Guide (Rev 7, effective March 24, 2026) "
    "does not list EG4 among its certified or proven batteries, and says: &quot;If not listed, the battery has not been certified to work with Sol-Ark hybrid inverters, "
    "or tested by Sol-Ark, but Sol-Ark inverters are designed to be battery agnostic and can generally function with most 48V batteries.&quot; "
    "It adds that it &quot;does not offer technical support for battery communications with battery models not listed&quot; and that its warranty "
    "&quot;does not cover damage caused by any battery that is not specifically listed.&quot; "
    "So an EG4 battery on a Sol-Ark may well talk, but Sol-Ark's support and warranty will not stand behind the pairing. Ask Sol-Ark in writing if that matters to you.</p>",
    "<p><b>What else the matrix shows.</b> Only two pairs are confirmed from both sides, and both involve EG4: with EG4's own inverters, and with Growatt, "
    "whose December 21, 2026 list names EG4's LL and LifePower4 batteries. None of the four rack brands we price (Eco-Worthy, LiTime, SunGoldPower, Vatrer) "
    "appears on any inverter maker's list we read. Their compatibility claims are the battery maker's own. "
    "Victron's page says third-party batteries not on its list &quot;are permitted under warranty&quot; but need support from a local supplier; "
    "Growatt and Deye both say the buyer should confirm compatibility with the battery supplier and that they are not liable for communication failures.</p>",
    "<p class='note'>Reading notes. Product pages and manuals from the same maker sometimes disagree: Eco-Worthy's and SunGoldPower's product pages name EG4 "
    "(and Eco-Worthy's names Sol-Ark) while their manuals' protocol tables do not, and SunGoldPower's SGH48100T manual names MPP Solar while its product page does not. "
    "Where they differ, the cell says which document names the pair. Deye's list includes a brand written only as &quot;SUG&quot;; the list does not say who that is, "
    "so we do not count it as SunGoldPower. Vatrer's US store would not load for us, so its row uses the same model's listing on Vatrer's Canada store. "
    "Schneider points to its XW Pro Li-ion Battery Solution Guide for the list, and no copy was reachable on Schneider's own site, so its side of every cell is unverified. "
    "SRNE and MPP Solar publish no approved-battery list as such: SRNE's manual has a BMS protocol pick-list, and MPP Solar names Pylontech, WECO, Soltaro and its own LIB protocol. "
    "Lists change; your exact inverter model, firmware and both manuals override any cell here.</p>",
])

_PROTOCOL_SECTION = ("Protocol and cable notes the makers publish", [
    "<p>Only notes printed in a maker's own document are here. Where none is published for a pair, we say nothing rather than guess a pinout.</p>",
    "<table><thead><tr><th>Maker and document</th><th>Port and protocol</th><th>Master and settings</th><th>Cable and pinout</th></tr></thead><tbody>"
    "<tr><td>EG4 LifePower4 V2/V3 (quick-start guide v1.3.1)</td><td>CAN for EG4, Growatt, Sol-Ark, Deye, Victron and others; RS485 for EG4, Growatt, Schneider and Voltronic</td>"
    "<td>&quot;Only the host battery (Address 1) needs the inverter protocol to be set.&quot; CAN protocol IDs: 1 EG4/Lux, 2 Growatt, 3 Sol-Ark, 4 Deye, 5 Megarevo, 6 Victron, 7 Luxpower, 8 SMA</td>"
    "<td>Battery RJ45: pin 1 RS485-B, 2 RS485-A, 3 CAN ground (optional), 4 CAN-H, 5 CAN-L. 120 ohm terminators in Comm1 of the master and Comm2 of the last battery</td></tr>"
    "<tr><td>EG4 18kPV (manual and battery list)</td><td>CAN or RS485; the list gives a CAN code and an RS485 code per battery brand</td>"
    "<td>&quot;The inverter communication cable must be connected to the master battery.&quot; LifePower4 V1 needs a firmware update for closed loop</td>"
    "<td>Inverter port: pin 1 RS485-B, 2 RS485-A, 4 CAN-H, 5 CAN-L</td></tr>"
    "<tr><td>Eco-Worthy Cubix100 Pro V3 (manual V4.01)</td><td>RS485-1 and CAN go to the inverter; RS485-2 and RS485-3 link the batteries. Default protocol Pylon</td>"
    "<td>DIP address 1 is the master. Protocol set on the touchscreen or in the app</td>"
    "<td>RS485-1: pins 1 and 8 B, pins 2 and 7 A. CAN: pin 4 CAN-H, 5 CAN-L, 3 and 6 ground</td></tr>"
    "<tr><td>SunGoldPower SGH48100T (manual V-00)</td><td>Three protocol groups: CAN 1 (Victron, SMA and others), CAN 2 (Sol-Ark, Growatt, Deye, Luxpower and others), CAN 3 (Schneider); MPP is on RS485 group 1</td>"
    "<td>&quot;Only the master battery needs to set the Protocol ID and keep all slave battery default settings&quot;, by DIP switch</td>"
    "<td>Sol-Ark: battery pins 4 and 5 to inverter pins 4 and 5. Victron: 4 to 7, 5 to 8. Schneider Conext Gateway: a customized cable</td></tr>"
    "<tr><td>Vatrer (pairing guide, German, Aug 2026)</td><td>CAN at Victron's 500 kbps; Growatt over RS485 (program 05 set to Li, then the protocol, for example L51 or L01/L02)</td>"
    "<td>Deye: inverter CAN port to the master battery's CAN port, battery DIP switches to the Deye or Pylontech protocol</td>"
    "<td>Victron BMS-Can side: pin 7 CAN-H, pin 8 CAN-L, pin 3 ground. A standard Ethernet cable does not always fit; use a type-B or custom CAN cable and a terminator on the GX device's free port</td></tr>"
    "<tr><td>Growatt (approved list LV48-0028)</td><td>EG4 batteries over CAN</td><td>Setup code L51 on SPE/SPF, 01 on SPH/SPM HU. If EG4 batteries give trouble, update the battery firmware first</td><td>Not stated</td></tr>"
    "<tr><td>Sol-Ark (integration guide Rev 7)</td><td>CAN; the RS-485 Modbus port on outdoor-rated systems and the 18K is not for battery comms (except Storz)</td>"
    "<td>For reliable CAN, inverter firmware C 1.4.5.2 or later</td><td>The 18K uses one RJ45 &quot;Battery CANBus&quot; port</td></tr>"
    "</tbody></table>",
    f"<p class='note'>Sources: the numbered documents under the matrix above, read {MATRIX_CHECKED}. Pin numbers from SunGoldPower's wiring appendix were read from drawings; "
    "check them against the printed manual before you crimp a cable.</p>",
])

GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "inverter-compatibility",
        "updated": "2026-12-28",
        "title": "Server Rack Battery Not Communicating With Inverter? Fixes, Error Codes and a Compatibility Table",
        "desc": "Why a server rack battery won't talk to an EG4, Growatt, Victron or Deye inverter: wrong RJ45 port, cable pinout, DIP switches, protocol and firmware, in the order to check them. A two-sided matrix of which battery makers and inverter makers list each other, sourced and dated. Live rack prices refreshed {date}.",
        "h1": "Server Rack Battery Not Talking to Your Inverter? Fix It in This Order",
        "blurb": "Why closed-loop comms fail (port, pinout, DIP switches, protocol, firmware), what EG4 and Growatt error codes mean, and a matrix of which battery and inverter makers actually list each other.",
        "lede": "When a server rack battery won't communicate with the inverter, it is almost always one of six things: <b>the cable is in the wrong RJ45 port, the cable's pinout doesn't match, the DIP switches were set wrong or after power-on, the inverter is still set to lead-acid, the battery and inverter are speaking different protocols, or one side needs a firmware update</b>. The inverter's error code tells you which side to look at: EG4's 6000XP shows warning 00 (\"communication failure with battery\"), the EG4 3000EHV-48 shows warning 19 (\"lithium battery communication failure\"), and Growatt's SPF 5000 ES shows warning 20 (\"BMS communication error\"). Work the checklist below in order. If nothing fixes it, the bank still runs safely in open loop on voltage settings. Before you buy, check both sides of the pairing: our matrix shows that a battery maker listing an inverter does not mean the inverter maker lists the battery (EG4 names Sol-Ark; Sol-Ark's own list does not name EG4). The {n} rack modules we track are priced per watt-hour underneath.",
        "filter": "all",
        "table_heading": "Every server rack battery we track, ranked by $/Wh",
        "sections": [
            ("The 6-step comms checklist, in the order that finds the fault fastest", [
                "<ol>"
                "<li><b>Right port on the battery.</b> Rack modules have several RJ45 sockets that look identical. Only the inverter-facing ones (often labelled CAN and RS485 or RS485-1) talk to the inverter; the others are for module-to-module links. On Eco-Worthy's Cubix 100, for example, RS485-1 and CAN go to the inverter, while RS485-2 and RS485-3 are only for the batteries' own bus. The cable goes into the <b>master</b> module, never a slave.</li>"
                "<li><b>Right port on the inverter, and the right pins.</b> A plain Ethernet patch cable only works when both ends put the same signals on the same pins. EG4's 6000XP carries CAN-H/CAN-L on pins 4 and 5 and RS485 B/A on pins 1 and 2; Growatt's SPF ES BMS port uses the same layout. Victron's BMS-Can port uses different pins, so a straight cable often fails there and a custom-crimped one works. Compare both manuals' pin tables before you blame the battery, and buy or build the cable to them.</li>"
                "<li><b>DIP switches set with the power off.</b> The master address (and on many brands, the protocol) is read from the DIP switches when the module boots. Flip them on a running module and nothing changes until you power it fully off and on again. A bank where two modules share an address, or none is master, also throws comm errors.</li>"
                "<li><b>Inverter set to lithium, then the battery's protocol.</b> Leaving the inverter on a lead-acid or user-defined type means it never looks for the BMS. On the EG4 6000XP you set setting 3 to lithium and then pick the brand (0 = EG4, 2 = Pylon, 6 = LuxPower, 8 = Dyness). On the EG4 3000EHV-48 it is program 05 (LI 1 to LI 5). On the Growatt SPF ES it is program 05 = LI, then program 36 picks the protocol: L01 to L50 are RS485, L51 to L99 are CAN.</li>"
                "<li><b>Battery set to a protocol the inverter speaks.</b> Many rack modules carry a dozen protocols and default to one. Eco-Worthy's Cubix 100 defaults to Pylontech and switches protocol in its app; LiTime's ComFlex picks it on the touchscreen. When in doubt, Pylontech is the most widely shared language: put both ends on it (Pylon on the battery, the Pylon brand code on the inverter) and on the matching port type, CAN to CAN or RS485 to RS485.</li>"
                "<li><b>Firmware.</b> If every setting is right and it still fails, ask the battery maker whether your firmware version supports your inverter. LiTime says its ComFlex batteries add protocols such as SMA, Deye and Growatt by over-the-air update, and EG4 says its own LifePower4 V1 batteries need a firmware update for closed loop with the 6000XP.</li>"
                "</ol>",
                "<p>Doing the setup in the right order prevents most of this. Our <a href=\"/server-rack-battery-setup-guide/\">setup guide</a> walks the addresses, link cables and first power-up step by step.</p>",
            ]),
            ("What the error codes mean", [
                "<table><thead><tr><th>Inverter</th><th>Code</th><th>What the maker's manual says</th><th>Look at</th></tr></thead><tbody>"
                "<tr><td>EG4 6000XP</td><td>Warning 00</td><td>Communication failure with battery: no CAN or RS485 data</td><td>Cable pinout, which port, DIP switches, supported protocol</td></tr>"
                "<tr><td>EG4 6000XP</td><td>Warning 04</td><td>Battery fault: comms work, but the BMS is not allowing charge or discharge</td><td>A fault light on the battery; restart the batteries; the protocol</td></tr>"
                "<tr><td>EG4 3000EHV-48</td><td>Warning 19</td><td>Lithium battery communication failure</td><td>Program 05 protocol; the RS485 pinout (this model's manual describes BMS comms over RS485)</td></tr>"
                "<tr><td>EG4 3000EHV-48</td><td>Warning 16</td><td>CAN communication loss</td><td>Cables unplugged; full shutdown and restart</td></tr>"
                "<tr><td>Growatt SPF 3500/5000 ES</td><td>Warning 20</td><td>BMS communication error: the lithium battery can't communicate</td><td>The cable, then program 36 protocol; Growatt says use US2 if the battery isn't on its list</td></tr>"
                "<tr><td>Growatt SPF 3500/5000 ES</td><td>Warning 04</td><td>Low battery voltage or SOC</td><td>With lithium, Growatt's FAQ says to first confirm the battery is actually communicating</td></tr>"
                "</tbody></table>",
                "<p>On Deye hybrids the screen shows a BMS communication fault until the battery mode is set to lithium with the right protocol; Vatrer's Deye pairing guide walks that menu. On Victron, closed loop runs through a GX device (Cerbo GX or similar) with the VE.Can port set to CAN-bus BMS at 500 kbit/s, a terminator in the free port, and DVCC switched on.</p>",
            ]),
            _MATRIX_SECTION,
            _PROTOCOL_SECTION,
            ("When it still won't talk: run it open loop", [
                "<p>Closed loop is worth having (the inverter shows the BMS's real state of charge and charges at the current the battery asks for), but it is not required. Every rack module also runs on voltage-based settings: set the inverter to its user-defined lithium type (Growatt calls it US2; EG4 and others call it user-defined) and enter the charge and cut-off voltages from the battery's manual. The battery's own BMS still protects the cells from overcharge, overdischarge and cold. Two limits to know: the inverter's state-of-charge reading becomes a voltage guess, and some makers allow fewer modules in parallel without comms (LiTime: 4 without communication, 16 with).</p>",
                "<p>Typical 16-cell LiFePO4 charge values are on our sister site's <a href=\"https://48vlifepo4battery.com/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>. If your modules sit in a cold garage, the inverter also needs to stop charging below freezing on its own in open loop; our <a href=\"/rack-battery-winter-heating-guide/\">heating guide</a> covers when a self-heating module is worth it.</p>",
            ]),
            ("Before you buy: the three questions", [
                "<ul><li>Is my exact inverter model (not just the brand) on this battery's current compatibility list, and on which port, CAN or RS485?</li>"
                "<li>Does the battery ship with the inverter cable, or do I need a custom pinout?</li>"
                "<li>Which DIP switch setting and battery-side protocol does the maker specify for my inverter, and is a firmware update needed?</li></ul>",
                "<p>Once the pairing is settled, the <a href=\"/how-many-server-rack-batteries/\">sizing guide</a> turns your loads into a module count, and the table below ranks every module we track by price per watt-hour.</p>",
                _COMMS_SRC,
            ]),
        ],
        "faqs": [
            ("Why won't my server rack battery communicate with my inverter?",
             "Usually one of six things: the cable is in a module-to-module port instead of the inverter port, the cable's pinout doesn't match the inverter's, the DIP switches were set after power-on or two modules share an address, the inverter is still set to lead-acid, the battery and inverter are on different protocols, or one side needs a firmware update. Check them in that order."),
            ("What does error 19 mean on an EG4 3000EHV inverter?",
             "EG4's 3000EHV-48 manual lists warning 19 as \"lithium battery communication failure\": the inverter isn't hearing the battery's BMS. Check program 05 is set to the right lithium protocol and that the RS485 cable has RS485-B on pin 1 and RS485-A on pin 2 at both ends."),
            ("What is warning 20 on a Growatt inverter?",
             "On the Growatt SPF 3500/5000 ES it is a BMS communication error. Growatt says to replace or check the BMS cable and confirm the battery is on its compatibility list; set program 05 to LI and pick the protocol in program 36 (L01 to L50 are RS485, L51 to L99 are CAN). If the battery isn't supported, Growatt says to set US2 and run without communication."),
            ("Can I use a regular Ethernet cable between my battery and inverter?",
             "Only if both ends put CAN or RS485 on the same pins. EG4's 6000XP and Growatt's SPF ES use pins 4 and 5 for CAN and 1 and 2 for RS485, which matches many rack batteries, but Victron's BMS-Can port does not, so a straight patch cable often fails there. Compare both manuals' pin tables."),
            ("Is an EG4 battery compatible with a Sol-Ark inverter?",
             "It depends whose list you read. EG4's LifePower4 guide and LL-S spec sheet list Sol-Ark (CAN, protocol ID 3). Sol-Ark's own battery integration guide (Rev 7, 2026) does not list EG4, says unlisted batteries have not been certified or tested by Sol-Ark, offers no communication support for them, and excludes damage caused by an unlisted battery from its warranty. Checked December 28, 2026."),
            ("Which server rack batteries are on inverter makers' own approved lists?",
             "Of the brands in our matrix, only EG4: EG4's own inverters and Growatt's approved list (December 21, 2026) name its LL and LifePower4 batteries. Eco-Worthy, LiTime, SunGoldPower and Vatrer name several inverter brands themselves, but none appears on the Victron, Sol-Ark, Growatt, Deye, SRNE, MPP Solar or EG4 lists we read on December 28, 2026."),
            ("Do I need closed-loop communication with a server rack battery?",
             "No. Every rack module runs on voltage-based charge settings with any 48V inverter-charger, and its BMS still protects the cells. Closed loop gives you a true state of charge and BMS-controlled charge current, and some makers allow more modules in parallel with it (LiTime: 16 with, 4 without)."),
        ],
        "related": ["server-rack-battery-setup-guide", "how-many-server-rack-batteries", "48v-100ah-server-rack-battery"],
    },
]


# Audience research 2026-12-16 (persona pain 15): DIY builders paralleling
# 2 to 8 12V packs can't tell whether an MRBF on each post is enough or a
# Class T is required (DIY Solar Forum threads linked in the Notion row,
# r/SolarDIY question 2026-12-11). Fuse ratings come only from Blue Sea's
# own product pages and catalog; forum rules of thumb are quoted and
# attributed as forum advice, never as specs.
_FUSE_SRC = ("<p class='note'>Sources, checked December 16, 2026: Blue Sea Systems "
             "<a href=\"https://www.bluesea.com/products/5175/MRBF_Terminal_Fuse_-_30A\" rel=\"nofollow noopener\">MRBF terminal fuse</a> "
             "(30A to 300A; interrupt capacity 10,000A at 14V DC, 5,000A at 32V DC, 2,000A at 58V DC; 58V DC maximum; "
             "requires an MRBF terminal fuse block, not mounted directly on the post), "
             "<a href=\"https://www.bluesea.com/products/5117/Class_T_Fuse_-_225_Amp\" rel=\"nofollow noopener\">Class T fuse</a> "
             "(20,000A interrupt capacity at 125V DC; Blue Sea sells 110A to 400A) and the "
             "<a href=\"https://electerm.com/catalog/2024BlueSea.pdf\" rel=\"nofollow noopener\">2024 Blue Sea catalog</a> "
             "fuse table (MEGA/AMG 2,000A at 32V DC; ANL 6,000A at 32V DC; ABYC E-11 seven-inch rule). "
             "Forum quotes are from the DIY Solar Power Forum threads "
             "<a href=\"https://diysolarforum.com/threads/fuse-confusion.100205/\" rel=\"nofollow noopener\">Fuse confusion</a> (February 21, 2025) and "
             "<a href=\"https://diysolarforum.com/threads/fusing-on-parallel-12v-batteries-t-class-required-for-each-battery-or-just-mrbf.110496/\" rel=\"nofollow noopener\">Fusing on parallel 12V batteries</a> (August 13, 2025). "
             "Other fuse makers publish different ratings; read the data sheet for the exact fuse you buy. "
             "This page is general information, not an installation standard: your battery and inverter manuals, "
             "local code and a qualified electrician override it.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "how-to-fuse-parallel-lifepo4-batteries",
        "updated": "2026-12-16",
        "title": "How to Fuse Parallel LiFePO4 Batteries: MRBF vs Class T, Per Battery or Main",
        "desc": "MRBF or Class T for a 12V LiFePO4 bank? Interrupt ratings from Blue Sea's data sheets, the per-battery vs main-fuse layout, the 125% sizing rule, and worked 2- and 4-battery examples. Live 12V prices {date}.",
        "h1": "Fusing Parallel LiFePO4 Batteries: MRBF on Each Post, Class T on the Main",
        "blurb": "Why interrupt rating (AIC) decides MRBF vs Class T, where each fuse goes in a parallel bank, how to size it, and two worked 12V examples.",
        "lede": "For a parallel bank of <b>12V</b> LiFePO4 batteries, the common answer is an <b>MRBF fuse on a terminal block at each battery's positive post</b>, sized to that battery's BMS and cable, plus a <b>Class T fuse on the main positive</b> between the busbar and the inverter once the bank gets large. The deciding number is not the amp rating but the <b>interrupt capacity (AIC)</b>: the fault current a fuse can actually stop. Blue Sea rates its MRBF at 10,000A at 14V DC but only 2,000A at 58V DC, and its Class T at 20,000A at 125V DC. That is why MRBF is the usual pick at 12V, and Class T takes over as voltage and battery count rise. The rules, the layout and two worked examples are below; the {n} tracked 12V models from 100Ah to 314Ah are ranked by $/Wh underneath, cheapest stored energy today <b>${minppw}/Wh</b>.",
        "filter": "ah90_330",
        "table_heading": "12V LiFePO4 batteries from 100Ah to 314Ah, ranked by $/Wh",
        "sections": [
            ("Why there are so many opinions", [
                "<p>Search any DIY solar forum and you will find the same question asked over and over. One builder wrote in February 2025: <i>\"I've seen so many different opinions about fuses that I don't know what to think.\"</i> Another, paralleling four 12V packs that August: <i>\"Originally I was going to run all 4 batteries, each with t-class fuse, to the bus bar. But it seems that might be overkill for 100Ah 12V batteries.\"</i></p>",
                "<p>The opinions differ because they answer two different jobs a fuse does. The <b>amp rating</b> decides when the fuse opens on an overload, and it is sized to protect the cable. The <b>interrupt rating</b> decides whether the fuse can actually stop a dead short without arcing across. A lithium bank can deliver a very large current into a short, so for the fuse nearest the battery the second number matters as much as the first. Sort those two out and most of the disagreement goes away.</p>",
            ]),
            ("MRBF vs Class T vs the rest: interrupt ratings from the data sheets", [
                "<table><thead><tr><th>Fuse type (Blue Sea)</th><th>Amp range</th><th>Interrupt capacity (AIC)</th><th>Max voltage</th><th>Typical place in a LiFePO4 bank</th></tr></thead><tbody>"
                "<tr><td><b>MRBF</b> (terminal fuse)</td><td>30A to 300A</td><td>10,000A at 14V DC; 5,000A at 32V DC; 2,000A at 58V DC</td><td>58V DC</td><td>On a terminal block at each 12V battery's positive post</td></tr>"
                "<tr><td><b>Class T</b></td><td>110A to 400A</td><td>20,000A at 125V DC</td><td>125V DC</td><td>Main positive of a large bank; per battery at 24V/48V or in big 12V banks</td></tr>"
                "<tr><td>MEGA / AMG</td><td>100A to 300A</td><td>2,000A at 32V DC</td><td>32V DC</td><td>Branch circuits off the busbar, not the battery fuse</td></tr>"
                "<tr><td>ANL</td><td>35A to 750A</td><td>6,000A at 32V DC</td><td>32V DC</td><td>Branch circuits; below MRBF at 12V on both AIC and voltage</td></tr>"
                "</tbody></table>",
                "<p>Read the MRBF row from left to right: the same fuse that stops 10,000A at 12V is good for 5,000A at 24V and 2,000A at 48V. Higher voltage sustains an arc more easily, so a fuse's interrupt capacity falls as voltage rises. Class T keeps a 20,000A rating up to 125V DC, which is why it is the default for 48V banks and for the main fuse of large banks at any voltage.</p>",
                "<p>Two placement details from Blue Sea's own pages: the MRBF must sit in an MRBF terminal fuse block, not bolted straight onto the battery post, and the boating standard it cites (ABYC E-11) wants the overcurrent device within <b>seven inches</b> of the battery along the cable. Off a boat, \"as close to the battery as practical\" is the same idea: every inch of unfused cable is cable the fuse cannot protect.</p>",
            ]),
            ("Where the fuses go in a parallel bank", [
                "<p>A parallel bank has two kinds of fault to protect against, and they need fuses in two places:</p>",
                "<ul><li><b>A short downstream</b> (in the main cable, the inverter or a branch). Every battery feeds it at once. The <b>main fuse</b>, between the busbar and the inverter, opens it, and it must be able to interrupt what all the batteries together can deliver.</li>"
                "<li><b>A fault in one battery or its own cable.</b> Now the <i>other</i> batteries in the bank dump current into the faulted one through its cable. A main fuse never sees this current, because it does not flow through the main cable. Only a <b>fuse on each battery's own lead</b>, at the battery end, can stop it.</li></ul>",
                "<p>That second case is the reason per-battery fuses exist, and the reason a single main fuse is not enough for a parallel bank. The usual layout is: <b>battery &gt; its own fuse at the post &gt; equal-length cable &gt; positive busbar &gt; main fuse (and a disconnect) &gt; inverter</b>, with smaller branch fuses off the busbar for the charger and solar controller. Equal-length cables from each battery to the busbars also keep the current sharing even; our <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a> covers that wiring.</p>",
            ]),
            ("The rule of thumb owners use (and where it comes from)", [
                "<p>The most-quoted rule on the DIY Solar Power Forum, from member robbob2112 in that February 2025 thread, is worth reading as it was written: <i>\"Use a mrbf fuse on the positive battery post rated at 125% of the bms output.\"</i> And for the type of fuse: <i>\"12v - 4 or less batteries in parallel - MRBF -- more class T\"</i>, MRBF or Class T at 24V, and Class T above 24V.</p>",
                "<p>That is forum advice from experienced builders, not a standard, but it lines up with the data sheet numbers above: MRBF has its full 10,000A rating at 12V, and the more batteries can pour current into one fault, or the higher the voltage, the more the 20,000A Class T makes sense. How we would apply it:</p>",
                "<table><thead><tr><th>Bank</th><th>Fuse at each battery</th><th>Main fuse</th></tr></thead><tbody>"
                "<tr><td>12V, 1 to 4 batteries in parallel</td><td>MRBF on a terminal block</td><td>Sized to the main cable; Class T is the cautious choice, especially as the bank grows</td></tr>"
                "<tr><td>12V, 5 or more in parallel</td><td>Class T per battery (the forum rule)</td><td>Class T</td></tr>"
                "<tr><td>24V (2S strings, or native 24V)</td><td>MRBF or Class T (MRBF's AIC is 5,000A at 32V)</td><td>Class T</td></tr>"
                "<tr><td>48V (4S strings, or native 48V)</td><td>Class T, or the battery's own built-in breaker where the maker provides one</td><td>Class T</td></tr>"
                "</tbody></table>",
                "<p><b>Sizing the amp rating:</b> the fuse protects the cable, so the cable must be rated to carry at least the fuse's amps. Start from about 125% of the battery's BMS continuous current (the forum rule), round up to the next fuse size, then size the cable to that fuse. For the main fuse, start from your inverter's maximum DC input current in its manual and size the main cable and fuse to it. Never \"fix\" nuisance blowing by fitting a bigger fuse on the same cable.</p>",
            ]),
            ("Worked examples: two and four 12V 100Ah batteries", [
                "<p><b>Two 12V 100Ah batteries, each with a 100A BMS, running a 1,000W-class inverter.</b> The bank can deliver about 200A continuous (2 &times; 100A), and the inverter needs roughly 1,000W / 12.8V = 78A before losses. Fuse each battery with a 125A MRBF on a terminal block (125% of 100A), with cable from each battery to the busbar rated for at least 125A. Fuse the main positive to the inverter's input current and its cable; at this size an MRBF or Class T on the main both have the AIC at 12V, and many builders still choose Class T for the main.</p>",
                "<p><b>Four 12V 100Ah batteries, each with a 100A BMS, running a 2,000W-class inverter.</b> Each battery still gets a 125A MRBF at its own post, sized to its own cable. The difference is the main: four batteries can together feed about 400A continuous and far more into a short, and a 2,000W inverter pulls around 156A at 12.8V before losses. Put a Class T on the main positive between the busbar and the inverter, sized to the inverter's maximum input current and the main cable from its manual. This is the layout the August 2025 thread arrived at: an MRBF per battery on the busbar, then a Class T toward the inverter. At five or more batteries, move each battery to Class T as well.</p>",
                "<p>Both examples assume identical batteries bought together; mixing capacities changes how the current splits, which is why the <a href=\"/add-different-capacity-lifepo4-battery/\">adding a different-capacity battery</a> page tells you to fuse each battery on its own lead. To check what the BMS rating means for your inverter size in the first place, use the <a href=\"/what-size-inverter-for-12v-lifepo4-battery/\">inverter sizing guide</a>.</p>",
            ]),
            ("Common mistakes", [
                "<ul><li><b>A MEGA or ANL as the battery fuse.</b> At 32V DC Blue Sea rates MEGA at 2,000A and ANL at 6,000A interrupt capacity. Fine for branch circuits off the busbar; not the fuse to put at a lithium battery's post.</li>"
                "<li><b>Only one main fuse on a parallel bank.</b> It cannot see a fault between two batteries. Each battery needs its own fuse at its own post.</li>"
                "<li><b>Fuse at the wrong end of the cable.</b> A fuse at the inverter end leaves the whole cable run unprotected from the battery side. Fuse at the source.</li>"
                "<li><b>A cheap no-name Class T or MRBF.</b> The interrupt rating is the whole point, and you cannot test it at home. Buy from a maker that publishes it on a data sheet.</li>"
                "<li><b>Assuming the BMS is the fuse.</b> A BMS switches off overloads, but it is a set of transistors that can fail shorted, and teardowns have found <a href=\"/are-cheap-lifepo4-batteries-safe/\">budget batteries with no overcurrent protection at all</a>. The fuse is the last line if it does.</li></ul>",
                _FUSE_SRC,
            ]),
        ],
        "faqs": [
            ("Do I need a fuse on each battery in a parallel LiFePO4 bank?",
             "Yes. A main fuse only protects against faults downstream of the busbar. If one battery or its cable faults, the other batteries feed current into it through its own cable, and only a fuse on that battery's lead at the battery end can stop it. The usual choice at 12V is an MRBF on a terminal block at each post."),
            ("Is an MRBF fuse good enough for a LiFePO4 battery?",
             "At 12V, usually yes: Blue Sea rates its MRBF at 10,000A interrupt capacity at 14V DC. That falls to 5,000A at 32V DC and 2,000A at 58V DC, so at 48V, or for the main fuse of a large bank, a Class T (20,000A at 125V DC) is the safer choice."),
            ("When do I need a Class T fuse?",
             "Use Class T where the possible fault current is highest: the main positive of a large bank, any 48V bank, and, by the common forum rule, on each battery once you parallel more than four 12V batteries. Its 20,000A interrupt rating holds up to 125V DC."),
            ("What size fuse for a 12V 100Ah LiFePO4 battery?",
             "Size it to the BMS and the cable, not the amp-hours. A common rule is about 125% of the BMS continuous rating, so a 100A BMS gets a 125A fuse, with cable rated for at least 125A. Check your battery's manual: some makers specify the fuse size."),
            ("Can I use an ANL or MEGA fuse on a lithium battery?",
             "Not as the battery fuse. Blue Sea rates ANL at 6,000A and MEGA at 2,000A interrupt capacity at 32V DC, below MRBF at 12V. They are fine for branch circuits off the busbar, such as a charger or solar controller lead."),
        ],
        "related": ["12v-lifepo4-series-parallel-guide", "add-different-capacity-lifepo4-battery", "what-size-inverter-for-12v-lifepo4-battery"],
    },
]

# ---------- Rack bank sizing calculator (2026-12-16, growth worker) ----------
# Growth experiment on a test site (Notion row "serverrackbatteries.com 'How
# many server rack batteries do I need?' home backup calculator"). Replaces
# the short /how-many-server-rack-batteries/ cluster page (same slug; the
# cluster entry stays for homepage cards and sibling links). Same sizing rule
# as the 48V site's bank calculator: nameplate = energy / 0.8 usable
# (/ 0.85 more for AC-side figures), modules = ceil(nameplate / 5,120Wh).
# Load wattages are the planning figures the old cluster page already used.
# Live $/Wh reaches the script through data- attributes on the form string
# (fmt() fills them); costs hide when the page's data is over 72 hours old,
# read from the disclosure's #fetched data-ts. The script block contains no
# {placeholders}, so fmt() leaves it untouched. No Powerwall price is typed
# here: the comparison links to the vs-Powerwall guide.
GUIDES["serverrackbatteries.com"] += [
    {
        "slug": "how-many-server-rack-batteries",
        "updated": "2026-12-16",
        "title": "How Many Server Rack Batteries Do I Need? Home Backup Calculator (48V 100Ah)",
        "desc": "Free server rack battery calculator: add up the loads you want to keep on and the outage hours (or your daily kWh and days), and get how many 48V 100Ah rack modules that takes, priced at live $/Wh. Refreshed {date}.",
        "h1": "How Many Server Rack Batteries Do I Need? Home Backup Calculator",
        "blurb": "Loads and outage hours, or daily kWh and days, in; number of 5.12kWh rack modules and a live batteries-only cost out. The formula is on the page.",
        "lede": "<b>Modules needed = watts you keep on × hours of backup ÷ 0.8 ÷ 5,120Wh</b>, rounded up. A standard 48V 100Ah server rack module stores 5.12kWh, and planning to use about 80% of it leaves headroom for the BMS cutoff, cold mornings and an ageing bank. So a fridge, lights, internet and a furnace blower (about 670W) for a 10-hour outage need 8.4kWh of nameplate (9.9kWh counting inverter loss): <b>two modules</b> either way. A whole day of the same loads needs four. The calculator below does that math for your loads, or from a daily kWh figure, and prices the bank at today's live floor of <b>${minppw}/Wh</b> across the {n} rack listings we track (about {low5k} to {med5k} per module, floor to median).",
        "filter": "all",
        "table_heading": "Every server rack battery we track, ranked by $/Wh",
        "sections": [
            ("The calculator", [
                "<form id='rbc' class='calc' action='#' onsubmit='return false' data-low='{minppw}' data-med='{medppw}'>",
                "<p><b>Size it from</b><br>"
                "<label><input type='radio' name='rbc-mode' value='loads' checked> The loads I want to keep on during an outage</label><br>"
                "<label><input type='radio' name='rbc-mode' value='kwh'> My daily kWh (a utility bill or energy monitor)</label></p>"
                "<fieldset id='rbc-loads'><legend><b>Loads to keep on</b> (planning figures; use the watts on your own appliance labels if you know them)</legend>"
                "<p><label><input type='checkbox' class='rbc-l' value='150' checked> Refrigerator (about 150W)</label><br>"
                "<label><input type='checkbox' class='rbc-l' value='100' checked> Lights (about 100W)</label><br>"
                "<label><input type='checkbox' class='rbc-l' value='20' checked> Internet modem and router (about 20W)</label><br>"
                "<label><input type='checkbox' class='rbc-l' value='400' checked> Furnace blower (about 400W)</label></p>"
                "<p><label for='rbc-x'><b>Other loads</b> (watts, added to the ticked ones)</label><br><input id='rbc-x' type='number' min='0' step='any' inputmode='decimal' value='0'></p>"
                "<p><label for='rbc-h'><b>Hours of backup</b></label><br><input id='rbc-h' type='number' min='0' step='any' inputmode='decimal' value='10'></p>"
                "</fieldset>"
                "<fieldset id='rbc-daily' hidden><legend><b>Daily energy</b></legend>"
                "<p><label for='rbc-kwh'><b>Energy used per day</b> (kWh; a bill's monthly kWh divided by the days in the period)</label><br><input id='rbc-kwh' type='number' min='0' step='any' inputmode='decimal' value='10'></p>"
                "<p><label for='rbc-d'><b>Days the bank must carry you</b></label><br><input id='rbc-d' type='number' min='0' step='any' inputmode='decimal' value='1'></p>"
                "</fieldset>"
                "<p><label><input id='rbc-inv' type='checkbox' checked> <b>Add inverter loss</b> (about 15%; leave it ticked when your watts or kWh are measured on the 120/240V side, which appliance labels and bills are)</label></p>"
                "</form>"
                "<div id='rbc-out' class='calc-out' aria-live='polite'><p><b>Result:</b> turn on JavaScript to see live results, or use the formula: modules = watts × hours ÷ 0.8 ÷ 0.85 ÷ 5,120, rounded up. 670W for 10 hours: 670 × 10 ÷ 0.8 ÷ 0.85 = 9.85kWh, so two 48V 100Ah modules.</p></div>",
                "<style>.calc select,.calc input[type=number]{width:100%;max-width:460px}.calc p{margin:10px 0}.calc fieldset{border:1px solid var(--line);border-radius:12px;padding:8px 16px;margin:10px 0}.calc-out{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:14px 0;background:#fff}.calc-out table{margin:8px 0}</style>",
                "<script>(function(){var f=document.getElementById('rbc'),out=document.getElementById('rbc-out');if(!f||!out)return;"
                "function q(id){return document.getElementById(id);}"
                "function num(id,d){var v=parseFloat(q(id).value);return isFinite(v)&&v>=0?v:d;}"
                "var low=parseFloat(f.getAttribute('data-low')),med=parseFloat(f.getAttribute('data-med')),MOD=5120;"
                "function stale(){var e=q('fetched');if(!e)return true;var t=new Date(e.getAttribute('data-ts')).getTime();return !isFinite(t)||t>Date.now()+36e5||(Date.now()-t)/36e5>72;}"
                "function usd(x){return '$'+Math.round(x).toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');}"
                "function mode(){var r=f.querySelector('input[name=rbc-mode]:checked');return r?r.value:'loads';}"
                "function calc(){var m=mode(),inv=q('rbc-inv').checked,wh=0,how='';"
                "q('rbc-loads').hidden=(m!=='loads');q('rbc-daily').hidden=(m!=='kwh');"
                "if(m==='loads'){var w=num('rbc-x',0),ls=f.querySelectorAll('.rbc-l');for(var i=0;i<ls.length;i++){if(ls[i].checked)w+=parseFloat(ls[i].value);}"
                "var h=num('rbc-h',0);if(!(w>0)||!(h>0)){out.innerHTML='<p><b>Result:</b> tick or enter at least one load and the hours of backup.</p>';return;}"
                "wh=w*h;how=Math.round(w)+'W × '+h+' hour'+(h===1?'':'s');}"
                "else{var k=num('rbc-kwh',0),d=num('rbc-d',0);if(!(k>0)||!(d>0)){out.innerHTML='<p><b>Result:</b> enter the kWh you use per day and the number of days.</p>';return;}"
                "wh=k*1000*d;how=k+' kWh a day × '+d+' day'+(d===1?'':'s');}"
                "var need=wh/0.8/(inv?0.85:1),n=Math.max(1,Math.ceil(need/MOD)),bank=n*MOD,old=stale(),priced=!old&&isFinite(low)&&low>0;"
                "var h2='<p><b>Nameplate needed:</b> <b>'+(need/1000).toFixed(1)+' kWh</b> ('+how+' = '+(wh/1000).toFixed(1)+' kWh, ÷ 0.8 usable'+(inv?' ÷ 0.85 inverter':'')+').</p>'"
                "+'<p><b>Server rack modules:</b> <b>'+n+' × 48V 100Ah</b> = '+(bank/1000).toFixed(2)+' kWh bank.</p>';"
                "if(priced){h2+='<p><b>Batteries only, at today\\'s live prices:</b> '+usd(bank*low)+(isFinite(med)&&med>0?' at the floor $/Wh, '+usd(bank*med)+' at the median':'')+'. No inverter, rack, cables or install; what the rest of the invoice adds is on the <a href=\\'/server-rack-battery-vs-powerwall-cost/\\'>rack bank vs Powerwall breakdown</a>.</p>';}"
                "else{h2+='<p class=\\'note\\'>Costs hidden: the price data on this page is over 72 hours old. The module count above does not depend on price.</p>';}"
                "if(bank>80000){h2+='<p class=\\'note\\'>Over 80kWh: more than the model residential code allows in one garage, outbuilding or outdoor area. See <a href=\\'/where-to-install-server-rack-battery/\\'>where a rack battery can go</a>, and check each module\\'s parallel limit on its product page.</p>';}"
                "else if(bank>40000){h2+='<p class=\\'note\\'>Over 40kWh: more than the model residential code allows in a basement or utility room (garages and outdoor areas allow 80kWh). See <a href=\\'/where-to-install-server-rack-battery/\\'>where a rack battery can go</a>.</p>';}"
                "h2+='<p class=\\'note\\'>Planning estimate on the method below.'+(m==='loads'?' Each load is counted as running the whole time; a fridge or furnace cycles on and off, so the real draw is lower and this errs toward a bigger bank.':' Measure your real daily kWh for the exact answer.')+'</p>';"
                "out.innerHTML=h2;}"
                "f.addEventListener('input',calc);f.addEventListener('change',calc);calc();})();</script>",
            ]),
            ("The method, stated once", [
                "<ol><li><b>Energy to cover</b> = the watts you keep on × the hours of backup, or your daily kWh × the days the bank must carry you.</li>"
                "<li><b>Usable headroom</b>: divide by 0.8. Planning to use about 80% of rated capacity leaves a reserve for the BMS low-voltage cutoff, cold weather and capacity lost as the bank ages.</li>"
                "<li><b>Inverter loss</b>: divide by 0.85 when your figure is measured on the AC side (appliance labels, utility bills, smart panels), because the inverter turns some of the battery's energy into heat on the way to your outlets.</li>"
                "<li><b>Modules</b> = nameplate needed ÷ 5,120Wh, rounded up. A 48V server rack module is 51.2V nominal × 100Ah = 5.12kWh, the same energy whichever brand's case it comes in.</li></ol>",
                "<p>This is the same rule our 48V sister site uses in its <a href=\"https://48vlifepo4battery.com/48v-battery-bank-calculator/\">48V battery bank calculator</a>, which also sizes 200Ah and 314Ah single batteries, so the two answers agree. The input that matters most is the load list: the best source is the watts on each appliance label or a plug-in meter, and for a whole circuit, a smart panel or energy monitor reading.</p>",
            ]),
            ("Worked examples", [
                "<table><thead><tr><th>Backup plan</th><th>Energy to cover</th><th>Nameplate (÷ 0.8)</th><th>Rack modules</th><th>Bank</th></tr></thead><tbody>"
                "<tr><td>Fridge, lights, internet (270W) for 12 hours</td><td class='num'>3.24kWh</td><td class='num'>4.05kWh</td><td class='num'>1</td><td class='num'>5.12kWh</td></tr>"
                "<tr><td>Add a furnace blower (670W) for 10 hours</td><td class='num'>6.7kWh</td><td class='num'>8.38kWh</td><td class='num'>2</td><td class='num'>10.24kWh</td></tr>"
                "<tr><td>The same 670W for a full day</td><td class='num'>16.08kWh</td><td class='num'>20.1kWh</td><td class='num'>4</td><td class='num'>20.48kWh</td></tr>"
                "<tr><td>10kWh-a-day home, 2 days</td><td class='num'>20kWh</td><td class='num'>25kWh</td><td class='num'>5</td><td class='num'>25.6kWh</td></tr>"
                "<tr><td>30kWh-a-day home, 1 day</td><td class='num'>30kWh</td><td class='num'>37.5kWh</td><td class='num'>8</td><td class='num'>40.96kWh</td></tr>"
                "</tbody></table>",
                "<p>The table uses the 0.8 headroom only, for figures already measured on the battery side; tick the inverter box in the calculator for AC-side numbers and the counts rise by about 15%. The last row is the one to notice: eight modules is 40.96kWh, just over the 40kWh the model residential code allows in a basement or utility room, so that bank belongs in a garage or outbuilding, or gets trimmed to seven modules. The room-by-room limits are on our <a href=\"/where-to-install-server-rack-battery/\">placement guide</a>.</p>",
            ]),
            ("From a module count to a bank you can buy", [
                "<p>Every row in the table under this calculator is the same 5.12kWh class, so the module decision is a price decision: the cheapest stored energy today is <b>${minppw}/Wh</b> ({cheap_title} at {cheap_price}). Two modules is the common starting point; the <a href=\"/10kwh-battery-bank/\">10kWh bank page</a> prices that exact build. Buy the whole bank as one model, check that its comms protocol is on your inverter's list (the <a href=\"/inverter-compatibility/\">inverter compatibility page</a> covers the error codes when it is not), and set each module's address before the first power-up as the <a href=\"/server-rack-battery-setup-guide/\">setup guide</a> describes. If the alternative on the table is an installed wall battery, the <a href=\"/server-rack-battery-vs-powerwall-cost/\">rack bank vs Powerwall breakdown</a> puts the two invoices side by side, and the <a href=\"/server-rack-battery-price-per-kwh/\">price per kWh league table</a> tracks how module prices move.</p>",
            ]),
        ],
        "faqs": [
            ("How many server rack batteries do I need to power a house?",
             "Add up the watts of what must stay on, multiply by the hours of backup, divide by 0.8 for usable headroom (and by 0.85 for inverter loss when the watts are appliance-label figures), then divide by 5,120Wh per 48V 100Ah module and round up. A fridge, lights, internet and a furnace blower (about 670W) for 10 hours take two modules; the same loads for a full day take four."),
            ("How many kWh is one server rack battery?",
             "A standard 48V server rack module is 51.2V nominal × 100Ah = 5.12kWh of nameplate energy. Planning at 80% usable gives about 4.1kWh per module."),
            ("How many server rack batteries for a 10kWh home backup?",
             "Two 48V 100Ah modules make a 10.24kWh bank. That covers about 8kWh of loads at 80% usable, or about 7kWh of appliance-side energy after inverter loss. Covering a full 10kWh of loads takes three modules."),
            ("Is there a limit to how many rack batteries I can put in one place?",
             "Under the model US residential code, a basement or utility room is capped at 40kWh (seven 5.12kWh modules) and a garage, outbuilding or outdoor area at 80kWh (fifteen modules). Each module also lists a parallel limit on its product page. Your city's adopted code decides the final answer."),
            ("Why does the calculator divide by 0.8?",
             "Planning to use about 80% of rated capacity leaves a reserve for the BMS low-voltage cutoff, cold weather and capacity lost as the bank ages. It is the same figure our 48V sister site's bank calculator uses, so the two agree."),
        ],
        "related": ["where-to-install-server-rack-battery", "server-rack-battery-vs-powerwall-cost", "10kwh-battery-bank"],
    },
]

# ---------- Are cheap LiFePO4 batteries safe? (2026-12-16, growth worker) ----------
# Growth experiment on a test site (Notion Open Items row "12vlifepo4battery.com:
# 'Are cheap LiFePO4 batteries safe?' guide", graduated from Wally's
# 2026-11-22 idea). Every external fact below is from a dated, linked source in
# _SAFE_SRC; numbers about the live market come from placeholders only.
_SAFE_SRC = ("<p class='note'>Sources, checked December 16, 2026: The Cool Down, "
             "<a href=\"https://www.thecooldown.com/green-tech/cheap-lifepo4-battery-fire-risk-solar-diy/\" rel=\"nofollow noopener\">Off-grid owner says cheap battery burned shed down</a> "
             "(September 12, 2026, reporting an r/SolarDIY post); DIY Solar Power Forum, "
             "<a href=\"https://diysolarforum.com/threads/total-catastrophic-failure-and-fire-and-exploding-cells-vemdia-12v-100ah-lifepo4-group-31-battery.127230/\" rel=\"nofollow noopener\">Total catastrophic failure and fire</a> "
             "(July 9, 2026) and "
             "<a href=\"https://diysolarforum.com/threads/kanavano-conundrum.6325/\" rel=\"nofollow noopener\">Kanavano conundrum</a> (April 15, 2020); "
             "Hackaday, <a href=\"https://hackaday.com/2025/08/07/buying-large-lifepo4-batteries-how-cheap-is-too-cheap/\" rel=\"nofollow noopener\">Buying large LiFePO4 batteries: how cheap is too cheap?</a> "
             "(August 7, 2025), summarizing Will Prowse's "
             "<a href=\"https://www.youtube.com/watch?v=r9Ob5kk3qoQ\" rel=\"nofollow noopener\">$125 100Ah teardown</a>; Will Prowse, "
             "<a href=\"https://www.youtube.com/watch?v=9gLIv7wa01Q\" rel=\"nofollow noopener\">The $132 \"Dumfume\" LiFePO4 battery tested</a>; "
             "UL Standards &amp; Engagement, <a href=\"https://www.shopulstandards.com/ProductDetail.aspx?productId=UL1973\" rel=\"nofollow noopener\">UL 1973 scope</a> "
             "(edition of February 25, 2022, sections 1.3, 1.5 and 1.6); BatteryTrail, "
             "<a href=\"https://www.batterytrail.com/posts/rv-battery-safety-certifications-explained/\" rel=\"nofollow noopener\">RV battery safety certifications explained</a> "
             "(September 2, 2026). Prices in the teardowns are what the testers paid at the time, not today's prices. "
             "This page is general information, not a safety certification of any battery listed: your battery's manual, "
             "local code and a qualified electrician override it.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "are-cheap-lifepo4-batteries-safe",
        "updated": "2026-12-16",
        "title": "Are Cheap LiFePO4 Batteries Safe? What Teardowns and Fires Show ({year})",
        "desc": "Cheap 12V LiFePO4 batteries are not all unsafe, but teardowns keep finding missing cells, no overcurrent protection and missing BMS boards. What the evidence shows, a 7-point buyer check, and live 100Ah prices {date}.",
        "h1": "Are Cheap LiFePO4 Batteries Safe? The Evidence, Then a Buyer Check",
        "blurb": "Reported fires, what teardowns of budget 100Ah batteries found inside, what UL 1973 and UN 38.3 do and do not prove, and a 7-point check before you buy.",
        "lede": "<b>Short answer: the chemistry is safe, the cheapest packaging often is not.</b> LiFePO4 is the most thermally stable lithium chemistry sold for 12V use, so a well-built budget battery is a reasonable buy. The risk at the bottom of the market is what goes around the cells: teardowns of no-name 100Ah batteries have found <b>missing or recycled cells</b>, a <b>BMS with no overcurrent protection</b>, and in some cases <b>no real BMS at all</b>. In 2026 alone, one r/SolarDIY owner lost a shed to a 2019 AliExpress 100Ah battery and a forum member watched a months-old 100Ah battery burst cell by cell. Price is not the test: one $132 battery passed the same tests that a $125 battery failed. The check below is. Underneath, the {n} 12V 100Ah-class models we track from the makers' own stores are ranked by $/Wh, from <b>${minppw}/Wh</b> against a ${medppw}/Wh median.",
        "filter": "ah90_115_native",
        "table_heading": "12V 100Ah-class LiFePO4 batteries from maker stores, ranked by $/Wh",
        "sections": [
            ("What went wrong in the reported fires", [
                "<p><b>The shed fire (reported September 2026).</b> An off-grid owner posted on r/SolarDIY that a 100Ah LiFePO4 battery bought on AliExpress in 2019, charging from one solar panel inside a small waterside shed, caught fire and destroyed it: <i>\"The shed is gone, nothing left but a 20ft wide burn mark.\"</i> He added that he had always thought warnings about cheap Chinese LiFePO4 were overreacting.</p>",
                "<p><b>The exploding cells (July 2026).</b> On the DIY Solar Power Forum, a member described a 12V 100Ah group 31 battery bought new from an Amazon vendor the previous November, running a 34 lb thrust trolling motor and charged from two 315W panels through a charge controller. Ten days after it was connected: <i>\"After about ten cell explosions in about 6 minutes, I investigated and found the battery box to be compromised.\"</i> He smothered it with sand; cells kept failing under the sand.</p>",
                "<p>Neither post includes a teardown, so the root cause is unknown, and two posts are not a failure rate. What they show is that a LiFePO4 battery can still burn when something inside it fails, and that the first line of defence is the battery's own protection, then yours: a fuse and a safe place to mount it.</p>",
            ]),
            ("What teardowns of budget 100Ah batteries found", [
                "<table><thead><tr><th>Battery (as tested)</th><th>What the tester found</th></tr></thead><tbody>"
                "<tr><td>No-brand 12V 100Ah, $125 on Amazon (Will Prowse, summarized by Hackaday, August 2025)</td><td>98.5Ah and 98.8Ah in two capacity tests; <b>no overcurrent protection</b>, surging to over 400A until over-temperature shut it off; a row of <b>missing cells</b>, the rest re-sleeved; low-temperature charge protection did work. A near-identical $78 unit tested by another channel gave 88.9Ah with a different BMS.</td></tr>"
                "<tr><td>\"Dumfume\" 12V 100Ah, $132 (Will Prowse)</td><td>104.8Ah; <b>overcurrent protection on a dead short worked</b>, charge overcurrent protection worked, low-temperature charge cutoff worked, temperature sensor on the cells, insulation pads between cells. A 200A load ran until over-temperature, not overcurrent, cut it off.</td></tr>"
                "<tr><td>Kanavano 12V 100Ah, AliExpress (forum teardown, April 2020)</td><td>Sold and labeled as 100Ah, built from <b>four 90Ah cells</b>; the cells later drifted out of balance under a 10A charge. The seller refunded 10%.</td></tr>"
                "<tr><td>Several sub-$200 unknown-brand 100Ah batteries (forum thread, June 2024)</td><td>One member reported a teardown with <b>no BMS, just a balancer</b>; others reported budget brands that tested over 104Ah with working cutoffs.</td></tr>"
                "</tbody></table>",
                "<p>The pattern across the table: two batteries at nearly the same price behave completely differently. The one constant in the bad results is a pack sold under an unknown or rotating brand name, where, as Will Prowse put it of the $125 battery, the parts change from batch to batch. That is why a single good review of a no-name battery tells you little about the one you will receive.</p>",
            ]),
            ("What certifications prove, and what they do not", [
                "<ul><li><b>UN 38.3</b> is a transport test. Every lithium battery must pass it to be shipped legally, so seeing it on a listing tells you almost nothing extra.</li>"
                "<li><b>UL 1973</b> is the safety standard for stationary batteries, and its scope explicitly includes vehicle auxiliary power batteries used in RVs. It evaluates whether the battery system safely withstands simulated abuse, and it states that it does <i>not</i> evaluate capacity or reliability. A real UL 1973 listing is the strongest safety signal a 12V battery can carry; it says nothing about whether you get 100Ah.</li>"
                "<li><b>A UL logo without a listing</b> is not proof. A genuine listing can be looked up in UL's own product database by maker or model; a logo on a product photo cannot.</li></ul>",
                "<p>Few batteries at the bottom of the $/Wh table carry UL 1973. That does not make them dangerous, but it means the safety work falls to you: the checks below and a fuse.</p>",
            ]),
            ("A 7-point check before you buy a cheap 12V LiFePO4 battery", [
                "<ol><li><b>A maker you can name and reach.</b> Buy from the maker's own store or an authorized seller, so the warranty and any recall reach you. Every row in the table below links to a maker's own store. What each maker's warranty actually covers, and what voids it, is in the <a href=\"/lifepo4-battery-warranty/\">LiFePO4 battery warranty comparison</a>.</li>"
                "<li><b>A published BMS spec with overcurrent protection.</b> Look for a continuous rating and a short-circuit or surge cutoff in the manual, not just \"BMS protected\".</li>"
                "<li><b>Low-temperature charge protection</b> if the battery will ever charge below freezing. Our <a href=\"/lifepo4-cold-weather-charging/\">cold-weather charging guide</a> explains why.</li>"
                "<li><b>Independent tests of the same model.</b> A capacity test and a teardown of the exact model, recent enough to be the same build, beat any number of star ratings.</li>"
                "<li><b>A real certification listing</b>, if you need one (RV builders, insurers, some inspectors). Check it in UL's database, not on the box.</li>"
                "<li><b>A price that makes sense.</b> A 100Ah battery far below the floor of the table below is the profile of the bad teardowns, not a deal.</li>"
                "<li><b>Your own fuse.</b> Testers recommend a fuse on every budget battery, even ones whose BMS passed. Our <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers MRBF vs Class T and sizing.</li></ol>",
            ]),
            ("Install it so a failure stays small", [
                "<p>Mount the battery where a fire would not reach anything you cannot lose: not next to fuel, not in a wooden box packed with insulation, and not where nobody would notice smoke. Fuse it at the positive post. Check the case for swelling and the terminals for heat in the first weeks, and if a cell ever bulges or the case gets hot at rest, disconnect it and stop using it. The cheapest stored energy is only cheap if the battery is still there in five years; the <a href=\"/cheapest-12v-lifepo4-battery/\">cheapest 12V page</a> ranks the whole 12V field by $/Wh, and the <a href=\"/battle-born-alternatives/\">Battle Born alternatives</a> page weighs what the premium end pays for.</p>",
                _SAFE_SRC,
            ]),
        ],
        "faqs": [
            ("Are cheap LiFePO4 batteries safe?",
             "Many are. LiFePO4 is a stable chemistry, and teardowns have found budget 100Ah batteries with working overcurrent and low-temperature protection. Others had missing cells, no overcurrent protection or no real BMS. The safe ones are from a maker you can name, with a published BMS spec, independent tests of the same model, and a fuse you add yourself."),
            ("Can a LiFePO4 battery catch fire?",
             "Yes, though it is less likely than with other lithium chemistries. In 2026 an r/SolarDIY owner reported a shed fire from a 2019 AliExpress 100Ah battery, and a DIY Solar Power Forum member reported cells exploding in a months-old 100Ah battery. A fuse and a safe mounting spot limit the damage if a battery does fail."),
            ("Do cheap 12V LiFePO4 batteries have a BMS?",
             "Most do, but testers have found budget batteries whose BMS had no overcurrent protection, so it kept delivering over 400A until it overheated, and one forum teardown reported no BMS at all, just a balancer. Check the manual for a short-circuit cutoff, and fuse the battery either way."),
            ("Does UL 1973 mean a battery is good?",
             "It means the battery system passed safety abuse testing, and its scope covers RV auxiliary batteries. The standard says it does not evaluate capacity or reliability, so a listed battery can still be short of its rated amp-hours. Verify the listing in UL's database rather than trusting a logo."),
            ("What is a safe price for a 12V 100Ah LiFePO4 battery?",
             "There is no safe price, only safe signs: one $132 battery passed tests that a $125 one failed. The live table on this page shows today's 100Ah-class prices from maker stores, cheapest at ${minppw}/Wh as of {date}. Treat a price far below that floor from an unknown seller as a warning."),
        ],
        "related": ["cheapest-12v-lifepo4-battery", "how-to-fuse-parallel-lifepo4-batteries", "lifepo4-cold-weather-charging"],
    },
]

# Warranty guide (content worker lane B, 2026-12-19). Every term below is
# quoted or paraphrased from the maker's own warranty page, read on the date
# in _WARRANTY_SRC; owner stories are dated forum posts. Prices come only from
# the live table.
_WARRANTY_SRC = ("<p class='note'>Sources, checked December 19, 2026: LiTime, "
                 "<a href=\"https://www.litime.com/pages/warranty-policy\" rel=\"nofollow noopener\">Warranty Policy</a> and "
                 "<a href=\"https://www.litime.com/pages/return-refund-policy\" rel=\"nofollow noopener\">Return &amp; Refund Policy</a>; "
                 "Renogy, <a href=\"https://www.renogy.com/cdn/shop/files/RNG-4-243_Limited_warranty_A9_ALL_1__20260519141306.pdf\" rel=\"nofollow noopener\">Limited Warranty for All</a> "
                 "(version A9, May 2026, linked from Renogy's <a href=\"https://www.renogy.com/pages/shipping_warranty_return_faq\" rel=\"nofollow noopener\">warranty FAQ</a>); "
                 "Redodo, <a href=\"https://www.redodopower.com/pages/warranty-policy\" rel=\"nofollow noopener\">Warranty Policy</a>; "
                 "Eco-Worthy, <a href=\"https://www.eco-worthy.com/pages/warranty\" rel=\"nofollow noopener\">Warranty</a>; "
                 "SunGoldPower, <a href=\"https://sungoldpower.com/pages/warranty-return\" rel=\"nofollow noopener\">Warranty &amp; Return</a> and its "
                 "<a href=\"https://www.sungoldpower.com/products/12v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating\" rel=\"nofollow noopener\">12V 100Ah product page</a>; "
                 "BLUETTI, <a href=\"https://www.bluettipower.com/pages/warranty-policy\" rel=\"nofollow noopener\">Warranty Policy</a> and "
                 "<a href=\"https://www.bluettipower.com/pages/product-warranty-period\" rel=\"nofollow noopener\">Product Warranty Period</a>. "
                 "Owner reports: DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/litime-wont-respond-to-emails-about-a-bad-battery-they-sold-me.101690/\" rel=\"nofollow noopener\">LiTime won't respond to emails about a bad battery</a> (March 18 to 29, 2025); "
                 "iRV2, <a href=\"https://www.irv2.com/threads/back-to-square-one.2075161/\" rel=\"nofollow noopener\">Back to square one</a> (December 20, 2024); "
                 "Winnie Owners, <a href=\"https://www.winnieowners.com/threads/renogy-lithium-battery-died.730140/\" rel=\"nofollow noopener\">Renogy lithium battery died</a> (August 27, 2024); "
                 "DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/will-heres-a-sad-tale-of-three-weize-battery-failures.86687/\" rel=\"nofollow noopener\">Three Weize battery failures</a> (July 4, 2024). "
                 "Quotes are as posted. Warranty terms change: the maker's current page, and the warranty card in your box, govern. This page is general information, not legal advice.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-battery-warranty",
        "updated": "2026-12-19",
        "title": "LiFePO4 Battery Warranty: What the 5 Years Really Cover ({year})",
        "desc": "LiFePO4 battery warranties compared: LiTime, Renogy, Redodo, Eco-Worthy, SunGoldPower and BLUETTI terms side by side, how prorated refunds work, who pays shipping, what voids a claim, and what to keep from day one.",
        "h1": "LiFePO4 Battery Warranty: What the 5 Years Actually Cover",
        "blurb": "Six makers' warranty terms side by side: length, proration after year one, who pays shipping, the proof they ask for, and the exclusions buyers find too late.",
        "lede": "<b>A \"5-year warranty\" on a 12V LiFePO4 battery is usually full cover for the first 12 months and a shrinking credit after that.</b> LiTime and Renogy both prorate after year one, Redodo calls its 5 years \"pro-rate\", and Eco-Worthy's own warranty page lists 3 years for its LFP batteries, not 5. Every maker below asks for proof of purchase from the first buyer, and most void the claim for charging or storage that breaks the manual. Here are their terms side by side, read from each maker's own warranty page on December 19, 2026, plus what owners ran into when they actually claimed.",
        "filter": "ah90_115_native",
        "table_heading": "12V 100Ah-class LiFePO4 batteries from the makers' own stores, ranked by $/Wh",
        "sections": [
            ("The six makers' warranty terms, side by side", [
                "<table><thead><tr><th>Maker</th><th>Length (12V LiFePO4)</th><th>After year one</th><th>Return shipping on a valid claim</th><th>Who can claim</th></tr></thead><tbody>"
                "<tr><td>LiTime</td><td>5 years (12V, 20Ah and up)</td><td>Replacement is the default; a refund after 12 months loses a monthly depreciation fee</td><td>Not stated for claims after the 30-day return window</td><td>Original buyer, bought from LiTime's site or official Amazon store</td></tr>"
                "<tr><td>Renogy</td><td>3, 5, 7 or 8 years, by model</td><td>Prorated: you pay part of the replacement after 12 months</td><td>Renogy pays, if the claim is valid</td><td>Original buyer; a gifted or resold battery claims through the first buyer</td></tr>"
                "<tr><td>Redodo</td><td>5 years, \"pro-rate\"</td><td>Prorated (schedule not published on the page)</td><td>Prepaid label inside the lower 48 states; you pay outside them</td><td>Buyer, from the date of purchase</td></tr>"
                "<tr><td>Eco-Worthy</td><td>3 years for LFP batteries (10 years for some 48V rack and wall packs)</td><td>Repair, replacement, or in some cases a refund</td><td>Not stated; you pay all costs if the claim is judged invalid</td><td>Original buyer, continental US only</td></tr>"
                "<tr><td>SunGoldPower</td><td>Warranty page: 12 or 36 months by product. 12V 100Ah product page: 5 years</td><td>Not stated</td><td>Not stated beyond the 30-day return window</td><td>Original buyer only</td></tr>"
                "<tr><td>BLUETTI</td><td>60 months for the B1210 and B1232 12V batteries</td><td>Repair or a replacement, which may be refurbished</td><td>Not stated</td><td>Original buyer, from an official store, in the country of purchase; no warranty on gift products</td></tr>"
                "</tbody></table>",
                "<p>Two rows deserve a second look before you buy. <b>Eco-Worthy</b> sells several 12V batteries, but the warranty page itself says 3 years for LFP batteries, so if a listing or reseller promises longer, get the longer term in writing. <b>SunGoldPower's</b> 12V 100Ah product page says \"5 years warranty\" while its general warranty page says 12 or 36 months by product; ask which applies to your model and keep the answer. <b>Renogy's</b> term depends on the exact model number: its warranty document lists some 12V LFP models at 3 years, most at 5, and a few at 7 or 8, so check the model, not the brand.</p>",
            ]),
            ("How the proration math works", [
                "<p>Prorated means the maker credits you less the longer you have owned the battery. Two of the makers publish the formula.</p>",
                "<ul><li><b>Renogy</b> charges nothing for a replacement in months 0 to 12. After that, you pay <i>original price × (1 - remaining warranty months ÷ total warranty months)</i>. A $300 battery with a 60-month warranty that fails in month 36 has 24 months left, so the replacement costs you $300 × (1 - 24/60) = <b>$180</b>.</li>"
                "<li><b>LiTime</b> says its priority is a replacement, and that it will repair or replace a defective battery at its expense during the warranty. Only if you insist on a refund does proration apply: a full refund within 12 months of delivery, and after that a monthly deduction of <i>purchase price ÷ total warranty months</i>. On a $300 battery with a 60-month warranty that is <b>$5 for each month counted</b>. The policy doesn't say whether the first 12 months count toward the deduction, so ask before you choose a refund over a replacement.</li></ul>",
                "<p>The takeaway: in years two to five, a replacement is usually worth more to you than a refund, and a battery that fails in year four can cost you most of a new one. That is a fair reason to pay a little more per watt-hour for a longer term, and a reason to keep the receipt you will need to start the clock.</p>",
            ]),
            ("What voids the claim: the exclusions in the fine print", [
                "<p>Every maker excludes misuse, modification and opening the case. The ones that catch ordinary owners are more specific:</p>",
                "<ul><li><b>Not charging it soon enough, or often enough (LiTime).</b> LiTime's warranty doesn't cover the cells unless the battery is fully charged within seven days of purchase and at least once every 3 months. A battery left in a garage all winter with no charge falls outside it.</li>"
                "<li><b>Starting and jack loads (LiTime).</b> LiTime lists \"using non-starting batteries for starting purposes\" as a voiding condition, and told one RV owner its batteries \"really aren't suitable for jacks\" (below).</li>"
                "<li><b>Mixed banks, loose terminals and no fuse (Eco-Worthy).</b> Eco-Worthy's page voids the warranty for a bank of mixed makes or models, terminals not torqued to spec, charger settings outside the manual, no breaker or fuse against inrush current, a battery \"left unattended for extended periods of time after depletion\", and refusing a firmware update or data log it asks for.</li>"
                "<li><b>Anything outside the manual (Renogy).</b> Renogy's document excludes any failure resulting from installation, operation, maintenance or storage that doesn't follow its manuals, plus \"exposure to extreme hot or cold temperatures\". It doesn't pay for removal, installation or your time.</li>"
                "<li><b>Where and from whom you bought it (LiTime, BLUETTI, Eco-Worthy).</b> LiTime's warranty applies only to purchases from its own site or official Amazon store, BLUETTI excludes unauthorized resellers and gifts, and Eco-Worthy may refuse service for batteries outside the continental US.</li></ul>",
                "<p>Several of these overlap with good practice anyway: fuse every battery (the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers sizing), don't mix models in a bank (see <a href=\"/add-different-capacity-lifepo4-battery/\">adding a different battery to a bank</a>), and don't store a pack empty (the <a href=\"/lifepo4-storage-voltage/\">storage voltage guide</a> has each maker's routine).</p>",
            ]),
            ("What owners ran into when they claimed", [
                "<p><b>A prorated offer for a 4-month-old battery (iRV2, December 2024).</b> An RV owner bought a LiTime 280Ah battery in August, stored it in his basement from October and found it reading 2.46V in December. During the claim, LiTime asked for a power audit that included his tongue jack, then replied: <i>\"ours really aren't suitable for jacks, the craking current that is generated when the jacks are working is something that our batteries can't handle, and it will damage the battery.\"</i> He wrote that LiTime offered a prorated credit, that he pushed for full credit and returned the battery, and that the restriction is hard to find: <i>\"In order to find that you have to realy dig into warranty etc.\"</i></p>",
                "<p><b>No reply, then a chargeback (DIY Solar Power Forum, March 2025).</b> A buyer whose new LiTime 200Ah arrived at 5 to 6V and swelled on the charger wrote: <i>\"I sent several emails to LiTime and they are refusing to respond to my messages. I've been forced to resort to a credit card chargeback.\"</i> In the same thread, another owner described the opposite result: <i>\"LiTime did a swap of a battery for me, all on their dime ... they agreed a BMS was bad (from the pics of wild multimeter voltages), and sent me the UPS label.\"</i> The difference in the second case was photos of meter readings that showed the fault.</p>",
                "<p><b>A stalled ticket, then a full refund (Winnie Owners, August 2024).</b> A Renogy 200Ah owner whose battery failed after about two years opened a support ticket that stalled: <i>\"After a number of attempts to get a response from Renogy I filed a negative review at the BBB. Within a week I started getting support from Renogy.\"</i> Renogy sent a FedEx pickup label, confirmed the battery was dead, and refunded it in full because the model was discontinued, at the end of what he called a 45-day process.</p>",
                "<p><b>Persistence works with smaller brands too.</b> A Weize owner on the DIY Solar Power Forum (July 2024) had two batteries replaced and then a third, each after \"a series of emails back and forth\" with technical support. The pattern across all four threads: claims that moved had readings, photos and dates; claims that stalled had only a description.</p>",
            ]),
            ("What to keep from day one", [
                "<ul><li><b>The receipt or order confirmation</b>, from the maker's store or an authorized seller. Every maker above asks for it, and LiTime, BLUETTI and Eco-Worthy limit cover to the first buyer.</li>"
                "<li><b>The serial number</b>, photographed on the case before it goes into a tight battery box. LiTime asks for it with every claim.</li>"
                "<li><b>A first-charge record.</b> A phone photo of the charger or Bluetooth app showing a full charge in the first week covers LiTime's seven-day rule.</li>"
                "<li><b>Your charger settings and fuse size</b>, written down. Eco-Worthy and Renogy both void claims for charging outside the manual or missing protection.</li>"
                "<li><b>The box, for the first 30 days.</b> LiTime and SunGoldPower both recommend keeping the original packaging for returns in that window.</li>"
                "<li><b>Registration</b>, where the maker offers it (Renogy and BLUETTI do). It doesn't replace the receipt, but it puts the purchase on record.</li></ul>",
            ]),
            ("Before you file: rule out a sleeping BMS", [
                "<p>Many \"dead\" batteries are in low-voltage protection, not broken. A pack that reads 0V or near it after sitting may only need waking, and the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a> has the steps in the order makers recommend. A battery that stops charging around 14V may have drifted cells, which the <a href=\"/lifepo4-cell-imbalance/\">cell imbalance guide</a> covers. If those don't fix it, file the claim with what both guides tell you to record: the rested voltage, what you tried, for how long, and photos of the meter or app.</p>",
            ]),
            ("If the maker stops answering", [
                "<ol><li><b>Put it in writing.</b> Email or the maker's ticket form, with order number, serial number, readings and photos, keeps a dated record that a phone call doesn't.</li>"
                "<li><b>Escalate where you bought it.</b> If you bought through Amazon, the seller's store there is another route; one forum owner wrote that buying through Amazon \"would have been\" the better choice.</li>"
                "<li><b>A public complaint.</b> The Renogy owner above got a response within a week of a Better Business Bureau review.</li>"
                "<li><b>A chargeback, last.</b> If you paid by credit card, a dispute with your card issuer is the final step. Card issuers set their own deadlines, so check yours early rather than after weeks of waiting on support.</li></ol>",
                "<p>The cheapest protection is choosing well at the start: the <a href=\"/are-cheap-lifepo4-batteries-safe/\">cheap LiFePO4 safety check</a> puts \"a maker you can name and reach\" first, and buying from the maker's own store, as every row in the table below does, keeps the warranty valid. Brand-by-brand comparisons are on the <a href=\"/litime-alternatives/\">LiTime alternatives</a> and <a href=\"/renogy-alternatives/\">Renogy alternatives</a> pages.</p>",
                _WARRANTY_SRC,
            ]),
        ],
        "faqs": [
            ("Is a LiFePO4 battery warranty really 5 years?",
             "Often only in part. LiTime and Renogy cover the first 12 months in full and prorate after that, Redodo describes its 5 years as pro-rate, and Eco-Worthy's warranty page lists 3 years for LFP batteries. A replacement in year four can cost you most of the price of a new battery under a prorated term."),
            ("How does a prorated battery warranty work?",
             "You pay part of the replacement, or get part of a refund, based on how much of the warranty is left. Renogy's formula is original price × (1 - remaining months ÷ total months) after the first 12 months: a $300 battery failing in month 36 of 60 costs $180 to replace. LiTime deducts purchase price ÷ warranty months per month from a refund after 12 months."),
            ("Who pays shipping on a LiFePO4 battery warranty claim?",
             "It depends on the maker. Renogy pays shipping on a valid claim, and Redodo provides a prepaid label inside the lower 48 states. If a claim is judged invalid, Renogy and Eco-Worthy say you pay all costs, including transport."),
            ("What voids a LiFePO4 battery warranty?",
             "Common exclusions: opening or modifying the case, charging or storing outside the manual, mixing makes or models in one bank, no fuse or breaker, starting or jack loads on a deep-cycle battery, extreme temperatures, and buying from an unauthorized seller. LiTime also requires a full charge within seven days of purchase and at least every 3 months."),
            ("What do I need to make a battery warranty claim?",
             "Proof of purchase from the first buyer, the order number and serial number, photos or video of the fault, and a description of what you tried. Readings such as the rested voltage and charger settings help a claim move faster."),
        ],
        "related": ["lifepo4-battery-wont-charge-bms", "are-cheap-lifepo4-batteries-safe", "cheapest-12v-lifepo4-battery",
                    "litime-alternatives", "renogy-alternatives", "lifepo4-storage-voltage"],
    },
]

# Wake-up guide (content worker lane B, 2026-12-17). Every number below is a
# maker's published figure or a dated owner report in _WAKE_SRC.
_WAKE_SRC = ("<p class='note'>Sources, checked December 17, 2026: Battle Born Batteries, "
             "<a href=\"https://battlebornbatteries.com/blogs/articles/low-voltage-disconnect\" rel=\"nofollow noopener\">All About Low-Voltage Disconnect</a> (May 3, 2024); "
             "Renogy, <a href=\"https://www.renogy.com/learning-center/solar-battery-troubleshoot-maintain/libattery-not-charging\" rel=\"nofollow noopener\">How to troubleshoot a lithium battery that is not charging</a> "
             "and <a href=\"https://www.renogy.com/blogs/buyers-guide/how-to-wake-up-a-lithium-battery\" rel=\"nofollow noopener\">How to wake up a lithium battery safely</a> (November 26, 2025); "
             "LiTime, <a href=\"https://www.lithiumion-batteries.com/uploads/files/16860/LiTime12.8V100AhGroup27SmartBattery-UserManual.pdf\" rel=\"nofollow noopener\">12.8V 100Ah Group 27 Smart user manual</a>. "
             "Owner reports: Forest River Forums, <a href=\"https://www.forestriverforums.com/threads/wattcycle-lifepo4-shows-100-but-no-terminal-voltage.2193277/\" rel=\"nofollow noopener\">Wattcycle LiFePO4 shows 100% but no terminal voltage</a> (April 8 to May 5, 2026); "
             "Sportsmobile Forum, <a href=\"https://www.sportsmobileforum.com/threads/jumpin-lipo4-house-battery.1448617/\" rel=\"nofollow noopener\">Jumpin LiPO4 house battery</a> (October 1, 2025); "
             "DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/brand-new-litime-230ah-shows-charge-of-0-01-wont-charge.104901/\" rel=\"nofollow noopener\">Brand new LiTime 230Ah shows 0.01, won't charge</a> (May 14 to 19, 2025), "
             "<a href=\"https://diysolarforum.com/threads/lifepo4-battery-wake-up.104092/\" rel=\"nofollow noopener\">LiFePO4 battery wake-up</a> (April 29, 2025) and "
             "<a href=\"https://diysolarforum.com/threads/lifepo4-wont-charge.88758/\" rel=\"nofollow noopener\">LiFePO4 won't charge</a> (August 9, 2024); "
             "iRV2, <a href=\"https://www.irv2.com/threads/how-to-revive-sleeping-lithium-house-batteries-after-deep-discharge.2184871/\" rel=\"nofollow noopener\">How to revive sleeping lithium house batteries</a> (January 30, 2026). "
             "VW T6 Forum, <a href=\"https://www.t6forum.com/threads/charging-up-a-lifepo4-battery-from-a-state-of-deep-discharge.64108/\" rel=\"nofollow noopener\">Charging up a LiFePO4 battery from deep discharge</a> (January 11, 2026, quoting the Victron Blue Smart IP22 manual). "
             "Quotes are as posted. This page is general information, not your maker's instructions: follow your battery's manual where it differs.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-battery-wont-charge-bms",
        "updated": "2026-12-17",
        "title": "LiFePO4 Battery Won't Charge or Reads 0V? How to Wake It From BMS Protection",
        "desc": "Why a flat 12V LiFePO4 battery reads 0V and your charger refuses it, how makers say to wake the BMS (with their voltages), the order to try them in, and the signs the battery is really dead.",
        "h1": "LiFePO4 Battery Won't Charge After Going Flat: How to Wake the BMS",
        "blurb": "The 0V reading, why smart chargers and alternators ignore a sleeping pack, the makers' wake-up steps in safe order, and when to call it a warranty claim.",
        "lede": "<b>Short answer: it is usually asleep, not dead.</b> When a 12V LiFePO4 battery runs down to about <b>10V</b>, its BMS disconnects the cells to protect them (Battle Born and Renogy both publish 10V). The terminals can then read <b>0V or close to it</b>, and most smart chargers, RV converters and DC-DC chargers see that as a shorted or missing battery and never start. The fix is to give the BMS a few seconds to minutes of charge voltage from something that does not check first: a charger with a lithium <b>0V or activation</b> mode, a bench power supply, or another 12V battery. Do it soon: Battle Born says to wake a pack <b>within five days</b> of the shutdown. Owners describe the moment the same way. One RV owner wrote in April 2026: <i>\"it was as if someone had stolen the battery\"</i>, and <i>\"it's so low that my chargers don't even recognize that a battery is connected.\"</i>",
        "filter": None,
        "sections": [
            ("Asleep or dead? What the reading means", [
                "<p>Measure the battery with a multimeter at its own posts, with every wire removed. Then match what you see:</p>",
                "<table><thead><tr><th>What you see</th><th>Most likely cause</th><th>Where to start</th></tr></thead><tbody>"
                "<tr><td>0V to a few volts, battery was run flat or sat for weeks</td><td>Low-voltage (undervoltage) protection: the BMS has opened</td><td>Wake it, below</td></tr>"
                "<tr><td>About 0V on a brand-new battery straight from the box</td><td>Some Bluetooth packs ship switched off and need activating first (LiTime support said this of a 230Ah unit in May 2025)</td><td>Wake it, below</td></tr>"
                "<tr><td>Voltage looks normal but nothing charges, and it is near freezing</td><td>Low-temperature charge protection, not a flat battery</td><td>Warm it above about 41°F (Renogy's figure); see the <a href=\"/lifepo4-cold-weather-charging/\">cold-weather guide</a></td></tr>"
                "<tr><td>App says 100%, terminals read 0V</td><td>The BMS tripped on something else (high voltage, current or temperature) and shows a protection flag</td><td>Read the flag in the app; clear the cause first</td></tr>"
                "<tr><td>Under 10V, wakes, then drops again in minutes</td><td>A weak or unbalanced cell, or a fault</td><td>Warranty claim, see the last section</td></tr>"
                "</tbody></table>",
                "<p>A rested 12V LiFePO4 reads about 10.0V at empty and 12.0V at 10% on Renogy's chart, as the <a href=\"/12v-lifepo4-voltage-chart/\">12V voltage chart</a> shows. Anything far below 10V at the posts is the BMS hiding the cells, not the cells themselves.</p>",
            ]),
            ("Why your charger, converter or alternator won't start", [
                "<p>A smart charger tests the battery before it sends current. A pack in protection shows it nothing, so the charger waits forever. One owner on the same Forest River thread put it plainly: <i>\"Many 'smart charges' will not apply 14 volts until it sees the battery voltage so it they will not wake up the BMS. A dumb charger will likely do better.\"</i> A Sportsmobile Forum member explained the van version in October 2025: built-in chargers and alternators <i>\"see the Li battery sub 10volts as a shorted / bad battery since the BMS has gone into protect. They will not charge what they see as a 'dead' battery.\"</i></p>",
                "<p>That is also why a rig can look completely dead after a tripped shore-power breaker: the inverter faults, the DC-DC charger never engages, and the solar controller has nothing to regulate against. Nothing is broken. The house battery just needs a nudge.</p>",
            ]),
            ("How to wake it, in the order makers recommend", [
                "<ol>"
                "<li><b>Disconnect everything and wait.</b> Take every load, charger and parallel battery off the pack. LiTime's manual says to leave it 30 minutes, after which many packs recover to above 10V on their own; Battle Born says the same 30 minutes before you measure. In a parallel bank, wake and charge each battery alone.</li>"
                "<li><b>Use a charger with a lithium activation or 0V mode.</b> This is every maker's first choice. Renogy says to charge with a lithium activation charger until the battery reaches 12.4V, at above 41°F. Victron's Blue Smart IP22 is sold with a fully discharged battery recovery function; several budget lithium chargers advertise the same feature. Stay with it until the voltage climbs, which can take minutes: one forum member needed nearly 3 minutes at 10A from a bench supply before his pack woke and reported its true voltage.</li>"
                "<li><b>Or a regulated bench power supply.</b> Renogy's wake-up guide sets it near the pack's nominal voltage (about 12 to 13V for a 12V battery) with current limited to 0.1 to 0.5A, then switches to a normal lithium charger once the BMS reconnects.</li>"
                "<li><b>Or another 12V battery, briefly.</b> Battle Born's own procedure for a pack below 11.5V is to connect it to a car like a jump start and let the car idle for 15 minutes, then charge it alone with a lithium charger. Owners do the same with jumper cables: the DIY Solar Forum owner with a 0.01V battery fresh from the box reported <i>\"Jump started with truck, that did the trick\"</i>, and a van owner had his house bank running on solar after <i>\"less than a minute\"</i> off the starter battery. Renogy calls lithium-to-lithium jumping a last resort, because a full battery dumping into an empty one can push heavy current: keep it short and watch for heat.</li>"
                "<li><b>Check the app.</b> On a Bluetooth battery, the app may show the protection flag or offer a switch. In May 2026 a Wattcycle owner was told by the maker to press the discharge button in the app, which brought a 314Ah pack back.</li>"
                "</ol>",
                "<p>Once it wakes, charge it fully on a proper LiFePO4 profile before you reconnect it to the system. The <a href=\"/lifepo4-battery-charger/\">LiFePO4 charger guide</a> covers the settings, and the <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a> lists each maker's voltages.</p>",
            ]),
            ("What not to do", [
                "<ul>"
                "<li><b>Don't leave it flat.</b> Battle Born warns that a pack left at 0% too long can be damaged and lose its warranty, hence the five-day window. A battery that self-discharged over a winter in storage is the classic case.</li>"
                "<li><b>Don't use desulfation or equalize modes</b> on a lead-acid charger to force it. A plain lead-acid charger without those modes is what several owners used to wake a pack; take it off once the battery is awake.</li>"
                "<li><b>Don't charge it below freezing.</b> A wake-up is still a charge. If the battery is cold, warm it first.</li>"
                "<li><b>Be careful with over-voltage tricks.</b> Some owners and one RV maker's support line have used an 18-20V cordless drill battery for a second to wake a pack (iRV2, January 2026). That is above the 14.6V a 12V LiFePO4 is built to see, so use it only if your battery maker approves it, and never hold it on.</li>"
                "</ul>",
            ]),
            ("When it is really dead", [
                "<p>Not every pack comes back. In an April 2025 DIY Solar Forum thread, a boat owner woke one of two LiTime 100Ah batteries in a minute on a 13.2V float charger; the other refused every charger he tried, and he took it to the maker. Signs it is time for a warranty claim, per Renogy's guidance and those threads:</p>",
                "<ul><li>The voltage stays at zero after a proper activation attempt.</li>"
                "<li>It wakes, then falls back into protection within minutes under a small load.</li>"
                "<li>The case is swollen, smells, or gets warm at rest. Disconnect it and stop.</li>"
                "<li>Inside a DIY pack, one cell sits far below the others even after <a href=\"/lifepo4-cell-imbalance/\">balancing</a>.</li></ul>",
                "<p>Before you call, write down the rested voltage, what you tried and for how long. Battle Born's procedure ends with a call to tech support if the pack is still under 11.5V after the car-jump step, and makers move faster with numbers in hand. What each brand's warranty covers, and the proof it asks for, is in the <a href=\"/lifepo4-battery-warranty/\">LiFePO4 battery warranty guide</a>. If the same battery keeps going into protection, the bank is too small for the load: the <a href=\"/battery-runtime-calculator/\">runtime calculator</a> sizes it, and the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers adding a second battery safely.</p>",
                _WAKE_SRC,
            ]),
        ],
        "faqs": [
            ("Why does my LiFePO4 battery read 0 volts?",
             "Its BMS has disconnected the cells, usually after the battery ran down to about 10V (Battle Born and Renogy both publish that cutoff). The cells still hold some charge behind the BMS, so the battery is usually asleep, not dead."),
            ("How do I wake up a LiFePO4 battery in BMS protection?",
             "Disconnect everything and wait about 30 minutes. Then use a charger with a lithium activation or 0V mode, a current-limited bench supply, or briefly another 12V battery. Battle Born's own method for a 12V pack below 11.5V is to jump it from a car idling for 15 minutes, then charge it alone with a lithium charger."),
            ("Why won't my smart charger charge my lithium battery?",
             "A smart charger checks for a battery before sending current, and a pack in low-voltage protection shows it almost nothing, so it never starts. A charger with a 0V or activation function, or a plain charger without that check, will wake it."),
            ("Can I jump a LiFePO4 battery with my truck?",
             "Battle Born's published procedure does exactly that for a pack under 11.5V: connect it like a jump start and let the vehicle idle for 15 minutes. Renogy treats lithium-to-lithium jumping as a last resort because of the current a full battery can push, so keep any jump short and watch for heat."),
            ("How long can a LiFePO4 battery sit in BMS shutdown?",
             "Battle Born says to wake it within five days, and warns that leaving a battery at 0% too long can damage it and void the warranty. Wake it and recharge it as soon as you find it."),
        ],
        "related": ["lifepo4-battery-charger", "lifepo4-cold-weather-charging", "12v-lifepo4-voltage-chart"],
    },
]

# Cell-imbalance guide (content worker lane B, 2026-12-17). Every threshold
# below is a maker's published figure or a dated owner report in _BAL_SRC.
_BAL_SRC = ("<p class='note'>Sources, checked December 17, 2026: Battle Born Batteries, "
            "<a href=\"https://battlebornbatteries.com/cdn/shop/files/BB10012_BB1002H_Manual.pdf\" rel=\"nofollow noopener\">BB10012 100Ah 12V manual</a> (revision 038, August 12, 2026); "
            "Victron Energy, <a href=\"https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/appendix.html\" rel=\"nofollow noopener\">Lithium Battery Smart manual: cell balancing</a> and "
            "<a href=\"https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/troubleshooting---support.html\" rel=\"nofollow noopener\">troubleshooting</a>; "
            "SOK Battery, <a href=\"https://support.sokbattery.com/bluetooth-bms-cell-balancing/\" rel=\"nofollow noopener\">Bluetooth BMS cell balancing</a> (April 30, 2023); "
            "Renogy, <a href=\"https://www.renogy.com/cdn/shop/files/12.8V_100Ah_TM_Battery_UM.pdf\" rel=\"nofollow noopener\">12.8V 100Ah trolling battery user manual</a> (April 21, 2025). "
            "Owner reports: DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/new-12v-battery-victron-charger-how-to-balance-cells.96234/\" rel=\"nofollow noopener\">New 12v battery, Victron charger: how to balance cells</a> (December 16, 2024), "
            "<a href=\"https://diysolarforum.com/threads/top-balancing-a-cheap-battery.110085/\" rel=\"nofollow noopener\">Top balancing a cheap battery</a> (August 6 to 7, 2025), "
            "<a href=\"https://diysolarforum.com/threads/300a-12-8v-ew-issue.119227/\" rel=\"nofollow noopener\">300A 12.8V EW issue</a> (January 5, 2026) and "
            "<a href=\"https://diysolarforum.com/threads/epoch-12v-460ah-ip67-after-two-months-balancing-oof.94562/page-4\" rel=\"nofollow noopener\">Epoch 12V/460Ah after two months. Balancing: Oof!</a> (thread from November 2024, maker reply quoted February 5, 2025); "
            "Wander The West, <a href=\"https://www.wanderthewest.com/threads/bms-disconnecting-lifepo4-charger-at-14-0-volts.26108/\" rel=\"nofollow noopener\">BMS disconnecting LiFePO4 charger at 14.0 volts</a> (July 20, 2024); "
            "iRV2, <a href=\"https://www.irv2.com/threads/lifepo4-battery-and-towing.2086795/page-2\" rel=\"nofollow noopener\">LiFePO4 battery and towing</a> (July 2025). "
            "Quotes are as posted. This page is general information, not your maker's instructions: follow your battery's manual where it differs.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-cell-imbalance",
        "updated": "2026-12-17",
        "title": "LiFePO4 Cell Imbalance: Why the BMS Stops Charging Early and How to Balance It",
        "desc": "One cell runs ahead and the BMS cuts off charging at 13.8 to 14.2V? What cell imbalance is, the voltage each maker's BMS balances at, a step-by-step fix, and how to tell imbalance from a bad cell.",
        "h1": "LiFePO4 Cell Imbalance: Why Your BMS Stops Charging Early (and the Fix)",
        "blurb": "Why one cell races ahead near full, the balancing voltages Battle Born, Victron, SOK and Renogy publish, a hold-it-at-the-top procedure, and the test that separates slow balancing from a defective cell.",
        "lede": "<b>Short answer: one cell is fuller than the other three, so it reaches the top first and the BMS stops the whole battery to protect it.</b> That is why a 12V LiFePO4 can quit charging at 13.8 to 14.2V while its app shows one cell at 3.6V and the rest near 3.45V. The fix is almost always time at the top of charge: most drop-in batteries only balance during absorption, above about <b>14.2V</b> (Battle Born) or with a cell above <b>3.4V</b> (Renogy, SOK), and they balance slowly. Hold the charger in absorption, let the BMS trip and reset, repeat, and the gap closes over hours or days. Owners describe the symptom the same way. A boat owner wrote in December 2024: <i>\"One battery jumps ahead of the other ones and trips the BMS.\"</i> A new Eco-Worthy owner wrote in January 2026: <i>\"one specific cell ends up higher than the other three by at least .1V\"</i>, and the battery <i>\"stops charging at 13.98V\"</i>.",
        "filter": None,
        "sections": [
            ("Why one cell runs ahead only near full", [
                "<p>A 12V LiFePO4 is four cells in series. Through most of the charge every cell sits near 3.3V, and a small difference in charge barely shows. Near full the voltage curve turns sharply upward, so the fullest cell shoots to 3.6V while the others are still at 3.4 to 3.5V. SOK's support article puts numbers on it: a pack <b>0.1% out of balance</b> can show a <b>0.1V</b> cell difference at 3.65V, but only about <b>0.001V</b> at 3.3V. The same imbalance looks tiny in the middle and huge at the top.</p>",
                "<p>That is also why the cells seem to fix themselves the moment you add a load. They have not balanced. They have just left the steep part of the curve. An iRV2 member put the target this way in July 2025: <i>\"you should be looking for 0.004V as a max difference for a balance battery\"</i>, adding that a 27mV spread <i>\"only represents a 2 or 3% loss in capacity so you may never notice it.\"</i></p>",
            ]),
            ("When each maker's BMS actually balances", [
                "<p>Balancing has conditions. If your charger never meets them, the BMS never balances, however long the battery sits on it.</p>",
                "<table><thead><tr><th>Maker</th><th>Balancing starts when</th><th>What they say about speed and time</th></tr></thead><tbody>"
                "<tr><td>Battle Born (BB10012)</td><td>Pack voltage above about 14.2V; listed balancing range 14.2 to 14.6V</td><td>Passive, at the top of each charge. Absorption 30 minutes per 100Ah battery in the bank</td></tr>"
                "<tr><td>Victron Lithium Smart 12.8V</td><td>Passive at 3.50V per cell, during absorption only (active balancing also runs on badly unbalanced packs)</td><td>1.8A balancing current. 2 hours of absorption recommended; a 200Ah pack with one cell 50% low needs at least 55 hours</td></tr>"
                "<tr><td>SOK (later BMS versions)</td><td>A cell above 3.4V, at least 25mV difference (10mV once a cell is above 3.6V), and at least 1A of charge current</td><td>About 12 to 22 hours to fix a 1% imbalance on a 100Ah pack, depending on BMS version</td></tr>"
                "<tr><td>Renogy 12.8V 100Ah (trolling, Bluetooth)</td><td>A cell reaches 3.4V and the spread exceeds the set difference; charging only</td><td>Resistor (bypass) balancing in pulses. Renogy says float keeps balancing without harm</td></tr>"
                "</tbody></table>",
                "<p>Two things follow. First, a charger set to 13.8 or 13.9V, or one that drops to float after a few minutes, may never give a drop-in battery its balancing window. Second, Victron states plainly that <b>a higher charge voltage will not speed balancing up</b>: the limit is the balancing current, so the cure is more hours at the top, not more volts. The <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a> lists each maker's absorption and float settings.</p>",
            ]),
            ("How to balance it, step by step", [
                "<ol>"
                "<li><b>Charge the battery alone.</b> Take it out of any parallel bank and disconnect loads, so you can read its cells in the app and nothing else drains it.</li>"
                "<li><b>Set absorption inside your maker's balancing range and make it long.</b> 14.2 to 14.4V suits most 12V packs (use 14.4V or the top of your maker's range if it balances only above 14.2V). Set absorption to several hours, or use a power-supply or fixed-voltage mode if your charger has one. Keep the charge current above about 1A: SOK's BMS stops balancing below that, and a DIY Solar Forum owner found <i>\"Any lower and the BMS wouldn't register it as charging, which disabled the cell balancing.\"</i></li>"
                "<li><b>Let the BMS trip, then reset it.</b> When the high cell hits the limit the BMS will cut off charging. That is the protection working. Victron's troubleshooting page says it can look like nothing is happening for a long time while the BMS switches the charger on and off, and calls that normal. Some packs only clear the stop after a small discharge: draw a few amp-hours, then charge again.</li>"
                "<li><b>Repeat until the spread closes.</b> Expect hours to days. An Epoch 460Ah owner logged about 100 hours; a Wander The West member's battery, which tripped at 14.0V, was reaching 14.2V a day later and an SOK owner on the same thread said his took two days at 14.4V. Victron's own example of a badly imbalanced 200Ah pack needs 27 charger restarts.</li>"
                "<li><b>Then go back to normal settings.</b> Once all four cells sit within about 10mV of each other at full (Victron balances to 0.01V), return to your maker's everyday profile, and give the battery a long absorption now and then: Victron recommends at least 2 hours a month for lightly cycled systems and 4 to 8 hours a month for daily cycling.</li>"
                "</ol>",
                "<p>If a new battery trips at your normal setting, the maker may tell you to aim lower first. Epoch's support reply, quoted on DIY Solar Forum in February 2025, was to set absorption to <b>14V</b> for the first few cycles, then 14.1V, with float at 13.5V. One owner of those batteries posted a 16-step version that starts at 13.95V with a 4-hour absorption and raises the voltage 0.05 to 0.1V each time the alarms stop.</p>",
            ]),
            ("Imbalance or a bad cell? The test", [
                "<p>Slow balancing and a defective cell look alike for a day. They separate when the battery rests:</p>",
                "<table><thead><tr><th>What you see</th><th>Most likely</th><th>What to do</th></tr></thead><tbody>"
                "<tr><td>One cell high only above about 3.45V; cells match again under load</td><td>Ordinary imbalance</td><td>Balance it, above</td></tr>"
                "<tr><td>The spread shrinks a little each charge</td><td>Balancing is working, slowly</td><td>Keep going; check again in a week</td></tr>"
                "<tr><td>Cells match after charging, but one cell falls 0.1 to 0.2V below the others within a day of rest</td><td>Victron calls this a defective cell that rebalancing cannot fix</td><td>Warranty claim</td></tr>"
                "<tr><td>App shows no balancing ever, even with a cell above 3.4V and current flowing</td><td>BMS setting or firmware (one Eco-Worthy owner found an app note that 0.3V of imbalance is treated as normal)</td><td>Contact the maker with screenshots</td></tr>"
                "<tr><td>Spread grows every cycle, or the battery gets warm or swells</td><td>Fault</td><td>Disconnect it and stop</td></tr>"
                "</tbody></table>",
                "<p>Write down the cell voltages at the moment the BMS trips and after a day of rest before you call: makers move faster with numbers. If the battery has also gone fully flat at some point, the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a> covers what that does to a pack.</p>",
            ]),
            ("Cells inside one battery vs batteries in a bank", [
                "<p>Each battery's BMS balances only its own four cells. Nothing balances one battery against the next. In a parallel or series bank, batteries drift apart at the pack level too, and the fix is different: charge each battery alone to full now and then and match them before you reconnect them. The <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a> covers bank drift, and the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fusing guide</a> covers wiring a bank safely.</p>",
                "<p>A battery that arrives badly out of balance is also a buying signal. Several of the owners above bought budget packs, and one wrote of a cheap 100Ah: <i>\"Is this likely caused by a cell imbalance that can be corrected or just a permanently bad out of balance cell?\"</i> His balanced out within days. The <a href=\"/are-cheap-lifepo4-batteries-safe/\">cheap battery buyer check</a> lists what to look for before you order.</p>",
                _BAL_SRC,
            ]),
        ],
        "faqs": [
            ("Why does my LiFePO4 battery stop charging at 14V?",
             "Usually one cell is fuller than the others. Near full it reaches the BMS's cell limit (about 3.6 to 3.65V) first, and the BMS stops charging the whole battery while the pack still reads 13.8 to 14.2V. Balancing the cells fixes it."),
            ("How do I balance the cells in a 12V LiFePO4 battery?",
             "Charge it alone and hold it in absorption inside your maker's balancing range (Battle Born lists 14.2 to 14.6V) for hours, with at least about 1A of current. Let the BMS trip and reset, and repeat until all four cells sit within about 10mV at full. It can take hours to days."),
            ("Will a higher charge voltage balance the cells faster?",
             "No. Victron states that balancing speed is set by the BMS's balancing current, not the charge voltage, so more voltage only trips the BMS sooner. Time in absorption is what works."),
            ("How much cell voltage difference is normal?",
             "In the middle of the charge almost none, because LiFePO4 voltage is flat there. Near full, Victron says all cells should be equal and between 3.50 and 3.60V during absorption. Forum owners aim for 5 to 10mV; SOK's BMS starts balancing at a 25mV difference."),
            ("Is my battery defective if the cells are unbalanced?",
             "Not usually. New batteries often arrive out of balance and settle over several charges. It points to a bad cell when the cells match after charging but one drops 0.1 to 0.2V below the others after a day of rest, which Victron says rebalancing cannot fix."),
        ],
        "related": ["12v-lifepo4-charging-guide", "lifepo4-battery-wont-charge-bms", "12v-lifepo4-series-parallel-guide"],
    },
]

# Starlink Mini on 12V guide (content worker lane B, 2026-12-17). Specs come
# from Starlink's own spec sheet and help pages; owner figures are dated forum
# posts listed in _SLM_SRC. Runtime math uses the runtime-matrix method.
_SLM_SRC = ("<p class='note'>Sources, checked December 17, 2026: Starlink, "
            "<a href=\"https://starlink.com/public-files/specification_sheet_mini.pdf\" rel=\"nofollow noopener\">Mini specifications</a> (average power 25 to 40W, input rating 12 to 48V 60W, USB PD 100W 20V/5A minimum, 15 m DC cable), "
            "<a href=\"https://starlink.com/support/article/2ac9f147-2938-d97b-5a39-bd1fc7f6fa10\" rel=\"nofollow noopener\">Mini Kit setup guide</a>, "
            "<a href=\"https://starlink.com/support/article/7c9fb509-e3c4-c6af-b2f5-ef95e645c046\" rel=\"nofollow noopener\">Mini USB-C cable</a> and "
            "<a href=\"https://starlink.com/support/article/8a0d11cd-ff87-83a0-5a42-fca892b14cff\" rel=\"nofollow noopener\">Mini Car Adapter</a> help articles. "
            "Owner reports: Forest River Forums, <a href=\"https://www.forestriverforums.com/threads/just-ordered-the-starlink-mini.385515/page-4\" rel=\"nofollow noopener\">Just ordered the Starlink Mini</a> (August 28 and September 1, 2024); "
            "iRV2, <a href=\"https://www.irv2.com/threads/starlink-mini-on-12-volt.2072168/\" rel=\"nofollow noopener\">Starlink Mini on 12 volt</a> (thread from October 26, 2024); "
            "Wander The West, <a href=\"https://www.wanderthewest.com/threads/anyone-move-to-the-starlink-mini-in-your-fwc.781600/\" rel=\"nofollow noopener\">Anyone move to the Starlink Mini in your FWC?</a> (March 23 to 27, 2025); "
            "MotorhomeFun, <a href=\"https://www.motorhomefun.co.uk/forum/threads/power-supply-for-a-starlink-mini-dish.319398/\" rel=\"nofollow noopener\">Power supply for a Starlink Mini dish</a> (thread from April 4, 2025); "
            "DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/outback-system-question.114921/\" rel=\"nofollow noopener\">Outback system question</a> (October 27, 2025). "
            "Quotes are as posted. Owner measurements are one person's setup, not a lab test; your Mini's app shows its own draw.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "starlink-mini-12v-battery",
        "updated": "2026-12-17",
        "title": "Starlink Mini on a 12V Battery: Why It Drops Out on the Long Cable (and the Fix)",
        "desc": "Starlink Mini keeps rebooting on 12V? The 15 m cable drops too much voltage at 12V. Three fixes in order (short heavy cable, 100W USB-C PD at 20V, 12-to-24V boost), plus overnight amp-hours for 100, 200 and 314Ah LiFePO4.",
        "h1": "Starlink Mini on a 12V Battery: Why It Drops Out, and How to Fix It",
        "blurb": "Why the Mini works on 12V with a short cable but not the 15 m one, the three fixes owners use, what it draws at 12V vs 20V, and how many amp-hours a night costs on a LiFePO4 battery.",
        "lede": "<b>Short answer: Starlink Mini does run on 12V, but not reliably through the 15 m (49 ft) cable in the box.</b> Starlink rates the Mini for <b>12 to 48V</b> at up to <b>60W</b>, and at 12V that power has to come through as current, so a long thin cable drops the voltage below what the Mini will hold. Starlink's own setup guide says it: <i>\"If you have issues while using a 12 V power supply or battery, reduce the cable length or use a thicker gauge cable.\"</i> The fixes, in order: a short heavy-gauge 12V cable, a 100W USB-C PD source at 20V, or a 12-to-24V boost converter that lets you keep the long cable. On a 12V LiFePO4 the Mini costs about <b>2 to 3Ah an hour</b>, so a 100Ah battery runs it close to two days on its own. One RV owner put the cable problem plainly in August 2024: <i>\"The mini works great on 12V with a shorter cable. So far, I have heard reports that 3m cables work great on 12V. I just know that the 15m cord does not work on 12V.\"</i>",
        "filter": None,
        "sections": [
            ("Why the Mini drops out on 12V and the long cable", [
                "<p>Power is volts times amps. The Mini's mains power supply feeds it at about 30V; a 12V battery has to deliver the same watts at less than half the voltage, so well over twice the current flows down the cable. Voltage lost in a wire rises with current and with length, and the Mini's 15 m cable is long. At the far end the Mini sees something well under 12V, especially while it starts up or melts snow and pulls toward its 60W rating. When the voltage sags too far it reboots, which owners see as the dish dropping offline over and over.</p>",
                "<p>The battery matters too. A lead-acid or AGM battery sags into the 11s under other loads, which leaves no room for cable loss. An iRV2 owner listed it as the worst of his options in October 2024: wiring straight to lead-acid means <i>\"if you put any other significant load on lead acid battery the voltage can easily dip into 11.x range which will ultimately cause starlink to shutdown/reset.\"</i> A LiFePO4 battery holds about 13.0 to 13.4V through most of its charge, which is why owners on lithium have far fewer drop-outs. It narrows the problem to the cable. It does not remove it.</p>",
                "<p>Owner experience splits on this. One iRV2 member wrote that Starlink support told him the Mini would not work on 12V, and he fixed it with a 12-to-24V converter on a short 14AWG lead. On a Wander The West thread in 2025 another owner wrote the opposite: <i>\"With the mini, you can run it from a 12v lithium battery without a converter. You just need to use a larger gauge wire. The factory cable was not meant to run from 12v.\"</i> Both fit the same rule: 12V works when the cable is short and heavy enough.</p>",
            ]),
            ("The three fixes, in order", [
                "<table><thead><tr><th>Fix</th><th>How it works</th><th>Keeps the 15 m cable?</th><th>Trade-off</th></tr></thead><tbody>"
                "<tr><td><b>1. Short, heavy 12V cable</b></td><td>A 12V plug or direct wiring to a 5.5 x 2.1mm barrel lead of about 3 m or less, in 14AWG or heavier. Less length and more copper means less voltage lost.</td><td>No: the dish has to sit near the battery or a 12V outlet</td><td>Cheapest. The Mini draws more at 12V than at 20V (see below), and you lose placement range</td></tr>"
                "<tr><td><b>2. 100W USB-C PD at 20V</b></td><td>Starlink's 5 m USB-C cable, or its Car Adapter, from a 100W (20V/5A) USB-C PD source such as a 12V PD charger or a power station's USB-C port.</td><td>No: the USB-C cable is 5 m (16.4 ft)</td><td>Starlink says the source must be 100W, 20V/5A; a 60W port will not do. The cable's 20V end gives headroom for voltage drop</td></tr>"
                "<tr><td><b>3. 12-to-24V boost converter</b></td><td>A DC-DC converter (owners name the Victron Orion-Tr 12/24) steps battery voltage up to about 24V before the cable, so the current, and the drop, roughly halve.</td><td>Yes</td><td>Costs a converter and about 10% conversion loss. The fix to choose if the dish has to sit away from the rig for a clear sky</td></tr>"
                "</tbody></table>",
                "<p>Owners who need the long run go up in voltage. One owner wrote in March 2025: <i>\"I installed a Victron 12v converter ... to boost 12v to 25-30 between the battery and Starlink. 12v alone might power Starlink with a shorter cable.\"</i> Another on the same thread noted that their 2025 Four Wheel Camper came from the factory with a Victron Orion-Tr 12/24-5 behind its Starlink Mini port. A UK motorhome owner runs his at 48V for the same reason: <i>\"I would be wary of running it off a 12V battery if you need to use a long cable.\"</i></p>",
                "<p>What to avoid: the Mini's AC power supply on an inverter works with the long cable, but an inverter left on all night has its own idle draw. A DIY Solar Forum cabin owner who ran Starlink through the inverter overnight in October 2025 wrote that it <i>\"basically brought the battery down to 30% and then shut off the inverter\"</i>. Starlink lists the Mini for DC input, so on a battery, DC is the better path.</p>",
            ]),
            ("What it draws: 12V vs 20V", [
                "<p>Starlink's spec sheet gives an average of <b>25 to 40W</b>. Owner readings sit at the low end of that. One Forest River owner put a Mini on a bench supply with a 3 m Starlink cable in September 2024 and logged:</p>",
                "<table><thead><tr><th>Input voltage</th><th>Idle</th><th>During a speed test</th></tr></thead><tbody>"
                "<tr><td>12.6V</td><td class='num'>18 to 20W</td><td class='num'>30 to 32W</td></tr>"
                "<tr><td>20V</td><td class='num'>15 to 16W</td><td class='num'>20 to 22W</td></tr>"
                "<tr><td>30V</td><td colspan='2'>No real change from 20V, per the same owner</td></tr>"
                "</tbody></table>",
                "<p>His conclusion was that <i>\"the ideal way to power the Mini is with a 20V USB C PD connection.\"</i> Another member replied that a bench test leaves out the USB-C charger's own loss, so the battery-side saving is smaller than the table suggests. A UK owner reported <i>\"20-30 watts, usually around 20-25 watts\"</i>, which they worked out as <i>\"approximately 2 Ah per hour\"</i>. Use 25W for light use and 40W for heavy use or snow melt, the same planning figures as this site's runtime pages.</p>",
            ]),
            ("How much battery overnight: 100Ah, 200Ah and 314Ah", [
                "<p>Same method as every runtime page here: 12.8V × Ah × 85% usable, less about 10% if a boost converter or USB-C PD charger sits in between, divided by average watts. At 12.8V, 25W is about 2Ah an hour and 40W about 3.1Ah an hour.</p>",
                "<table><thead><tr><th>Battery</th><th>Direct 12V, 25W</th><th>Direct 12V, 40W</th><th>Through a boost or PD charger, 25W</th><th>Runtime page</th></tr></thead><tbody>"
                "<tr><td>12V 100Ah (1,280Wh)</td><td class='num'>~44 hrs</td><td class='num'>~27 hrs</td><td class='num'>~39 hrs</td><td><a href=\"/12v-100ah-lifepo4-battery/#runtime\">100Ah worked</a></td></tr>"
                "<tr><td>12V 200Ah (2,560Wh)</td><td class='num'>~87 hrs</td><td class='num'>~54 hrs</td><td class='num'>~78 hrs</td><td><a href=\"/12v-200ah-lifepo4-battery/#runtime\">200Ah worked</a></td></tr>"
                "<tr><td>12V 314Ah (4,019Wh)</td><td class='num'>~137 hrs</td><td class='num'>~85 hrs</td><td class='num'>~123 hrs</td><td><a href=\"/12v-314ah-lifepo4-battery/#runtime\">314Ah worked</a></td></tr>"
                "</tbody></table>",
                "<p>A 12-hour night at 25W costs about <b>24Ah</b>; running it 24 hours costs about 47Ah at 25W and 75Ah at 40W. That is the Mini alone. In a real rig it shares the battery with a fridge, and a Wander The West owner's rule of thumb from March 2025 is that most campers already use around 45Ah a day before Starlink: <i>\"Add the mini and your typical 75AH AGM in a FWC hasn't got much of a chance. 200AH Lithium is a nice middle of the road power supply.\"</i> Switching the Mini off or to sleep overnight is the biggest single saving; size the rest in the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a> or the <a href=\"/battery-runtime-calculator/\">runtime calculator</a>.</p>",
            ]),
            ("Which fix fits your rig", [
                "<ul>"
                "<li><b>Dash or roof spot within a few metres of a 12V outlet, LiFePO4 house battery:</b> a short 14AWG 12V cable. Cheapest, and fine on lithium.</li>"
                "<li><b>You already have a 100W USB-C PD charger or a power station:</b> Starlink's USB-C cable. 20V at the dish, 5 m of reach.</li>"
                "<li><b>The dish has to go out on a pole or under a clear patch of sky away from the rig:</b> a 12-to-24V boost converter and the 15 m cable, or Starlink's 30 m cable at the higher voltage.</li>"
                "<li><b>Lead-acid or AGM house battery:</b> fix the battery first. The voltage sag under other loads is what pushes the Mini over the edge, and a <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah LiFePO4</a> holds its voltage far better. The <a href=\"/rv-batteries/\">RV battery guide</a> covers the swap.</li>"
                "</ul>",
                "<p>Whatever you choose, fuse the new 12V lead close to the battery, and if your rig's battery also goes flat in cold weather, the <a href=\"/lifepo4-cold-weather-charging/\">cold-weather charging guide</a> explains why the BMS stops charging below freezing.</p>",
                _SLM_SRC,
            ]),
        ],
        "faqs": [
            ("Can Starlink Mini run directly off a 12V battery?",
             "Yes. Starlink rates the Mini for 12 to 48V input at 60W. It works reliably on 12V with a short, heavy cable; the 15 m cable in the box often drops too much voltage at 12V, and Starlink's setup guide says to shorten the cable, use a thicker one, or supply a higher voltage."),
            ("Why does my Starlink Mini keep rebooting on 12V?",
             "Usually voltage drop. At 12V the Mini pulls more than twice the current it does from its 30V power supply, and over 15 m of cable the voltage at the dish sags below what it will hold, especially during startup or on a lead-acid battery that dips into the 11s."),
            ("How many amp-hours does Starlink Mini use overnight?",
             "About 2Ah an hour at 25W, so roughly 24Ah for a 12-hour night, and about 3.1Ah an hour at 40W. A 12V 100Ah LiFePO4 runs it about 44 hours on its own at 25W on this site's method."),
            ("Do I need a 12V to 24V converter for Starlink Mini?",
             "Only if you want to keep the long cable. A boost converter roughly halves the current, so the 15 m cable works. If the dish can sit within about 3 m of the battery, a heavy 12V cable or 100W USB-C PD is simpler."),
            ("What USB-C charger works with Starlink Mini?",
             "Starlink says its USB-C cable needs a 100W source that supplies 20V at 5A. A 60W or 65W USB-C port is not enough, and the USB-C cable only powers the Mini, not phones."),
        ],
        "related": ["how-long-will-12v-100ah-run-starlink-mini", "van-life-battery-sizing", "12v-200ah-lifepo4-battery"],
    },
]


# State-of-charge drift guide (content worker lane B, 2026-12-17). Sync rules
# and defaults are Victron's, SOK's, Renogy's and LiTime's own published text;
# owner reports are dated forum posts listed in _SOC_SRC.
_SOC_SRC = ("<p class='note'>Sources, checked December 17, 2026: Victron Energy, "
            "<a href=\"https://www.victronenergy.com/upload/documents/SmartShunt/9172-Manual_BMV_and_SmartShunt-pdf-en.pdf\" rel=\"nofollow noopener\">BMV and SmartShunt manual</a> (section 5.7 synchronising, section 7.2 battery settings) and "
            "<a href=\"https://www.victronenergy.com/media/pg/SmartShunt/en/configuration.html\" rel=\"nofollow noopener\">SmartShunt configuration</a> (lithium Peukert and charge efficiency); "
            "SOK, <a href=\"https://support.sokbattery.com/bluetooth-battery-how-to-calibrate-soc-and-actual-capacity-readings/\" rel=\"nofollow noopener\">How to calibrate SOC% and actual capacity readings</a>; "
            "Renogy, <a href=\"https://www.renogy.com/blogs/learn-center/bt-li-troubleshoot-soc-inaccuracy\" rel=\"nofollow noopener\">How to troubleshoot SOC inaccuracies in Bluetooth lithium batteries</a> (August 4, 2025); "
            "LiTime, <a href=\"https://www.litime.com/pages/faqs\" rel=\"nofollow noopener\">FAQ</a>. "
            "Owner reports: iRV2, <a href=\"https://www.irv2.com/threads/shunt-reading-wrong.2076193/\" rel=\"nofollow noopener\">Shunt reading wrong</a> (January 9, 2025) and "
            "<a href=\"https://www.irv2.com/threads/troubleshooting-inaccurate-soc-readings-on-victron-smart-shunt-with-alpha-pro-2-lifepo4.2182343/\" rel=\"nofollow noopener\">Inaccurate SOC readings on Victron Smart Shunt</a> (January 8, 2026); "
            "DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/victron-shunt-daly-bms-soc-drift.99012/\" rel=\"nofollow noopener\">Victron Shunt and Daly BMS SOC drift</a> (January 31, 2025) and "
            "<a href=\"https://diysolarforum.com/threads/difference-in-reading-between-bms-and-victron-battery-monitor.63647/\" rel=\"nofollow noopener\">Difference in reading between BMS and Victron battery monitor</a> (May 31, 2023); "
            "Forest River Forums, <a href=\"https://www.forestriverforums.com/threads/is-soc-reported-by-lfp-battery-apps-accurate.2204162/\" rel=\"nofollow noopener\">Is SOC reported by LFP battery apps accurate?</a> (June 26, 2026), "
            "<a href=\"https://www.forestriverforums.com/threads/trouble-with-victron-smartshunt-readings.375493/\" rel=\"nofollow noopener\">Trouble with Victron Smartshunt readings</a> (September 5, 2023) and "
            "<a href=\"https://www.forestriverforums.com/threads/troubleshooting-victron-smart-shunt-soc-readings-for-lithium-batteries.1108639/\" rel=\"nofollow noopener\">Victron Smart Shunt SOC readings for lithium batteries</a> (May 2025). "
            "Quotes are as posted. Settings menus change between app versions; your monitor's manual governs.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-state-of-charge-wrong",
        "updated": "2026-12-17",
        "title": "LiFePO4 Battery Percentage Wrong? Why the App and the Shunt Disagree (and the Fix)",
        "desc": "Your LiFePO4 app says 100% and the shunt says 84%, or the percentage drops off a cliff? Why state of charge drifts, the Victron sync settings that fix most of it, how to recalibrate a Bluetooth battery app, and which reading to trust.",
        "h1": "LiFePO4 Battery Percentage Wrong? Why the App and the Shunt Disagree",
        "blurb": "Why both a shunt and a battery's own app count amp-hours and still drift, the four wiring and settings mistakes behind big gaps, Victron's sync rules, SOK and Renogy recalibration steps, and which number to believe.",
        "lede": "<b>Short answer: a LiFePO4 percentage is a running count of amp-hours in and out, not a measurement, so it drifts until something resets it at a known full charge.</b> Voltage cannot do that job on lithium: the curve is too flat in the middle. Small counting errors, current the meter never sees, and a full charge that never quite happens all add up, and a few days later the shunt and the battery's app can sit 20 points apart. Most big gaps come from four fixable things: a cable that bypasses the shunt, sync settings that never trigger (or trigger too early), a battery app that ignores small loads, and a capacity setting that no longer matches the battery. Owners hit it constantly. One RV owner wrote in January 2026: <i>\"I had to reset it this morning because it was reading 71% and the batteries were at 50%.\"</i> Another, a full-timer on DIY Solar Forum: <i>\"The shunt reads 69% and the BMS 94.6%.\"</i>",
        "filter": None,
        "sections": [
            ("Why the percentage drifts at all", [
                "<p>Both a shunt monitor (Victron SmartShunt or BMV, Renogy Shunt 300 and the like) and a Bluetooth battery's built-in app work the same way: they measure current many times a second and add it up. SOK's support article says its app <i>\"does not determine SOC based on voltage like a lead-acid battery monitor\"</i>; the BMS counts coulombs <i>\"just like an external shunt.\"</i> Counting is accurate over hours and wrong over weeks, because tiny errors never cancel out. Victron's manual says it plainly: if the monitor is not synchronised regularly, <i>\"the state of charge value will start to drift over time.\"</i></p>",
                "<p>The reset is a full charge. When the monitor sees the battery at its charged voltage with the current tapering off, it sets itself to 100% and starts counting fresh. Skip full charges (long cloudy spells, storage on a tiny parasitic load, a charger set low) and nothing resets the count. A Forest River owner with an Epoch battery and a Victron BMV-712 described the normal case in June 2026: under heavy loads the two <i>\"drift a few % of SoC but re-synch at the next full charge.\"</i> A few percent is normal. Twenty points is a fault you can find.</p>",
                "<p>Voltage only helps at the ends. The <a href=\"/12v-lifepo4-voltage-chart/\">12V voltage chart</a> shows why: a rested 12V LiFePO4 moves only a few tenths of a volt between 70% and 30%, so a cheap monitor or display that guesses from voltage is off by tens of points in the middle and only right near full or near empty.</p>",
            ]),
            ("The four causes of a big gap", [
                "<table><thead><tr><th>What you see</th><th>Most likely cause</th><th>Fix</th></tr></thead><tbody>"
                "<tr><td>Shunt reads lower and lower than the battery app; charging seems to happen \"off the books\"</td><td>A charger, solar controller, alternator or load connects to the battery negative instead of the system side of the shunt</td><td>Every negative except the shunt's battery lead goes to the system side (or a busbar after it)</td></tr>"
                "<tr><td>Shunt hits 100% while the battery is clearly not full, often at sunset; or never shows 100% and slides toward 0%</td><td>Sync settings: charged voltage set too low (false 100%) or too high, or tail current below the charger's cut-off (no sync ever)</td><td>Set charged voltage just below absorption and tail current above your charger's stop current (table below)</td></tr>"
                "<tr><td>Battery app stays at 100% for days in storage while the shunt falls</td><td>The BMS ignores currents below its sampling floor, so parasitic loads go uncounted</td><td>Trust the shunt for small loads; recalibrate the app with a full charge</td></tr>"
                "<tr><td>App or shunt reaches 0% or cuts out early, or charging \"finishes\" at 99% for half an hour</td><td>The capacity the meter counts against no longer matches the battery (age, a new bank, a default setting)</td><td>Set the real capacity and run a calibration cycle</td></tr>"
                "</tbody></table>",
                "<p><b>Wiring.</b> This is the first thing to check because it causes the biggest gaps. On iRV2 in January 2025 an experienced owner answered a shunt that kept \"falling behind\" the battery app: <i>\"The most common mistakes are not having every single RV negative wire connected to the RV side of the shunt and not having every charging source connected through the shunt.\"</i> A Forest River owner whose SmartShunt slid to 0% on shore power, even after a Battle Born technician helped with the settings, found the cause months later: <i>\"I had one negative wire (I think it is the negative from my Magnum MagnaSine inverter/charger) that was connected to the battery and not to the System side of the Smart Shunt.\"</i></p>",
                "<p><b>Small loads the battery app cannot see.</b> Many drop-in batteries' apps stop counting below a current threshold. A LiTime owner on iRV2 found the app note: minimum current sampling is above 1.5A (plus or minus 0.5A). With his trailer in storage drawing about 0.4A, <i>\"after a week and a half or so the Smartshunt was showing ~84% SOC while the LiTime app still showed 100%.\"</i> His converter then put back what the shunt said was missing, so the shunt was right. A Forest River owner reached the same answer in June 2026: <i>\"The BMS doesn't track the slow discharge from the parasitic loads.\"</i> Renogy's own troubleshooting page tells owners to disconnect the battery from the system when it is not in use, for the same reason.</p>",
            ]),
            ("Victron SmartShunt and BMV settings that make it sync", [
                "<p>A Victron monitor resets to 100% only when three conditions hold together: voltage above <b>charged voltage</b>, current below <b>tail current</b>, for the <b>charged detection time</b>. Victron's manual explains both failure modes. Set charged voltage too low and a solar system at the end of the day, still far from full, crosses it while the current fades with the sun, and <i>\"the battery monitor incorrectly sets the state of charge to 100%.\"</i> Set it too high and <i>\"Automatic synchronisation will not take place and the state of charge will start to drift.\"</i></p>",
                "<table><thead><tr><th>Setting</th><th>Default</th><th>What Victron says for LiFePO4</th></tr></thead><tbody>"
                "<tr><td>Battery capacity</td><td>Must be set</td><td>Total Ah of the bank (two 100Ah in parallel = 200Ah)</td></tr>"
                "<tr><td>Charged voltage</td><td>14.0V (12V)</td><td>13.9V in Victron's lithium table, and always just below the voltage at which your charger completes the charge (usually absorption)</td></tr>"
                "<tr><td>Tail current</td><td>4.00% of capacity</td><td>Higher than the current at which your charger stops or reduces charging</td></tr>"
                "<tr><td>Charged detection time</td><td>3 minutes</td><td>Keeps a short voltage spike from causing a false sync</td></tr>"
                "<tr><td>Peukert exponent</td><td>1.25</td><td>1.01 for lithium unless the battery maker says otherwise (older Victron guidance said 1.05)</td></tr>"
                "<tr><td>Charge efficiency factor</td><td>95%</td><td>98% for lithium (older Victron guidance said 99%)</td></tr>"
                "</tbody></table>",
                "<p>The defaults are lead-acid numbers, so a monitor left on them undercounts what goes back into a lithium battery. Two mismatches cause most no-sync complaints. A charger that cuts off when current falls to, say, 5% of capacity will never let current reach a 4% tail current, so the monitor never sees \"full\"; raise tail current above the charger's cut-off. And a charged voltage set to a resting figure invites false syncs: a Forest River owner in September 2023 set 13.6V and saw 100% <i>\"when my LiFeP04 100Ah batteries are down to 13.27V.\"</i> A reply explained that with that setting the shunt treats 13.6V for 3 minutes as full, and suggested a higher charged voltage and a tail current of 2% or less. Your charger's absorption and float figures are in the <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a>.</p>",
                "<p>After changing settings, synchronise once by hand at a real full charge (VictronConnect has a Synchronise button under battery settings). Victron says a manual sync is also needed after first install and after the monitor loses power.</p>",
            ]),
            ("Recalibrating a battery's own Bluetooth app", [
                "<p>Built-in apps learn capacity rather than using a fixed figure, which is why they wander more than a shunt. SOK explains that its app <i>\"updates the capacity every single time the battery is recharged. Small inaccuracies over time build up.\"</i> Each maker publishes its own fix:</p>",
                "<ul>"
                "<li><b>SOK:</b> two full discharge and charge cycles, discharging with a DC load straight on the terminals until the BMS shuts off (an inverter usually stops too early), then charging until the app's charge indicator turns off. Repeat if the app's capacity reads more than about 5% off the rating. SOK adds that the cycles are optional if you monitor with a SmartShunt or BMV instead.</li>"
                "<li><b>Renogy</b> (Bluetooth 100Ah and 200Ah): raise the charger's boost voltage to 14.6V and charge until the battery is above 14.4V and the app shows 100%, then set the charger back to 14.4V. For a parallel bank, charge each battery to full alone first and keep them within 0.1V before connecting.</li>"
                "<li><b>LiTime:</b> its FAQ answers an owner whose app read 51% at 13.93V by saying 13.93V <i>\"typically indicates a fully charged battery\"</i> and recommends a full discharge and recharge to recalibrate the app.</li>"
                "</ul>",
                "<p>If you run a full discharge, start charging promptly once the BMS cuts off, and if the battery will not take a charge afterwards, the <a href=\"/lifepo4-battery-wont-charge-bms/\">BMS wake-up guide</a> covers the next step. If calibration shows one cell racing ahead and the BMS stopping the charge early, that is <a href=\"/lifepo4-cell-imbalance/\">cell imbalance</a>, a different problem.</p>",
            ]),
            ("Which reading should you trust?", [
                "<p>For a bank, trust a correctly wired and correctly set shunt. It sees every load and every charging source, counts small currents the battery apps skip, and syncs to a fixed capacity. A battery's app is better for what only it can see: cell voltages, temperature and BMS alarms. In a parallel bank each battery's app also reports only its own share, and Renogy lists unmatched batteries, long or uneven cables and too many batteries in parallel as causes of app error. The <a href=\"/12v-lifepo4-series-parallel-guide/\">series and parallel guide</a> covers matching a bank.</p>",
                "<p>When the two disagree badly, a quick test settles it: charge fully until the charger drops to float, let both read 100%, then run a known load (a 10A load for 5 hours is 50Ah) and compare. Whichever lands nearest the math is right. A van owner who did roughly that in 2023 found his shunt read 100% while the battery app said 19.8%; after a power cycle the app jumped back to 100%. Shopping for a battery you can monitor without a separate shunt? Our <a href=\"/bluetooth-batteries/\">Bluetooth battery list</a> sorts current 12V models by price per watt-hour.</p>",
                _SOC_SRC,
            ]),
        ],
        "faqs": [
            ("Why does my LiFePO4 battery app say 100% when the shunt says 84%?",
             "Usually the app is missing small loads. Many battery apps stop counting below a current threshold (LiTime's app note says about 1.5A), so days of parasitic draw in storage never register. A correctly wired shunt counts them. A full charge brings both back to 100%."),
            ("Why does my Victron SmartShunt never reach 100%, or drop to 0%?",
             "It is not seeing a full charge. Either charged voltage is set above what the battery reaches, tail current is set below the current at which your charger stops, or a charging source bypasses the shunt. Fix the setting or wiring, then press Synchronise at a real full charge."),
            ("Can I tell a LiFePO4 battery's percentage from its voltage?",
             "Only near full or near empty. Between roughly 30% and 70% a rested 12V LiFePO4 changes only a few tenths of a volt, so voltage-based percentages are off by tens of points in the middle. Use a shunt or the battery's coulomb-counting app."),
            ("How do I recalibrate the state of charge on my lithium battery app?",
             "Follow your maker's steps. SOK asks for two full discharge and charge cycles; Renogy says charge at 14.6V until the battery is above 14.4V and the app shows 100%, then return to 14.4V; LiTime suggests a full discharge and recharge."),
            ("What Peukert and charge efficiency should I use for LiFePO4 on a Victron monitor?",
             "Victron's current SmartShunt manual says a Peukert exponent of 1.01 and a charge efficiency of 98% for lithium, unless the battery maker says otherwise. Older Victron guidance and many forum posts use 1.05 and 99%; the difference is small next to wiring and sync settings."),
        ],
        "related": ["12v-lifepo4-voltage-chart", "12v-lifepo4-charging-guide", "bluetooth-batteries"],
    },
]


# DC-DC charger sizing guide (content worker lane B, 2026-12-17). Charger
# input/output, fuse and cable figures are Victron's and Renogy's own manuals;
# owner reports are dated forum posts listed in _DCDC_SRC.
_DCDC_SRC = ("<p class='note'>Sources, checked December 17, 2026: Victron Energy, "
             "<a href=\"https://www.victronenergy.com/upload/documents/Orion_XS_12-12-50A_DC-DC_battery_charger/124067-Orion_XS_DC-DC_battery_charger-pdf-en.pdf\" rel=\"nofollow noopener\">Orion XS 12/12-50A manual</a> (rev 12, September 2026: input current limit, cable and fuse table, technical data); "
             "Renogy, <a href=\"https://www.tigerexped.de/mediafiles/downloads/renogy/REN-RBC20D1U-G2-RBC40D1U-G3-Manual-EN-A8.pdf\" rel=\"nofollow noopener\">12V 20A/40A DC-DC charger manual</a> (version A8, June 3, 2026) and "
             "<a href=\"https://www.renogy.com/cdn/shop/files/RBC30D1S-G3_G4_RBC50D1S-G6_DC-DC_with_MPPT_EN__UM_B5.pdf?v=13039892181521701595\" rel=\"nofollow noopener\">12V 30A/50A DC-DC with MPPT manual</a> (version B5, February 27, 2026). "
             "Owner reports: DIY Solar Power Forum, <a href=\"https://diysolarforum.com/threads/adding-dc-dc-charger-to-12v-system-can-my-alternator-handle-it.37039/\" rel=\"nofollow noopener\">Adding DC-DC charger to 12V system, can my alternator handle it?</a> (March 18, 2022), "
             "<a href=\"https://diysolarforum.com/threads/alternator-charging-above-50-amps.7824/\" rel=\"nofollow noopener\">Alternator charging above 50 amps</a> (May 2020), "
             "<a href=\"https://diysolarforum.com/threads/10-dc-dc-charger-for-charging-lifepo4-via-7pin-trailer-cable.20623/\" rel=\"nofollow noopener\">DC-DC charger via 7-pin trailer cable</a> (March 31, 2021) and "
             "<a href=\"https://diysolarforum.com/threads/charging-lithium-batteries-in-travel-trailer-without-solar.16904/\" rel=\"nofollow noopener\">Charging lithium batteries in a travel trailer without solar</a> (January 2021); "
             "iRV2, <a href=\"https://www.irv2.com/threads/dcdc-size-calculations.2020306/\" rel=\"nofollow noopener\">DCDC size calculations</a> (December 22, 2022); "
             "Tacoma World, <a href=\"https://www.tacomaworld.com/threads/maximum-safe-amperage-for-dc-to-dc-chargers-to-protect-alternator.865622/\" rel=\"nofollow noopener\">Maximum safe amperage for DC to DC chargers</a> (September 6, 2025). "
             "Quotes are as posted. The 70% and 50% alternator rules are owner rules of thumb, not a maker specification; your alternator's maker and your charger's manual govern.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "what-size-dc-dc-charger",
        "updated": "2026-12-17",
        "title": "What Size DC-DC Charger for a LiFePO4 Battery? 20A vs 30A vs 40A vs 50A",
        "desc": "Size a DC-DC charger from your alternator, not your battery: the input-current math (a 40A charger pulls about 50A), a sizing table by alternator rating, the 7-pin trailer limit, fuse and cable sizes from Victron and Renogy, and hours of driving per 100Ah.",
        "h1": "What Size DC-DC Charger Do You Need for a LiFePO4 Battery?",
        "blurb": "Why a DC-DC charger draws more from the alternator than it puts into the battery, how much spare alternator capacity you really have, which size fits a 90A to 220A alternator, the 7-pin trailer trap, and the fuses and cable each size needs.",
        "lede": "<b>Short answer: size the DC-DC charger to what your alternator can spare, then check your battery can take it.</b> A charger draws more amps from the alternator than it puts into the battery: a <b>40A charger pulls roughly 45 to 50A</b> at the input, and a 20A charger about 23 to 25A. Owners' rule of thumb is to keep the alternator's total load under about <b>70% of its rating</b> (some use half), after the vehicle's own loads. In practice that means <b>20A</b> for a stock 90 to 120A alternator or a 7-pin trailer circuit, <b>30 to 40A</b> for a 130 to 150A alternator, and <b>50A</b> only with 180A or more, or an upgraded alternator. It is the question every van and truck build asks. One owner put it to DIY Solar Forum in 2022: <i>\"Can my alternator handle adding in a 20A DC-DC charger to charge a 206ah LiFePO4 house battery? 30A charger? 40A charger?\"</i> A Tacoma owner asked the same in September 2025: <i>\"it's possible to draw too many amps and stress or ruin the alternator but how much is too much?\"</i>",
        "filter": None,
        "sections": [
            ("Why the charger pulls more than its rating", [
                "<p>A DC-DC charger's rating is its <b>output</b> current into the house battery. It delivers that at the battery's charge voltage, about 14.2 to 14.4V for a 12V LiFePO4, and it loses a few percent doing it. The alternator has to supply that power at whatever voltage the starter battery sits at, which is often lower. Lower voltage in, higher voltage out, means more amps in than out.</p>",
                "<p>An F350 owner on iRV2 worked it through in December 2022: a 40A charger puts 40A at 14.4V into the battery, 576W; at 93% efficiency the alternator supplies about 619W; and on a smart alternator sitting near 12.4V that is <i>\"619W/12.4V = 49.9A. This means, your alternator needs 50A of reserve capacity to operate a 40A charger.\"</i> The same math for every common size:</p>",
                "<table><thead><tr><th>Charger (output)</th><th>Power into battery at 14.4V</th><th>Alternator side at 93% efficiency</th><th>Input amps at 13.5V (traditional alternator)</th><th>Input amps at 12.5V (smart alternator)</th></tr></thead><tbody>"
                "<tr><td>20A</td><td class='num'>288W</td><td class='num'>~310W</td><td class='num'>~23A</td><td class='num'>~25A</td></tr>"
                "<tr><td>30A</td><td class='num'>432W</td><td class='num'>~465W</td><td class='num'>~34A</td><td class='num'>~37A</td></tr>"
                "<tr><td>40A</td><td class='num'>576W</td><td class='num'>~619W</td><td class='num'>~46A</td><td class='num'>~50A</td></tr>"
                "<tr><td>50A</td><td class='num'>720W</td><td class='num'>~774W</td><td class='num'>~57A</td><td class='num'>~62A</td></tr>"
                "</tbody></table>",
                "<p>The makers' own figures line up. Renogy lists its 20A unit at 300W maximum input and its 40A unit at 600W. Victron rates the Orion XS 12/12-50A at 700W continuous output up to 40&deg;C, which is why it cannot always deliver a full 50A when it is hot or the input voltage is low. Owners who ignored the input side found out the hard way: a trailer owner running an 18A Victron through a 20A tow-vehicle fuse wrote in 2021 that <i>\"the charger frequently pull 25A and blown fuse several times during my tests.\"</i></p>",
            ]),
            ("How much can your alternator spare?", [
                "<p>The number stamped on an alternator is a short bench test with cool air, not what it can make all day under the hood. An iRV2 member's advice is to <i>\"Assume your continuous output is ~1/2 the rated capacity.\"</i> On DIY Solar Forum the more common rule is to keep the total load under 70 to 75% of the rating; one member wanted <i>\"at least a 33.3% cushion.\"</i> Both rules start from the same place: your vehicle already uses a big share. That iRV2 owner's diesel truck draws 30 to 40A with nothing else on, and around 60A with heater or air conditioning, headlights and seat heaters running.</p>",
                "<p>So measure before you buy. A DC clamp meter on the alternator's output lead, with everything you would run on a hot night drive switched on, tells you the vehicle load. Then:</p>",
                "<ul><li><b>Spare amps</b> = (alternator rating &times; 0.7) &minus; measured vehicle load. Use 0.5 instead of 0.7 if you idle a lot or the alternator lives in a hot engine bay.</li><li><b>Largest charger</b> = spare amps &times; 0.8 (the input-to-output ratio from the table above), rounded down to a real size.</li></ul>",
                "<p>The owner who asked the forum question did exactly this. His 115A alternator read 65A at idle and 90A at 2,000 rpm with front and rear air conditioning, headlights and radio on. A member worked it out: <i>\"I would not exceed 70 to 75% or alternator rated output. With 115A, it's already there at 80A.\"</i> His own conclusion was a bigger alternator, or a switch to turn the charger off while the air conditioning runs. Another member with a 160A alternator wrote that Renogy told him 40% was okay (<i>\"sounds a bit much to me\"</i>); he went with about 25% of the rating and planned a cab switch so he could turn the charger off during long idling.</p>",
            ]),
            ("Which size fits your alternator", [
                "<p>Starting points, using the 70% rule and an assumed 50A of vehicle load (a mid-size truck or van with lights and climate fan on). Your measured load replaces the 50A; heavy air conditioning, a second battery or light bars push it up.</p>",
                "<table><thead><tr><th>Alternator rating</th><th>70% of rating</th><th>Spare after 50A vehicle load</th><th>Charger that fits</th></tr></thead><tbody>"
                "<tr><td>90A (older vans, small cars)</td><td class='num'>63A</td><td class='num'>~13A</td><td>10A, or 20A set to a lower current</td></tr>"
                "<tr><td>120A</td><td class='num'>84A</td><td class='num'>~34A</td><td>20A</td></tr>"
                "<tr><td>130A to 150A</td><td class='num'>91 to 105A</td><td class='num'>~41 to 55A</td><td>30A, or 40A with a light vehicle load</td></tr>"
                "<tr><td>180A</td><td class='num'>126A</td><td class='num'>~76A</td><td>50A</td></tr>"
                "<tr><td>220A and up</td><td class='num'>154A+</td><td class='num'>~104A+</td><td>50A, or 70A (Victron Orion XS 12/12-70A)</td></tr>"
                "</tbody></table>",
                "<p>Owner reports sit close to this. A Tacoma World member with the 130A off-road alternator wrote in 2025: <i>\"I run a 40A DC-DC charger right now and works fine for my needs of supplying a 200Ah house battery.\"</i> A Tacoma owner on Expedition Portal picked the 30A Victron for his 130A alternator so that it <i>\"shouldn't pose a threat to my truck's alternator.\"</i> A Transit owner pulling 50A from a 150A alternator found the limit at idle: <i>\"at idle the alt gets hot! On the road it does better.\"</i></p>",
                "<p>An adjustable charger takes most of the risk out of the choice. Victron's Orion XS lets you set an input current limit from 1 to 50A in 0.1A steps, which its manual says is <i>\"particularly important to avoid overloading an alternator or other weak input sources.\"</i> Renogy's 40A model can be set to 40, 30, 20 or 10A in its app, and the 20A model to 20 or 10A. Buying one size up and setting it lower costs a little more and lets you turn it up after an alternator upgrade.</p>",
            ]),
            ("Check the battery side too", [
                "<p>The charger also has to suit the battery. A LiFePO4 pack takes almost any current the charger offers, which is why alternator heat, not the battery, is usually the limit. But every pack has a maximum charge current on its spec sheet, and a 12V 100Ah drop-in is commonly rated around 50A, sometimes less. A Tacoma World member made the point: <i>\"No point in paying for a 50A charger if battery can only take 20A.\"</i></p>",
                "<p>Remember that charge sources add up. An iRV2 owner with a 40A DC-DC charger on a Class C started the engine while on shore power and saw <i>\"87amps ( 40amp DC-DC charger + 50amp converter)\"</i> going into a bank whose BMS recommended 75A. In a parallel bank, if one battery's BMS shuts off, the other takes the whole current alone. Keep the combined current from DC-DC, solar and shore charger under the bank's limit, or under one battery's limit if you want margin. Charge voltage settings for each source are in the <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a>, and below freezing the BMS refuses alternator charge entirely, as the <a href=\"/lifepo4-cold-weather-charging/\">cold-weather charging guide</a> explains.</p>",
            ]),
            ("Towing: the 7-pin trailer circuit", [
                "<p>A trailer battery charged through the 7-pin connector has a much smaller limit than the alternator. That circuit is fused in the tow vehicle, often at 20 to 30A, and the wire to the back of the truck is thin. A DIY Solar Forum member's advice in January 2021: the 7-pin charge circuit <i>\"will not produce more than 30 amps, usually closer to 20. Because of that, you should get a DC-DC charger in that amp range.\"</i> With input amps running ahead of output (table above), that means a 10 to 15A charger, or a 20A unit set to its lower current. For more, run a dedicated heavy cable from the tow vehicle's battery to an Anderson-style connector at the bumper, used only for the charger; the same member put that ceiling at <i>\"maybe as big as 50 amps, but it depends on how large the dedicated cable is.\"</i></p>",
            ]),
            ("Fuses and cable for each size", [
                "<p>Fuse both ends, close to each battery. These are the makers' own tables; Renogy measures cable length as positive plus negative combined.</p>",
                "<table><thead><tr><th>Charger</th><th>Fuse at starter battery</th><th>Fuse at house battery</th><th>Cable</th><th>Source</th></tr></thead><tbody>"
                "<tr><td>Renogy 20A (RBC20D1U)</td><td>30 to 40A</td><td>25 to 30A</td><td>12AWG to 13 ft, 10AWG to 23 ft (for a 25 to 30A fuse)</td><td>Renogy manual A8</td></tr>"
                "<tr><td>Renogy 30A DC-DC with MPPT (RBC30D1S)</td><td>50A</td><td>40A</td><td>10AWG to 10 ft, 8AWG to 20 ft, 6AWG to 30 ft</td><td>Renogy manual B5</td></tr>"
                "<tr><td>Renogy 40A (RBC40D1U)</td><td>60 to 70A</td><td>50 to 60A</td><td>8AWG to 13 ft, 6AWG to 28 ft (for a 60 to 70A fuse)</td><td>Renogy manual A8</td></tr>"
                "<tr><td>Renogy 50A DC-DC with MPPT (RBC50D1S)</td><td>80A</td><td>60A</td><td>8AWG to 10 ft, 6AWG to 20 ft, 3AWG to 30 ft</td><td>Renogy manual B5</td></tr>"
                "<tr><td>Victron Orion XS 12/12-50A</td><td colspan='2'>60 to 70A, both sides</td><td>6AWG under 5 m, 4AWG 5 to 10 m (4AWG is the terminal maximum)</td><td>Victron manual rev 12</td></tr>"
                "</tbody></table>",
                "<p>Renogy also asks for the charger to sit close to the house battery, ideally within 20 cm and no more than 1.5 m, so the battery sees the full charge voltage at the end of the charge. If you parallel a second house battery, each one needs its own fuse as well; the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">parallel fusing guide</a> covers that.</p>",
            ]),
            ("How long you need to drive", [
                "<p>Amp-hours back per hour of driving is roughly the charger's output rating, once the starter battery has recovered and the charger has the voltage it needs. Real numbers run a little lower: the charger tapers near full, and a hot charger or low input voltage limits output.</p>",
                "<table><thead><tr><th>Charger</th><th>100Ah, 50% to full (50Ah)</th><th>100Ah, empty to full</th><th>200Ah, 50% to full (100Ah)</th><th>314Ah, 50% to full (157Ah)</th></tr></thead><tbody>"
                "<tr><td>20A</td><td class='num'>~2.5 hrs</td><td class='num'>~5 hrs</td><td class='num'>~5 hrs</td><td class='num'>~8 hrs</td></tr>"
                "<tr><td>30A</td><td class='num'>~1.7 hrs</td><td class='num'>~3.3 hrs</td><td class='num'>~3.3 hrs</td><td class='num'>~5.2 hrs</td></tr>"
                "<tr><td>40A</td><td class='num'>~1.3 hrs</td><td class='num'>~2.5 hrs</td><td class='num'>~2.5 hrs</td><td class='num'>~3.9 hrs</td></tr>"
                "<tr><td>50A</td><td class='num'>~1 hr</td><td class='num'>~2 hrs</td><td class='num'>~2 hrs</td><td class='num'>~3.1 hrs</td></tr>"
                "</tbody></table>",
                "<p>If you drive an hour most days and camp with solar, 20A is usually plenty. If the engine is your main charger and you park for days, a bigger charger only helps if the alternator can feed it; past that point, roof solar or an alternator upgrade does more. Size the bank to your days between charges with the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a> and price it in the <a href=\"/\">12V price-per-watt-hour table</a>, or start from a <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah LiFePO4</a>.</p>",
                _DCDC_SRC,
            ]),
        ],
        "faqs": [
            ("What size DC-DC charger do I need for a 100Ah LiFePO4 battery?",
             "Usually 20A to 40A, set by the alternator rather than the battery. A 20A charger refills 50Ah in about 2.5 hours of driving and is safe on most stock alternators; 40A halves that but pulls about 45 to 50A from the alternator. Check the battery's maximum charge current, often around 50A for a 12V 100Ah drop-in."),
            ("How many amps does a 40A DC-DC charger draw from the alternator?",
             "About 45 to 50A. It puts roughly 576W into the battery at 14.4V, loses a few percent in conversion, and draws that power at the starter battery's voltage, which can be as low as 12.4V on a smart alternator."),
            ("Can a stock alternator handle a DC-DC charger?",
             "Usually a 20A one. A common owner rule keeps the alternator's total load under about 70% of its rating after the vehicle's own loads, so measure those with a clamp meter first. Idling for long periods is the hardest case, because the alternator makes less current and runs hotter."),
            ("Is a bigger DC-DC charger better?",
             "Only if the alternator and battery can support it. An adjustable charger, such as the Victron Orion XS with its input current limit or Renogy's 40A unit with 40/30/20/10A settings, lets you buy one size up and set it to what your alternator can spare."),
            ("What size DC-DC charger for a travel trailer on the 7-pin plug?",
             "Small, about 10 to 15A of output, because the 7-pin charge circuit is usually fused at 20 to 30A and the charger draws more at its input than it delivers. For more current, run a dedicated heavy cable from the tow vehicle battery to the trailer."),
        ],
        "related": ["12v-lifepo4-charging-guide", "van-life-battery-sizing", "lifepo4-battery-charger"],
    },
]

# Content-gap pages (2026-12-17). Picked from Serpstat US volumes pulled via
# Treg on 2026-12-17 (Semrush was out of API units): "group 24/27/31 lithium
# battery" 480/mo each (KD 5-16), "12v 400ah lithium battery" 170/mo (KD 5),
# "lifepo4 float voltage" 90 + "lifepo4 storage voltage" 50 (KD 3-7),
# "24v vs 12v solar" / "24v vs 48v solar system" (KD 2-4). Research write-up:
# /mnt/project-files/research-2026-12-17/. Prices only via placeholders.
_GROUP_SRC = ("<p class='note'>Sources, checked December 17, 2026: BatteryStuff, "
              "<a href=\"https://batterystuff.com/kb/tools/bci-battery-group-sizes.html\" rel=\"nofollow noopener\">BCI Battery Group Size Chart</a> "
              "(Group 24: 11.13 × 6.60 × 9.25 in; Group 27: 12.00 × 6.63 × 9.06 in; Group 31: 12.9 × 6.75 × 9.27 in; millimetres converted by us); "
              "LiTime, <a href=\"https://www.litime.com/blogs/blogs/guide-of-group-31-batteries\" rel=\"nofollow noopener\">Full Guide of Group 31 Batteries</a> "
              "(December 11, 2026: \"about 13 inches long, 6.8 inches wide, and 8.5 inches high\"). Group sizes and capacities in the table come from each maker's own listing title.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "group-24-27-31-lithium-battery",
        "updated": "2026-12-17",
        "title": "Group 24, 27 and 31 Lithium Batteries: Sizes, Capacity and Live Prices",
        "desc": "Which 12V LiFePO4 battery fits a Group 24, 27 or 31 tray: the BCI case sizes side by side, the amp-hours each case holds, and live $/Wh prices refreshed {date}.",
        "h1": "Group 24, 27 and 31 Lithium Batteries, Sized and Priced",
        "blurb": "The three common boat and RV tray sizes side by side, with the lithium packs that name them priced by $/Wh.",
        "lede": "A Group 24, 27 or 31 lithium battery is a 12V LiFePO4 pack built to drop into the battery tray of that BCI size. The three cases share a width of about 6.6-6.75 inches and differ mainly in length: <b>about 11.1 in for Group 24, 12.0 in for Group 27 and 12.9 in for Group 31</b>. Lithium packs this size usually hold 100Ah in a Group 24 or 27 case, and some makers now fit 200Ah into a Group 31. Today the table holds <b>{n} listings that name one of these group sizes, from ${minppw}/Wh</b>; the cheapest stored energy is the {cheap_title} at {cheap_price}.",
        "filter": "group24_31",
        "table_heading": "12V LiFePO4 batteries whose listing names Group 24, 27 or 31, ranked by $/Wh",
        "sections": [
            ("The three case sizes, side by side", [
                "<table><thead><tr><th>BCI group</th><th>Length × width × height (in)</th><th>Approx. mm</th><th>Typical lithium capacity in our catalog</th></tr></thead><tbody>"
                "<tr><td>Group 24</td><td class='num'>11.13 × 6.60 × 9.25</td><td class='num'>283 × 168 × 235</td><td>100Ah</td></tr>"
                "<tr><td>Group 27</td><td class='num'>12.00 × 6.63 × 9.06</td><td class='num'>305 × 168 × 230</td><td>100Ah</td></tr>"
                "<tr><td>Group 31</td><td class='num'>12.9 × 6.75 × 9.27</td><td class='num'>328 × 171 × 235</td><td>100-200Ah</td></tr>"
                "</tbody></table>",
                "<p>These are the BCI reference sizes. A lithium pack sold as \"Group 31\" will be close to them but rarely identical: LiTime's own Group 31 guide gives about 13 × 6.8 × 8.5 inches, a little longer and shorter than the BCI figure. So the group size tells you which tray to look at, and the maker's spec sheet tells you whether it actually fits. Measure the tray and the hold-down strap, and check the terminal positions, before you order.</p>",
            ]),
            ("What the bigger case buys you", [
                "<p>With lead-acid, a bigger group size meant more capacity. With LiFePO4 the cells are dense enough that the same 100Ah fits in a Group 24 or a Group 27, so the bigger case is often just a fit for an existing tray. The exception is Group 31, where some makers use the extra length for double the energy: LiTime sells a 12V 200Ah pack in a Group 31 case under its \"Xtra Mini\" line, which stores 2,560Wh where a Group 24 100Ah pack stores 1,280Wh.</p>",
                "<p>That makes the $/Wh column the honest comparison. A Group 31 200Ah pack only needs to cost less than twice a Group 24 100Ah pack to be the better buy per watt-hour, and it saves a second battery, a second set of cables and a fuse. If you have room for a Group 31 tray, price it against two smaller packs on the <a href=\"/12v-200ah-lifepo4-battery/\">12V 200Ah page</a> and the <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah page</a> on the same day.</p>",
            ]),
            ("Deep cycle or starting battery?", [
                "<p>Most lithium packs sold in these sizes are deep-cycle house or trolling batteries, not engine starters. A pack is rated to crank an engine only when its maker says so, usually with a cold cranking amps (CCA) figure and a \"dual purpose\" or \"starting\" label in the listing, like LiTime's 900 CCA Group 24 dual-purpose pack. If the listing gives no CCA rating, plan on a separate starting battery.</p>",
                "<p>For a boat, the <a href=\"/marine-trolling-motor-batteries/\">marine and trolling motor table</a> lists packs sold for that job, and the <a href=\"/rv-batteries/\">RV battery table</a> does the same for campers. Every listing that names any group size, including 8D, is on the <a href=\"/group-size-batteries/\">group size batteries page</a>.</p>",
                _GROUP_SRC,
            ]),
        ],
        "faqs": [
            ("What size is a Group 31 lithium battery?",
             "The BCI reference size for Group 31 is 12.9 × 6.75 × 9.27 inches (about 328 × 171 × 235mm). Lithium packs sold as Group 31 are close to that but vary by maker, so check the spec sheet against your tray."),
            ("Is a Group 31 lithium battery better than a Group 27?",
             "Only if it holds more energy for the money. Many Group 27 and Group 31 lithium packs both hold 100Ah, and some Group 31 packs hold 200Ah. Compare the watt-hours and the $/Wh, not the group number."),
            ("Can I replace a Group 24 lead-acid battery with lithium?",
             "Yes, if the lithium pack fits the tray and your charger has a LiFePO4 setting (about 14.2-14.6V absorption, no equalization). A 100Ah LiFePO4 pack in a Group 24 case gives roughly twice the usable energy of a 100Ah lead-acid battery."),
            ("Can a Group 24 lithium battery start an engine?",
             "Only if the maker rates it for starting, usually with a CCA figure and a dual-purpose label. Most Group 24 lithium packs are deep-cycle only."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "12v-200ah-lifepo4-battery", "marine-trolling-motor-batteries"],
    },
    {
        "slug": "12v-400ah-lifepo4-battery",
        "updated": "2026-12-17",
        "title": "12V 400Ah LiFePO4 Battery Prices: The 5kWh Class Ranked by $/Wh",
        "desc": "Every 12V 400Ah-class LiFePO4 battery (about 380-470Ah) in the makers' own stores, ranked live by price per watt-hour, with runtimes and the one-pack vs two-pack math. Refreshed {date}.",
        "h1": "12V 400Ah LiFePO4 Batteries, Priced per Watt-Hour",
        "blurb": "About 5kWh in one 12V case: the 390-460Ah packs side by side, priced honestly by the watt-hour.",
        "lede": "A 12V 400Ah LiFePO4 battery stores <b>5,120Wh</b> (12.8V × 400Ah). Few makers sell exactly 400Ah, so this page covers the class from about 380Ah to 470Ah, where a 460Ah pack stores 5,888Wh and a 392Ah pack about 5,018Wh. Today it holds <b>{n} listings from ${minppw}/Wh</b>; the cheapest stored energy is the {cheap_title} at {cheap_price}.",
        "filter": "ah380_470",
        "table_heading": "12V 400Ah-class LiFePO4 batteries (380-470Ah), ranked by $/Wh",
        "sections": [
            ("Compare the watt-hours, not the label", [
                "<p>The amp-hour figures in this class are spread out, so the Wh column does the comparing. A 460Ah pack holds about 17% more energy than a 392Ah pack, so it can cost up to 17% more and still tie on value. The table is sorted by $/Wh for exactly that reason.</p>",
                "<p>Check the case too. Packs this size are often sold in the long Group 8D format for truck, RV and off-grid battery boxes, and a few makers sell a compact \"mini\" case at a higher price per watt-hour. Measure the space before you order.</p>",
            ]),
            ("What 5kWh runs on a 12V system", [
                "<p>On this site's planning method (12.8V × Ah × 85% usable, divided by average watts), a 400Ah pack delivers about 4,350Wh to a DC load and a 460Ah pack about 5,000Wh. Through an inverter, take off about another 15%.</p>",
                "<table><thead><tr><th>Average DC load</th><th>12V 400Ah</th><th>12V 460Ah</th></tr></thead><tbody>"
                "<tr><td>100W average</td><td class='num'>~43 hrs</td><td class='num'>~50 hrs</td></tr>"
                "<tr><td>250W average</td><td class='num'>~17 hrs</td><td class='num'>~20 hrs</td></tr>"
                "<tr><td>500W average</td><td class='num'>~9 hrs</td><td class='num'>~10 hrs</td></tr>"
                "<tr><td>1,000W average</td><td class='num'>~4 hrs</td><td class='num'>~5 hrs</td></tr>"
                "</tbody></table>",
                "<p>For your own appliance list, the <a href=\"/battery-runtime-calculator/\">battery runtime calculator</a> does the same math for any load.</p>",
            ]),
            ("One 400Ah pack, or two 200Ah packs?", [
                "<table><thead><tr><th></th><th>1 × 400Ah-class</th><th>2 × 200Ah in parallel</th></tr></thead><tbody>"
                "<tr><td>Energy</td><td>about 5,000-5,900Wh</td><td>5,120Wh</td></tr>"
                "<tr><td>Wiring</td><td>One pack, one cable pair, one fuse</td><td>Two packs, matched cables or a busbar, a fuse each</td></tr>"
                "<tr><td>Handling</td><td>One heavy lift</td><td>Two lighter lifts</td></tr>"
                "<tr><td>If one pack fails</td><td>The bank is down</td><td>Half the capacity remains</td></tr>"
                "</tbody></table>",
                "<p>The single pack wins on simplicity, the pair on redundancy and handling. Price decides the rest, so compare this table with the <a href=\"/12v-200ah-lifepo4-battery/\">12V 200Ah table</a> on the same day, and see the <a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">parallel fusing guide</a> if you go with two.</p>",
            ]),
            ("Is 12V still the right voltage at this size?", [
                "<p>At 5kWh, a 12V bank can feed a large inverter, but the current gets big: 2,000W at 12.8V is about 156A before inverter losses, and 3,000W is about 234A. That means short, heavy cables and a large fuse. If the bank is for a cabin or a home backup rather than a vehicle, the same energy at 48V runs at a quarter of the current; <a href=\"https://48vlifepo4battery.com/48v-vs-12v-for-solar/\">48V vs 12V for solar</a> works through that choice.</p>",
            ]),
        ],
        "faqs": [
            ("How many kWh is a 12V 400Ah LiFePO4 battery?",
             "5.12kWh nominal (12.8V × 400Ah). A 460Ah pack is 5.89kWh and a 392Ah pack about 5.02kWh, so go by the Wh column rather than the Ah label."),
            ("How much does a 12V 400Ah lithium battery cost?",
             "The cheapest stored energy in this class in the maker stores we track is the {cheap_title} at {cheap_price} (${cheap_ppw}/Wh), as of {date}. The table above refreshes several times a day."),
            ("What size inverter can a 12V 400Ah battery run?",
             "It depends on the pack's maximum continuous discharge current, which is on the maker's spec sheet. As a guide, 2,000W draws about 156A at 12.8V before inverter losses, so check the BMS rating before you buy the inverter."),
            ("How long does a 12V 400Ah battery take to charge?",
             "About 5 hours from empty at 80A (0.2C), or about 10 hours at 40A. Check the maker's maximum charge current; solar and alternator charging usually run slower."),
        ],
        "related": ["12v-314ah-lifepo4-battery", "12v-200ah-lifepo4-battery", "battery-runtime-calculator"],
    },
]

_STORE_SRC = ("<p class='note'>Sources, checked December 17, 2026: Battle Born Batteries, "
              "<a href=\"https://battlebornbatteries.com/blogs/articles/faq-how-to-winterize-your-batteries\" rel=\"nofollow noopener\">How to Winterize and Store LiFePO4 Batteries</a> "
              "(store fully charged above freezing; 2-3% a month self-discharge; no trickle charge needed; disconnect loads; storage range -15°F to 140°F); "
              "Victron Energy, <a href=\"https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/operation.html\" rel=\"nofollow noopener\">Lithium Battery Smart manual, Operation</a> "
              "(absorption 14.2V, float 13.5V for 12.8V; 27V/54V float for 24V/48V; storage mode not needed, set it to the float value if a charger has one; leave batteries almost full when unattended); "
              "Renogy, <a href=\"https://renogy.com/blog/how-to-store-lithium-batteries-other-battery-maintenance-tips\" rel=\"nofollow noopener\">How to Store Lithium Batteries Safely</a> "
              "(March 22, 2026: 40-60% state of charge, recharge about every three months, 50-86°F for long-term storage; the page also gives 60-80% in one section). "
              "Your battery's own manual governs.</p>")

GUIDES["12vlifepo4battery.com"] += [
    {
        "slug": "lifepo4-storage-voltage",
        "updated": "2026-12-17",
        "title": "LiFePO4 Storage Voltage and Float Voltage: What the Makers Say",
        "desc": "How full to leave a LiFePO4 battery in storage, whether to float it and at what voltage, and why the makers disagree: Battle Born, Victron and Renogy guidance side by side.",
        "h1": "LiFePO4 Storage and Float Voltage: What the Makers Actually Say",
        "blurb": "Full, half or on a charger? Battle Born, Victron and Renogy storage advice side by side, with the one mistake all three warn about.",
        "lede": "There is no single LiFePO4 storage voltage, because the makers disagree on how full to leave the battery. <b>Battle Born says store it fully charged</b>, <b>Victron says leave it almost full and, if you float it, hold 13.5V</b> on a 12V pack, and <b>Renogy says about 40-60%</b>. All three agree on the part that actually ruins batteries: never store one empty, and never leave a load connected. This page puts their advice side by side so you can pick the method that fits how long you'll be away.",
        "filter": None,
        "sections": [
            ("The makers' advice, side by side", [
                "<table><thead><tr><th>Maker</th><th>How full to store</th><th>Float or maintenance charge</th><th>Storage temperature</th></tr></thead><tbody>"
                "<tr><td>Battle Born</td><td>Fully charged</td><td>Not needed (\"do not require a trickle charge\")</td><td>-15°F to 140°F; move indoors below -10°F</td></tr>"
                "<tr><td>Victron</td><td>Almost full</td><td>Optional; float 13.5V (12V), 27V (24V), 54V (48V)</td><td>Not stated for storage</td></tr>"
                "<tr><td>Renogy</td><td>About 40-60%</td><td>Recharge about every three months</td><td>50-86°F for long-term storage</td></tr>"
                "</tbody></table>",
                "<p>The disagreement is about cell ageing, which is slow either way. LiFePO4 ages a little faster when it sits full and warm, which is why some makers suggest a middle charge for long storage. Battle Born and Victron favour full because a full battery has the most margin against self-discharge and small parasitic loads. For a pack stored a season in a cool garage, either approach is fine; the method you'll actually follow is the right one.</p>",
            ]),
            ("The mistake every maker warns about: storing it empty", [
                "<p>A LiFePO4 battery loses little on its own: Battle Born gives 2-3% a month, which is only about 15-17% over six months. Loads are what drain stored batteries. A small always-on draw, like a propane detector, a stereo memory or a battery monitor, can empty a pack far faster than self-discharge.</p>",
                "<table><thead><tr><th>Constant draw (example)</th><th>Ah per month</th><th>Time to drain a full 100Ah pack</th></tr></thead><tbody>"
                "<tr><td>10mA</td><td class='num'>~7Ah</td><td class='num'>more than a year</td></tr>"
                "<tr><td>50mA</td><td class='num'>~36Ah</td><td class='num'>under 3 months</td></tr>"
                "<tr><td>200mA</td><td class='num'>~144Ah</td><td class='num'>about 3 weeks</td></tr>"
                "</tbody></table>",
                "<p>Once the BMS cuts off, the pack can look dead to a charger; the <a href=\"/lifepo4-battery-wont-charge-bms/\">battery won't charge guide</a> covers waking it. Battle Born recommends switching off every system load, detectors included, or pulling the main battery cables if there is no disconnect switch.</p>",
            ]),
            ("Float voltage: when to use it and what to set", [
                "<p>LiFePO4 doesn't need a float charge the way lead-acid does. A float is useful when the battery stays connected to shore power or solar for weeks, because it covers small loads without cycling the battery. If you float, Victron's figure is <b>13.5V for a 12.8V pack</b> (27V for 24V, 54V for 48V), which holds the battery a little below full. Skip any equalization or desulfation mode; it can push a LiFePO4 pack far above its safe voltage.</p>",
                "<p>If your charger has a \"storage\" mode, Victron's advice is to set it to the same value as float. For absorption, Victron uses 14.2V on a 12V pack; most other makers allow up to 14.6V. Those settings, and which chargers hold them, are on the <a href=\"/lifepo4-battery-charger/\">LiFePO4 charger guide</a> and the <a href=\"/12v-lifepo4-charging-guide/\">12V charging guide</a>.</p>",
            ]),
            ("A simple storage routine", [
                "<ul><li><b>Charge it first.</b> Full, almost full or about half, by your maker's advice, but never low.</li>"
                "<li><b>Disconnect every load.</b> Use the battery disconnect switch, or remove the main cables.</li>"
                "<li><b>Keep it out of extreme cold and heat.</b> A frozen pack can't be charged until it warms; the <a href=\"/lifepo4-cold-weather-charging/\">cold weather charging guide</a> explains why.</li>"
                "<li><b>Check it every few months.</b> A resting voltage reading tells you roughly where it stands; the <a href=\"/12v-lifepo4-voltage-chart/\">12V LiFePO4 voltage chart</a> converts it to a state of charge.</li></ul>",
                _STORE_SRC,
            ]),
        ],
        "faqs": [
            ("What voltage should I store a 12V LiFePO4 battery at?",
             "It depends on the maker. Battle Born recommends storing fully charged, Victron says almost full (or 13.5V if you keep it on a float charger), and Renogy suggests about 40-60% state of charge. All agree it should never be stored empty or with a load connected."),
            ("What is the float voltage for a LiFePO4 battery?",
             "Victron uses 13.5V for a 12.8V LiFePO4 battery, 27V for 24V and 54V for 48V. A float is optional for LiFePO4; Battle Born says its batteries don't need a trickle charge."),
            ("Can I leave a LiFePO4 battery on a charger all winter?",
             "Yes, if the charger holds a LiFePO4 profile with a float around 13.5V and no equalization or desulfation mode. Otherwise charge it, disconnect it and check it every few months."),
            ("How long can a LiFePO4 battery sit unused?",
             "Months, if nothing is connected. At Battle Born's stated 2-3% a month self-discharge, a full pack still holds over 80% after six months. A connected load is what drains it, sometimes in weeks."),
        ],
        "related": ["12v-lifepo4-charging-guide", "lifepo4-battery-wont-charge-bms", "12v-lifepo4-voltage-chart"],
    },
]

GUIDES["24vlifepo4battery.com"] += [
    {
        "slug": "12v-vs-24v-vs-48v-solar-system",
        "updated": "2026-12-17",
        "title": "12V vs 24V vs 48V Solar System: The Current, Cable and Charger Math",
        "desc": "Which battery voltage to build a solar system on: the current each voltage draws at 1-5kW, what that means for cables and fuses, and how many panel watts one MPPT controller can charge at 12V, 24V and 48V.",
        "h1": "12V vs 24V vs 48V Solar Systems, Compared by the Math",
        "blurb": "The amps, the cable and the panel watts per charge controller at each system voltage, so the choice comes down to your inverter size.",
        "lede": "The system voltage decides how much current your solar bank has to carry. The same 2,000W load draws <b>about 156A at 12V, 78A at 24V and 39A at 48V</b>, and that current sets your cable size, your fuses and how many panel watts one charge controller can handle. As a rule, small vehicle systems stay at 12V, mid-size van, boat and cabin systems suit 24V, and home-scale systems with big inverters go to 48V. The 24V batteries below are ranked live by price per watt-hour, from ${minppw}/Wh across {n} listings.",
        "filter": "all",
        "table_heading": "24V LiFePO4 batteries for a solar bank, ranked by $/Wh",
        "sections": [
            ("The current at each voltage", [
                "<p>Current is power divided by voltage. Using the nominal LiFePO4 voltages (12.8V, 25.6V and 51.2V), before inverter losses:</p>",
                "<table><thead><tr><th>Continuous load</th><th>12V system</th><th>24V system</th><th>48V system</th></tr></thead><tbody>"
                "<tr><td>1,000W</td><td class='num'>~78A</td><td class='num'>~39A</td><td class='num'>~20A</td></tr>"
                "<tr><td>2,000W</td><td class='num'>~156A</td><td class='num'>~78A</td><td class='num'>~39A</td></tr>"
                "<tr><td>3,000W</td><td class='num'>~234A</td><td class='num'>~117A</td><td class='num'>~59A</td></tr>"
                "<tr><td>5,000W</td><td class='num'>~391A</td><td class='num'>~195A</td><td class='num'>~98A</td></tr>"
                "</tbody></table>",
                "<p>Cable loss grows with the square of the current, so on the same cable a 24V system loses a quarter of what a 12V system loses at the same power, and a 48V system a sixteenth. In practice that's the difference between a 3,000W inverter on cables you can bend by hand and one that needs welding-cable-sized runs and a very large fuse.</p>",
            ]),
            ("Panel watts per charge controller", [
                "<p>An MPPT charge controller is rated in output amps, so the same controller charges more panel watts at a higher battery voltage. At typical LiFePO4 charge voltages (about 14.4V, 28.8V and 57.6V):</p>",
                "<table><thead><tr><th>MPPT output rating</th><th>12V bank</th><th>24V bank</th><th>48V bank</th></tr></thead><tbody>"
                "<tr><td>30A</td><td class='num'>~430W</td><td class='num'>~860W</td><td class='num'>~1,730W</td></tr>"
                "<tr><td>50A</td><td class='num'>~720W</td><td class='num'>~1,440W</td><td class='num'>~2,880W</td></tr>"
                "<tr><td>100A</td><td class='num'>~1,440W</td><td class='num'>~2,880W</td><td class='num'>~5,760W</td></tr>"
                "</tbody></table>",
                "<p>Check your controller's manual for its own panel-watt limits at each voltage; some allow modest oversizing. The point stands either way: doubling the battery voltage doubles the solar one controller can charge.</p>",
            ]),
            ("Which voltage fits which system", [
                "<ul><li><b>12V</b> suits vans, small boats and trailers where most loads are 12V DC (fridge, lights, fans) and the inverter is around 1,000-2,000W. Everything plugs in directly, and 12V gear is everywhere.</li>"
                "<li><b>24V</b> suits larger vans, boats with 24V trolling motors, and cabins with a 2,000-3,000W inverter. You need a 24V-to-12V converter for 12V loads, but cables and fuses get much smaller.</li>"
                "<li><b>48V</b> suits home backup and off-grid houses with 3,000W-plus inverters. Most hybrid home inverters are 48V-only, so this is usually decided for you; <a href=\"https://48vlifepo4battery.com/48v-vs-12v-for-solar/\">48V vs 12V for solar</a> covers it in depth.</li></ul>",
                "<p>Battery cost per watt-hour is similar at every voltage, so voltage is an engineering choice, not a price one. If you're building 24V from 12V batteries in series instead of a native 24V pack, the <a href=\"/series-vs-native-24v/\">series vs native 24V page</a> covers that trade-off, and the <a href=\"/what-size-inverter-for-24v-lifepo4-battery/\">24V inverter sizing guide</a> covers the inverter. To see what the same loads need at each voltage, the <a href=\"https://12vlifepo4battery.com/battery-runtime-calculator/\">LiFePO4 runtime and sizing calculator</a> switches between 12V, 24V and 48V and gives the amp-hours for each.</p>",
            ]),
        ],
        "faqs": [
            ("Is a 24V solar system better than 12V?",
             "For anything with an inverter above about 2,000W, usually yes: a 24V system carries half the current of 12V at the same power, so cables, fuses and losses all shrink, and one charge controller handles twice the panel watts. For small vehicle systems full of 12V appliances, 12V stays simpler."),
            ("Should I use 24V or 48V for solar?",
             "48V for home-scale systems and most hybrid home inverters, 24V for mid-size vans, boats and cabins with 2,000-3,000W inverters. At 5,000W a 24V system draws about 195A, which is heavy; 48V halves it."),
            ("Can I convert a 12V solar system to 24V?",
             "Yes, but the batteries, charge controller settings, inverter and any 12V loads all have to change or get a 24V-to-12V converter. Wiring two identical 12V LiFePO4 batteries in series is the cheapest way to get the 24V bank."),
            ("How many amps does a 3,000W inverter draw at 24V?",
             "About 117A at 25.6V before losses, and around 130A once inverter efficiency is counted. At 12V the same inverter draws over 230A."),
        ],
        "related": ["series-vs-native-24v", "what-size-inverter-for-24v-lifepo4-battery", "how-to-choose-24v-lifepo4-battery"],
    },
]


# ---------- golf cart hub rebuild + golf cart battery cost (2026-12-18) ----------
# Targets (content map, Dec 18): "lithium golf cart batteries" 18,100/mo
# (KD 13), "48v golf cart battery" 6,600, "how much are golf cart batteries"
# 1,900, "golf cart battery cost" 880. The hub entry replaces the short
# /golf-cart-batteries/ cluster page (same slug; the cluster entry stays for
# the homepage card, so "card": False). Its title is the one PR #50 set.
# Live numbers, and the sentences around them, come from golf_ctx() in build_sites.py ("golf_ctx": True):
# prices only from the catalog rows on the page; specs and lead-acid prices
# are dated constants there. The cart-model fit section (Club Car / EZGO /
# Yamaha, added 2026-12-22) holds what PR #49 drafted as a separate page; the
# publishing gate in docs/playbook-2027.md keeps it on this one.
_GOLF_HUB_SRC = ("<p class='note'>Sources, checked December 18, 2026: LiTime, "
                 "<a href=\"https://www.litime.com/blogs/tips-and-tricks/how-many-batteries-in-a-golf-cart\" rel=\"nofollow noopener\" target=\"_blank\">How Many Batteries in a Golf Cart</a> "
                 "(dated December 4, 2026; battery configurations, lead-acid range for new batteries, range factors); "
                 "Vatrer, <a href=\"https://www.vatrerpower.com/blogs/news/how-many-ah-batteries-do-i-need-for-a-golf-cart\" rel=\"nofollow noopener\" target=\"_blank\">How Many Ah Batteries Do I Need for a Golf Cart?</a> "
                 "(updated September 16, 2026; capacity-to-range planning numbers, 120 to 160Wh a mile); "
                 "the product pages of each pack in the table (charger in the box, warranty; their continuous discharge and output power were read December 30, 2026). "
                 "Both guides are published by companies that sell golf cart batteries.</p>")

_GOLF_FIT_SRC = ("<p class='note'>Fit sources, read December 18 to 22, 2026: Epoch, "
                 "<a href=\"https://www.epochbatteries.com/products/48v-105ah-lithium-golf-cart-kit\" rel=\"nofollow noopener\" target=\"_blank\">48V 105Ah golf cart kit</a>, "
                 "<a href=\"https://www.epochbatteries.com/products/48v-105ah-club-car-ds-lithium-conversion-kit\" rel=\"nofollow noopener\" target=\"_blank\">48V 105Ah MINI kit</a> and "
                 "<a href=\"https://www.epochbatteries.com/collections/lithium-golf-cart-batteries/lithium-battery-kits-for-club-car-precedent\" rel=\"nofollow noopener\" target=\"_blank\">Club Car Precedent kit guide</a>; "
                 "Vatrer, <a href=\"https://www.vatrerpower.com/products/vatrer-48v-105ah-lithium-golf-cart-battery\" rel=\"nofollow noopener\" target=\"_blank\">48V 105Ah golf cart battery</a> and its Club Car, EZGO and Yamaha versions; "
                 "LiTime, <a href=\"https://www.litime.com/products/48v-100ah-golf-cart-battery-kit\" rel=\"nofollow noopener\" target=\"_blank\">48V 100Ah golf cart kit</a> and "
                 "<a href=\"https://www.litime.com/products/48v-150ah-lithium-golf-cart-utv-battery\" rel=\"nofollow noopener\" target=\"_blank\">48V 150Ah golf cart and UTV battery</a>; "
                 "Renogy, <a href=\"https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery\" rel=\"nofollow noopener\" target=\"_blank\">48V 105Ah golf cart battery</a>. "
                 "We have not test-fitted any of these packs.</p>")

_GOLF_COST_SRC = ("<p class='note'>Sources: lithium prices from the makers' own stores, refreshed {date}. "
                  "Lead-acid set prices checked December 30, 2026: Golf Cart Tire Supply, "
                  "<a href=\"https://www.golfcarttiresupply.com/8-volt-golf-cart-batteries-trojan-battery-8v-170ah-t-875-6-pack-48v/\" rel=\"nofollow noopener\" target=\"_blank\">Trojan T-875 8V 170Ah, 6 pack</a> "
                  "($1,988.95, free LTL freight shipping in the continental US); Golf Cart Garage, "
                  "<a href=\"https://www.golfcartgarage.com/8-volt-golf-cart-batteries-trojan-battery-t-875-8v-170ah-6-pack-48v/\" rel=\"nofollow noopener\" target=\"_blank\">Trojan T-875 8V 170Ah, 6 pack</a> "
                  "($1,649.99, listed in stock, delivered free by freight in 2 to 3 weeks). Neither listing says that its price includes installation or the return of old batteries. "
                  "Kit contents: LiTime's <a href=\"https://www.litime.com/products/48v-100ah-golf-cart-battery-kit\" rel=\"nofollow noopener\" target=\"_blank\">48V 100Ah golf cart kit</a> page "
                  "and Renogy's <a href=\"https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery\" rel=\"nofollow noopener\" target=\"_blank\">48V 105Ah golf cart battery</a> page, checked December 18, 2026.</p>")

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "golf-cart-batteries",
        "card": False,
        "golf_ctx": True,
        "updated": "2026-12-30",
        "title": "48V Golf Cart Lithium Batteries: LiFePO4 Packs Ranked by $/Wh",
        "desc": "Lithium golf cart batteries compared: {golf_desc}discharge ratings, chargers and a cart sizing table. Refreshed {date}.",
        "h1": "Lithium Golf Cart Batteries: 48V Packs Compared by Price per kWh",
        "blurb": "Every 48V lithium golf cart pack in the makers' price feeds, by price per kWh, with discharge ratings, chargers and a sizing table.",
        "lede": "A 48V lithium golf cart battery replaces the six 8V or four 12V lead-acid batteries in a 48V cart with one pack (or a few matching batteries in parallel). {golf_lede} Below: {golf_below}a cart sizing table, which packs are sold for Club Car, EZGO and Yamaha carts, and what changes range. Prices refreshed {date}.",
        "filter": "golf",
        "table_heading": "48V golf cart lithium batteries, ranked by $/Wh",
        "sections": [
            ("48V golf cart packs compared by price per kWh", [
                "<p>Price per kWh is the fair way to compare packs of different sizes: it is the price of one kilowatt-hour of storage, whatever the case. The table adds the two things the price doesn't show, the continuous discharge rating and whether a charger comes in the box.</p>",
                "{golf_pack_table}",
                "<p>Two things to read before the cheapest row wins. First, <b>a pack with a charger in the box is not like-for-like with a bare battery</b>: LiTime's 100Ah kit ships with a 58.4V 18A charger, shunt monitor and hold-down bracket, and Renogy's 105Ah with a 20A charger, while LiTime's single packs don't include one. Second, <b>the continuous discharge rating has to cover the most your controller can draw from the battery</b>, hills included: the ratings run from 60A and 80A on LiTime's 30Ah GC2 packs and 100A on its 100Ah golf cart packs to 210A on Renogy's 105Ah and 300A on LiTime's 150Ah. One LiTime 100Ah listing gives 1C continuous, about 100A, in its product description and 200A in a picture, so size by 100A unless LiTime confirms the higher continuous rating for the exact variant. LiTime's pages also give a power limit, and for an electric cart it is lower than the amps suggest: 2,000W and 3,000W on the 30Ah GC2 packs, 4,000W on the 60Ah and 5,000W on two of the 100Ah listings, or about 39A, 59A, 78A and 98A at 51.2V. The 150Ah's page gives 300A and an output of 7,680, which would be 150A if it means watts. One pack or a parallel set has to meet both limits. If a page seems to contradict itself, ask LiTime before you size it. The <a href=\"/golf-cart-lithium-battery-calculator/\">golf cart lithium battery calculator</a> turns your old lead-acid set and the most your controller can draw from the battery into the Ah and discharge rating to look for. Renogy's own page showed the 105Ah as backordered on December 18, 2026, so check stock before planning around it.</p>",
            ]),
            ("Price range by pack size", [
                "{golf_class_table}",
                "<p>The small 30Ah GC2-format packs are complete 51.2V batteries with the lowest limits in the table above: 60A or 80A continuous, and 2,000W or 3,000W in a cart (about 39A or 59A at 51.2V). One pack or a parallel set has to meet both limits. If a page seems to contradict itself, ask LiTime before you size it. If your cart's sustained draw from the battery is higher than that, look at one pack with a higher continuous rating, or at several GC2 packs of one model in parallel. LiTime's page for its 30Ah GC2 allows up to 8 in parallel and none in series. Most of the packs in this table are LiTime's. For what a full conversion costs against a new lead-acid set, per usable kWh, see <a href=\"/golf-cart-battery-cost/\">golf cart battery cost: 48V lithium vs lead-acid</a>.</p>",
            ]),
            ("Which size fits your cart: voltage first, then amp-hours", [
                "<p>Start with the cart's voltage: count the batteries in the tray and multiply by the volts printed on one. LiTime's golf cart battery guide lists these common sets:</p>",
                "<table><thead><tr><th>Cart system</th><th>Lead-acid set it usually came with</th><th>Lithium to look for</th></tr></thead><tbody>"
                "<tr><td>36V</td><td>Six 6V (also three 12V)</td><td>A 36V pack. This site tracks 48V packs only</td></tr>"
                "<tr><td>48V</td><td>Six 8V, four 12V or eight 6V</td><td>One 48V (51.2V) pack, or several of one model in parallel</td></tr>"
                "<tr><td>72V</td><td>Twelve 6V, nine 8V or six 12V</td><td>A 72V pack, not tracked here</td></tr>"
                "</tbody></table>",
                "<p>Then pick amp-hours for the miles you drive. Vatrer, which sells golf cart packs, publishes these as planning numbers for 48V lithium:</p>",
                "<table><thead><tr><th>48V capacity</th><th>Stored energy</th><th>Planning range</th><th>Vatrer's use case</th></tr></thead><tbody>"
                "<tr><td>60 to 65Ah</td><td class='num'>3.07 to 3.33kWh</td><td class='num'>15 to 25 miles</td><td>Light use, flat routes, 2-seat carts</td></tr>"
                "<tr><td>100Ah</td><td class='num'>5.12kWh</td><td class='num'>25 to 40 miles</td><td>Standard daily use</td></tr>"
                "<tr><td>105Ah</td><td class='num'>5.38kWh</td><td class='num'>30 to 45 miles</td><td>Standard use with extra reserve</td></tr>"
                "<tr><td>150 to 160Ah</td><td class='num'>7.68 to 8.19kWh</td><td class='num'>45 to 65 miles</td><td>Longer range, hills, heavier use</td></tr>"
                "<tr><td>200Ah and up</td><td class='num'>10.24kWh and up</td><td class='num'>65 miles and up</td><td>Heavy-duty, commercial, 6-passenger carts</td></tr>"
                "</tbody></table>",
                "<p>For comparison, LiTime puts a new 48V lead-acid set at 25 to 35 miles and a 36V set at 20 to 25 miles. Treat every range here as a starting point, not a promise: the next section is why.</p>",
            ]),
            ("Will it fit a Club Car, EZGO or Yamaha?", [
                "<p><b>Usually, but the case size, the bracket and the charging path decide it, not the 48V label.</b> Epoch and Vatrer publish which carts each kit is sold for:</p>",
                "<table><thead><tr><th>48V cart</th><th>Epoch 105Ah kit</th><th>Vatrer 105Ah kit</th></tr></thead><tbody>"
                "<tr><td>Club Car Precedent</td><td>Standard kit, Precedent bracket</td><td>Club Car version</td></tr>"
                "<tr><td>Club Car DS</td><td>MINI kit (smaller case), DS bracket</td><td>Club Car version</td></tr>"
                "<tr><td>EZGO TXT</td><td>Standard kit, TXT bracket</td><td>EZGO version</td></tr>"
                "<tr><td>EZGO RXV</td><td>Standard kit, RXV bracket</td><td>EZGO version</td></tr>"
                "<tr><td>Yamaha</td><td>Standard kit, 2007-2010 or 2011+ bracket</td><td>Yamaha version (Drive2, G-Series)</td></tr>"
                "</tbody></table>",
                "<p>LiTime says its 100Ah kit suits \"most 48V golf cart models of Club Car, EZGO, ICON &amp; Yamaha\" but gives no model list, and Renogy's page names no carts. So measure the tray, leave room for the cables to bend, and compare it with the case:</p>",
                "<table><thead><tr><th>Pack</th><th>Case L × W × H (in)</th><th>Weight</th><th>Continuous discharge</th></tr></thead><tbody>"
                "<tr><td>Epoch 105Ah MINI kit</td><td class='num'>15.8 × 11.1 × 10.9</td><td class='num'>99 lb</td><td class='num'>200A</td></tr>"
                "<tr><td>Renogy 105Ah</td><td class='num'>15.55 × 12.99 × 10.63</td><td class='num'>106.92 lb</td><td class='num'>210A</td></tr>"
                "<tr><td>Epoch 105Ah kit</td><td class='num'>18.1 × 13.4 × 9.8</td><td class='num'>99 lb</td><td class='num'>200A</td></tr>"
                "<tr><td>Vatrer 105Ah kit</td><td class='num'>19.69 × 12.52 × 9.61</td><td class='num'>102.5 lb</td><td class='num'>200A</td></tr>"
                "<tr><td>LiTime 150Ah</td><td class='num'>20 × 13 × 10.51</td><td class='num'>137 lb</td><td class='num'>300A</td></tr>"
                "<tr><td>LiTime 100Ah kit</td><td class='num'>20.47 × 10.59 × 8.66</td><td class='num'>~82 lb</td><td class='num'>100A</td></tr>"
                "</tbody></table>",
                "<ul><li><b>Club Car with an onboard computer (OBC):</b> Epoch says an OBC bypass may be needed before the lithium charger can charge the pack.</li>"
                "<li><b>Older Club Car DS:</b> this is the cart to measure twice. A December 13, 2026 review on LiTime's kit page says it \"has not been an easy upgrade\" to a 2001 DS.</li>"
                "<li><b>Lights, horn and USB:</b> they need a 48V to 12V converter. Epoch's kit includes a 25A one, and Vatrer sells a package with one.</li></ul>",
                "<p>The rest of the install, and where it goes wrong, is in <a href=\"/golf-cart-lithium-conversion-mistakes/\">golf cart lithium conversion mistakes</a>.</p>",
                _GOLF_FIT_SRC,
            ]),
            ("What changes range", [
                "<p>LiTime and Vatrer list the same handful of factors:</p>",
                "<ul><li><b>Terrain:</b> hills and soft or rough ground cost more energy per mile than flat paths.</li>"
                "<li><b>Load:</b> passengers, cargo and a heavier cart.</li>"
                "<li><b>Driving:</b> speed and stop-and-go use.</li>"
                "<li><b>Tires:</b> larger tires, lift kits and low tire pressure.</li>"
                "<li><b>Accessories:</b> lights, sound systems and anything else on the pack.</li>"
                "<li><b>Battery age and temperature:</b> an older pack and cold weather both give less.</li></ul>",
                "<p>The math behind any range figure is usable watt-hours divided by watt-hours per mile. Vatrer says many 48V lithium carts use 120 to 160Wh a mile. Using 80% of a 100Ah pack (4,096Wh), the depth this site uses for every 48V sizing page, that is about 26 to 34 miles. If you know what your old lead-acid set gave on a full charge, the calculator uses that instead, which is the most accurate input for your own cart.</p>",
            ]),
            ("Brands this table doesn't rank", [
                "<p>This page only shows prices it can refresh from a maker's own store several times a day, {golf_feeds}. Other makers sell 48V golf cart lithium too, Vatrer among them, but their golf cart packs aren't in a price feed this site reads, so they aren't ranked here rather than shown with a price that could go stale.</p>",
                _GOLF_HUB_SRC,
            ]),
        ],
        "faqs": [
            ("How much is a 48V lithium golf cart battery?",
             "{golf_faq}"),
            ("What size lithium battery do I need for a 48V golf cart?",
             "Vatrer's planning numbers put a 100Ah pack at about 25 to 40 miles and a 150 to 160Ah pack at 45 to 65 miles, with 60 to 65Ah for light use on flat routes. Your terrain, load and tires move those numbers, and the pack's continuous discharge rating must also cover the most your controller draws from the battery. The golf cart calculator on this site works out the amp-hours from your old lead-acid set and the rating from your controller's battery current limit."),
            ("Do lithium golf cart batteries come with a charger?",
             "Some do. When checked on December 18, 2026, LiTime's 48V 100Ah kit included a 58.4V 18A charger and Renogy's 48V 105Ah included a 20A charger, while LiTime's single packs did not. A lead-acid charger is not a substitute: a 48V LiFePO4 pack needs a lithium charge profile that tops out at 58.4V."),
            ("What lithium battery fits a Club Car Precedent or DS?",
             "Epoch sells its 48V 105Ah standard kit with a Precedent bracket (18.1 × 13.4 × 9.8 in) and a smaller MINI kit for the DS (15.8 × 11.1 × 10.9 in). Vatrer lists both carts for its Club Car version. Measure the tray first, and check whether your cart's onboard computer needs a bypass for the lithium charger."),
            ("Can I put a 48V lithium battery in a 36V golf cart?",
             "Not as a drop-in. A 36V cart's controller, motor and charger are built for 36V, so a 36V cart needs a 36V pack unless the whole drive system is being upgraded. Count the batteries in your tray and multiply by the volts on one to confirm which you have."),
        ],
        "related": ["golf-cart-battery-cost", "golf-cart-lithium-battery-calculator",
                    "golf-cart-lithium-conversion-mistakes", "how-to-charge-48v-lifepo4-battery"],
    },
    {
        "slug": "golf-cart-battery-cost",
        "golf_ctx": True,
        "updated": "2026-12-30",
        "title": "How Much Are Golf Cart Batteries? 48V Lithium vs Lead-Acid Cost ({year})",
        "desc": "Golf cart battery cost as of {date}: {golf_cost_desc} six 8V lead-acid sets {lead_lo} to {lead_hi} at two retailers, compared per usable kWh. Refreshed {date}.",
        "h1": "Golf Cart Battery Cost: 48V Lithium vs Lead-Acid, Priced Today",
        "blurb": "What 48V lithium golf cart batteries cost at the makers' stores today, by size, against two retailers' lead-acid set prices per usable kWh.",
        "lede": "{golf_cost_lede} A new set of six 8V lead-acid batteries was listed at <b>{lead_lo} to {lead_hi}</b> at two golf cart retailers when we checked on {lead_checked}. Lithium prices on this page refresh several times a day; the lead-acid prices are dated and don't.",
        "filter": "golf",
        "table_heading": "Every 48V lithium golf cart pack in the makers' stores, ranked by $/Wh",
        "sections": [
            ("Lithium golf cart battery prices by size", [
                "{golf_class_table}",
                "<p>For six 8V 170Ah lead-acid batteries, the forum rule of one third points to about 60Ah of lithium and the energy match to about 100Ah. The 30Ah GC2-format packs hold less and have the lowest limits: 60A or 80A continuous, and 2,000W or 3,000W in a cart (about 39A or 59A at 51.2V) on LiTime's pages. One pack or a parallel set has to meet both limits. If a page seems to contradict itself, ask LiTime before you size it. A cart whose sustained draw from the battery is higher than one can give needs a single pack with a higher continuous rating, or several GC2 packs of one model in parallel. Each pack's discharge rating, warranty and whether a charger is in the box are on the <a href=\"/golf-cart-batteries/\">48V lithium golf cart batteries</a> page.</p>",
            ]),
            ("Lithium vs lead-acid: cost per usable kWh", [
                "<p>The sticker prices aren't comparable on their own, because the two chemistries give up different shares of their label capacity. Deep-cycle lead-acid is normally run to about half depth to protect its life, while a LiFePO4 pack is counted here at 80%, the same assumptions the <a href=\"/golf-cart-lithium-battery-calculator/\">golf cart lithium battery calculator</a> uses. Dividing price by usable energy:</p>",
                "{golf_vs_lead_table}",
                "<p>{golf_vs_lead_line} This compares purchase price only. It doesn't count how many years each set lasts, watering and maintenance, or shipping on the lithium side, because we don't have a dated, neutral source for those to put a number on.</p>",
            ]),
            ("What the battery price leaves out", [
                "<ul><li><b>A lithium charger.</b> A lead-acid charger isn't a substitute: a 48V LiFePO4 pack needs a lithium profile that tops out at 58.4V. When checked on December 18, 2026, LiTime's 48V 100Ah kit and Renogy's 48V 105Ah included one; LiTime's single packs didn't.</li>"
                "<li><b>A hold-down.</b> One lithium pack is much lighter than the set it replaces and needs its own bracket or strap. LiTime's kit includes a hold-down bracket.</li>"
                "<li><b>A 48V to 12V converter</b> if lights, horn or USB outlets ran off part of the old set. LiTime's kit page doesn't list one.</li>"
                "<li><b>Cables and a main fuse or breaker</b>, and on some Club Car models a way around the onboard charging computer. The <a href=\"/golf-cart-lithium-conversion-mistakes/\">conversion mistakes</a> guide covers both.</li>"
                "<li><b>Installation labor.</b> We have no dated, neutral source for shop rates, so it isn't priced here; ask a local cart shop for a quote that names the parts above.</li></ul>",
                _GOLF_COST_SRC,
            ]),
        ],
        "faqs": [
            ("How much are golf cart batteries?",
             "{golf_cost_faq}"),
            ("How much are lithium golf cart batteries?",
             "{golf_cost_li_faq}"),
            ("Is lithium cheaper than lead-acid for a golf cart?",
             "{golf_vs_lead_faq}"),
            ("Does a lithium golf cart battery price include the charger?",
             "Sometimes. When checked on December 18, 2026, LiTime's 48V 100Ah kit included a 58.4V 18A charger, a shunt monitor and a hold-down bracket, and Renogy's 48V 105Ah included a 20A charger. LiTime's single packs did not, so add a LiFePO4 charger to those prices."),
        ],
        "related": ["golf-cart-batteries", "golf-cart-lithium-battery-calculator",
                    "golf-cart-lithium-conversion-mistakes", "how-to-charge-48v-lifepo4-battery"],
    },
]

# Golf cart winter storage (2026-12-19). Built from the Test portfolio
# persona page pain 24 (audience research 2026-12-19). Every maker figure
# below was read from the maker's own page or manual on December 19, 2026
# and is labeled as dated context; forum quotes are verbatim with dates.
# No hands-on testing is claimed.
_WINTER_SRC = ("<p class='note'>Sources, checked December 19, 2026: "
               "<a href=\"https://evolutionelectricvehicle.com/wp-content/uploads/2025/10/Classic-Series-OWNERS-MANUAL.pdf\" rel=\"nofollow noopener\">Evolution Classic Series owner's manual (version 202505, PDF)</a>; "
               "<a href=\"https://alliedlithium.com/blogs/news/best-practices-for-allied-lithium-commercial-battery-for-golf-carts\" rel=\"nofollow noopener\">Allied Lithium, best practices for golf carts</a>, "
               "<a href=\"https://alliedlithium.com/blogs/news/maintaining-a-maintenance-free-battery\" rel=\"nofollow noopener\">Allied, maintaining a maintenance-free battery</a> and "
               "<a href=\"https://alliedlithium.com/blogs/news/your-golf-cart-doesnt-have-to-hibernate-all-winter\" rel=\"nofollow noopener\">Allied, winter post (October 16, 2026)</a>; "
               "<a href=\"https://www.buggiesunlimited.com/golfcart/instructions/universal/GTW/EcoBattery_Gen3_User_Manual.pdf\" rel=\"nofollow noopener\">Eco Battery Gen3 user manual rev 1 (PDF)</a>; "
               "<a href=\"https://cdn.acenda.com/swift/v1/cartmart/images/bucket/files/ROY_POW_USER_MANUAL.pdf\" rel=\"nofollow noopener\">RoyPow golf cart battery user manual (PDF)</a>; "
               "<a href=\"https://www.epochbatteries.com/pages/winter-storage-tips\" rel=\"nofollow noopener\">Epoch, how to store lithium batteries for winter (November 18, 2024, updated for 2026 manuals)</a>; "
               "<a href=\"https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery\" rel=\"nofollow noopener\">LiTime 48V 100Ah golf cart battery page and manual</a>; "
               "<a href=\"https://www.vatrerpower.com/pages/user-guides\" rel=\"nofollow noopener\">Vatrer LiFePO4 battery user guide</a>. "
               "Forum threads: <a href=\"https://buggiesgonewild.com/showthread.php?p=2007522\" rel=\"nofollow noopener\">Buggies Gone Wild, Storing lithium batteries (December 2024)</a>; "
               "<a href=\"https://www.buggiesgonewild.com/showthread.php?p=2015356\" rel=\"nofollow noopener\">Buggies Gone Wild, Lithium battery at 2nd home (March 2025)</a>; "
               "<a href=\"https://www.buggiesgonewild.com/showthread.php?t=202443\" rel=\"nofollow noopener\">Buggies Gone Wild, Winter charging Evolution D5/D6 (January 2026)</a>; "
               "<a href=\"https://cartaholics.com/threads/storing-a-lithium-48v-cart-over-winter.26179/\" rel=\"nofollow noopener\">Cartaholics, Storing a lithium 48v cart over winter (August 2025 to March 2026)</a>; "
               "<a href=\"https://diysolarforum.com/threads/lfp-battery-charger-system-keeps-topping-off-the-battery.105999/\" rel=\"nofollow noopener\">DIY Solar Forum, LFP battery/charger keeps topping off (June 2025)</a>.</p>")

GUIDES["48vlifepo4battery.com"] += [
    {
        "slug": "golf-cart-lithium-winter-storage",
        "updated": "2026-12-19",
        "title": "Lithium Golf Cart Winter Storage: Plugged In or Disconnected?",
        "desc": "How to store a lithium golf cart for winter: cold storage is fine, cold charging is not. What Evolution, Allied, Eco Battery, RoyPow, Epoch, LiTime and Vatrer say about charge level, chargers and disconnecting.",
        "h1": "Storing a Lithium Golf Cart for Winter: Plugged In or Disconnected?",
        "blurb": "Cold storage is fine, cold charging is not. What seven makers say about charge level, leaving the charger on, and the parasitic drain that kills packs over winter.",
        "lede": "Short answer: <b>a LiFePO4 golf cart battery can sit through a freezing winter; it just must not be charged below 32&deg;F.</b> For most carts the safe plan is to charge it, switch the battery off or disconnect it so nothing in the cart can drain it, keep it out of deep cold (most makers rate 1-month storage down to about -4&deg;F, long-term storage at 32&deg;F and up), and check it every 1 to 3 months. Leaving it on the charger is the one point where makers split: Evolution's own manual says to keep the cart plugged in all winter, while Allied and Eco Battery say to unplug. The real winter killer is not cold. It is a small drain in the cart that runs the pack flat while you are away. The live table below lists the {n} 48V golf cart packs we track, from <b>${minppw}/Wh</b> today.",
        "filter": "golf",
        "table_heading": "48V golf cart lithium packs, ranked by $/Wh",
        "sections": [
            ("Cold storage is fine. Cold charging is not.", [
                "<p>This is the most common mix-up. In a December 2024 Buggies Gone Wild thread, an owner with carts in an unheated shed wrote that a dealer told him <i>\"if a lithium battery goes below 32 degrees, the battery is toast\"</i> and that buyers <i>\"need to store it in a heated building.\"</i> The replies were blunt: <i>\"Don't charge them when they are 32* or below. They handle sub-freezing fine\"</i> (InvalidUsername, 2024-12-09), and <i>\"Storing when cold is ok. Charging below 32 degF is bad\"</i> (Volt_Ampere, same day).</p>",
                "<p>The makers' own numbers agree. Charging below freezing plates lithium metal in the cells and costs capacity for good, which is why the battery's management system (BMS) blocks it. Storage and discharge go lower:</p>",
                "<table><thead><tr><th>Maker (document)</th><th>Charging</th><th>Driving (discharge)</th><th>Storage</th></tr></thead><tbody>"
                "<tr><td>LiTime 48V 100Ah golf cart</td><td>Cuts off below 32&deg;F, resumes at 41&deg;F</td><td>Down to -4&deg;F</td><td>14&deg;F to 122&deg;F</td></tr>"
                "<tr><td>RoyPow golf cart manual</td><td>32&deg;F to 131&deg;F</td><td>-4&deg;F to 131&deg;F</td><td>32&deg;F to 95&deg;F for a year; -4&deg;F to 113&deg;F for a month</td></tr>"
                "<tr><td>Eco Battery Gen3 manual</td><td>Not below 32&deg;F (internal 34&deg;F), regen braking included</td><td>Down to -4&deg;F, then it shuts down</td><td>Remove the battery if the cart will sit below -4&deg;F</td></tr>"
                "<tr><td>Epoch Big Box golf kits</td><td>Not below 32&deg;F; start at 41&deg;F</td><td>Down to 14&deg;F</td><td>32&deg;F to 95&deg;F for 12 months; -4&deg;F to 131&deg;F for a month</td></tr>"
                "<tr><td>Vatrer user guide</td><td>Pre-warm above 32&deg;F unless self-heated</td><td>No high current below 14&deg;F</td><td>32&deg;F to 77&deg;F; never below 14&deg;F</td></tr>"
                "</tbody></table>",
                "<p>Two things follow. First, a pack that spends a few weeks at 10&deg;F in a shed is inside most makers' short-term limits, but a whole winter well below freezing is outside the long-term ranges several of them print. If your shed sees -20&deg;F, the Eco Battery advice (take the pack inside) is the safe one. Second, regenerative braking is charging. Eco Battery's manual says not to drive a regen cart when the overnight low is under 32&deg;F, because the pack may go into protection and some carts then throw brake faults.</p>",
            ]),
            ("Plugged in or disconnected: what each maker says", [
                "<p>Owners get conflicting advice because the makers genuinely disagree. These are their own instructions, read on December 19, 2026. Your battery's manual wins over this table.</p>",
                "<table><thead><tr><th>Maker</th><th>Charge level for storage</th><th>Charger during storage</th><th>How often to check</th></tr></thead><tbody>"
                "<tr><td>Evolution (Classic Series cart manual)</td><td>Never store fully discharged</td><td>Keep the cart plugged in for the whole storage period</td><td>If disconnected instead, charge to full every 1 to 3 months</td></tr>"
                "<tr><td>Allied Lithium</td><td>100%, then power button off; one Allied post says 50% and fully disconnected for 8+ weeks</td><td>Unplug once the charger shows green</td><td>Boost below 60%; never let it fall below 20%</td></tr>"
                "<tr><td>Eco Battery (Gen3)</td><td>Above 50%</td><td>Unplug if unused for more than 15 days, then power off</td><td>Charge at least every 6 months; full charge after storage</td></tr>"
                "<tr><td>RoyPow</td><td>Keep above 60%, power off</td><td>Not stated</td><td>Charge again every 3 months</td></tr>"
                "<tr><td>Epoch Big Box kits</td><td>60% to 90%</td><td>Unplug; switch the case switch and dash remote off</td><td>At least every 3 months</td></tr>"
                "<tr><td>LiTime</td><td>30% to 50% (manual), about 50% (FAQ)</td><td>Disconnect the charger once fully charged</td><td>Maintenance every 3 months</td></tr>"
                "<tr><td>Vatrer</td><td>30% to 50%; 80% to 100% if stored over 6 months</td><td>No prolonged float charging</td><td>Monthly for 1 to 3 months; every 2 to 3 months beyond</td></tr>"
                "</tbody></table>",
                "<p>Where they agree: never put a pack away empty, switch the battery off if it has a power button, and top it up on a schedule. Where they disagree is the charger. If your cart came with its battery (an Evolution, for example), follow the cart maker, since the charger and BMS were set up to work together. For an aftermarket conversion pack, the battery maker's manual governs, and most of them say unplug. Either way, a charger left on through the winter is only safe if the battery is warm enough to accept a charge when the charger wakes up, or the BMS correctly refuses it.</p>",
            ]),
            ("The real winter killer: parasitic drain", [
                "<p>Packs that die over winter usually die flat, not frozen. In March 2025 an owner with a LiTime 51.2V pack at a lake house wrote: <i>\"I have been leaving it unplugged when we leave (fully charged) but every time we come back it's completely dead.\"</i> A sound bar and the cart's own electronics were enough. Another owner, with an Allied 48V set, left the cart in TOW for about three months, a switch that is <i>\"supposed to disconnect the batteries, but either the BMS or golf cart computer was enough to run them down, and it was dead when I got back\"</i> (DIY Solar Forum, 2025-06-05).</p>",
                "<p>The usual drains are the 48V-to-12V converter for lights and radios, the controller and onboard computer, a state-of-charge meter, and a Bluetooth module in the battery itself. A LiTime pack with no power button keeps its BMS awake. What actually stops the drain:</p>",
                "<ul><li><b>The battery's power button or remote switch</b>, if it has one. One owner wrote that when he travels he turns his off, and <i>\"When turned back on it's at least 98%.\"</i> Epoch notes that a power button cuts the battery's own standby draw but is not full isolation.</li>"
                "<li><b>Disconnecting the main cable</b> (insulate the loose end) or fitting a battery disconnect switch or solenoid. Allied sells solenoids for exactly this, which it calls <i>\"very effective for long-term snowbird storage.\"</i></li>"
                "<li><b>Unhooking the 12V converter</b> from the pack, since accessories run through it even with the key off.</li></ul>",
                "<p>With the drain gone, LiFePO4 barely self-discharges. RoyPow rates its packs at up to 3% a month. A Buggies Gone Wild member who stored his cart all summer at half charge with everything disconnected found it <i>\"at the same SOC when I returned.\"</i></p>",
            ]),
            ("What owners found after a winter", [
                "<p>The clearest case is a Cartaholics thread. An owner with an Evolution D5 Maverick under a carport in western North Carolina asked in August 2025 whether he could leave it six months. He followed an Evolution video (<i>\"they recommend disconnecting the battery after a full charge\"</i>), then reported on January 31, 2026, with <i>\"5 degrees overnight,\"</i> that he had <i>\"no confidence that it will be ok.\"</i> On March 24, 2026: <i>\"after connecting the battery leads back up after 6 months the battery is still at 100%.\"</i> A member cautioned that the gauge likely read 100% only because the BMS had seen no current, and advised a full charge to re-sync it. The charger started right away and finished within the hour, so very little had drained.</p>",
                "<p>The other common surprise is weak performance in a cold garage. In a January 2026 thread about Evolution D5 and D6 carts, one owner wrote that at <i>\"86%\"</i> and 33&deg;F <i>\"the main relay won't pull in. Just chatters.\"</i> Another owner in the Northeast said his cart <i>\"wont drive above like 10 miles per hour in the cold due to the BMS.\"</i> That is the BMS limiting current in the cold, not a dead pack. The first owner warmed the battery with two 100W bulbs beside the case until it would discharge again. The safer habit is to let the cart warm up on its own before driving, and to check the BMS app if it has one.</p>",
            ]),
            ("Which plan fits your cart", [
                "<table><thead><tr><th>Your situation</th><th>Plan</th></tr></thead><tbody>"
                "<tr><td>Heated or attached garage that stays above about 35&deg;F, cart used now and then</td><td>Leaving it on a lithium charger is reasonable if your manual allows it (one owner in January 2026: <i>\"As long a garage stays above 35 or so, you should be fine.\"</i>). Otherwise charge, unplug, power off, and top up monthly.</td></tr>"
                "<tr><td>Unheated shed or carport, you are home all winter</td><td>Charge to your maker's storage level, power the battery off or disconnect it, unhook the 12V converter. Top up only on a day the pack is above 32&deg;F (41&deg;F for packs that resume at 41&deg;F).</td></tr>"
                "<tr><td>Second home with no one around and no power to rely on</td><td>Charge, power off, and break the circuit with a disconnect switch or by lifting the main cable. A charger cannot help a pack that is too cold to accept charge.</td></tr>"
                "<tr><td>Deep cold, regularly below about -4&deg;F</td><td>Take the battery inside, as Eco Battery's manual says, or plan on a self-heating pack next time (see the <a href=\"/heated-batteries/\">heated 48V batteries</a> list).</td></tr>"
                "<tr><td>You need to charge in a cold garage all winter</td><td>Only a self-heating pack charges safely below freezing. Low-temperature cutoff protects the cells but simply refuses the charge.</td></tr>"
                "</tbody></table>",
                "<p>Some owners use a Wi-Fi outlet to run the charger for a few hours once a month instead of leaving it on. That only works if the battery is above its charge cutoff at that time, so schedule it for midday on a mild day.</p>",
            ]),
            ("Spring: waking the pack and the first charge", [
                "<p>Before the first drive, reconnect with the key off, then give the pack a full charge on its own lithium charger. Eco Battery's manual says to fully charge after long storage <i>\"regardless of SOC displayed,\"</i> because the gauge drifts and a full charge re-calibrates it. If the cart is dead and the charger does not start, the BMS may be asleep rather than the cells being empty. Eco Battery packs exit Power Save Mode with a press of the remote wake-up or power button; LiTime packs that were switched off are turned back on by connecting the charger. Wait until the pack has warmed above freezing before you plug in.</p>",
                "<p>If it still will not take a charge, the 12V guide on <a href=\"https://12vlifepo4battery.com/lifepo4-battery-wont-charge-bms/\">waking a LiFePO4 battery after a BMS shutdown</a> walks through the safe order of checks, and the <a href=\"https://12vlifepo4battery.com/lifepo4-cold-weather-charging/\">cold-weather charging guide</a> explains what the low-temperature cutoff does. The charger settings a 48V pack needs (58.4V cap, no equalization) are in the <a href=\"/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>. Still on lead-acid habits? The <a href=\"/golf-cart-lithium-conversion-mistakes/\">conversion mistakes</a> guide covers the charger and cold-garage traps, and the <a href=\"/golf-cart-batteries/\">48V golf cart batteries</a> page lists every pack we track.</p>",
                _WINTER_SRC,
            ]),
        ],
        "faqs": [
            ("Can I leave my lithium golf cart plugged in all winter?",
             "It depends on the maker. Evolution's Classic Series owner's manual says to keep the cart plugged in for the whole storage period. Allied and Eco Battery say to unplug once charged and power the battery off, and LiTime says to disconnect the charger once the pack is full. Follow your battery's manual; if it says unplug, charge, switch off or disconnect, and top up every 1 to 3 months."),
            ("Will freezing temperatures damage a lithium golf cart battery?",
             "Not in storage. LiFePO4 packs can sit below freezing; most golf cart makers rate short storage down to about -4F and long-term storage at 32F and up. What damages them is charging below 32F, which the BMS normally blocks, and regenerative braking counts as charging."),
            ("What charge level should I store a lithium golf cart battery at?",
             "Makers range from 30 to 50 percent (LiTime, Vatrer) to above 50 or 60 percent (Eco Battery, RoyPow), 60 to 90 percent (Epoch) or a full charge (Allied, Evolution). All of them agree on one point: never store it empty."),
            ("Why is my lithium golf cart battery dead after winter?",
             "Usually a parasitic drain, such as the 12V converter, the controller, a gauge or the battery's own Bluetooth module, ran it down while it sat. TOW mode does not always stop it. Switch the battery off or disconnect the main cable before storage, then give it a full charge in spring once it is above freezing."),
            ("Why won't my lithium golf cart move in the cold?",
             "The BMS limits current when the cells are cold, so the cart may crawl or the main relay may chatter even at a high state of charge. Let the battery warm up before driving. Packs still discharge down to about -4F on most makers' specs."),
        ],
        "related": ["golf-cart-batteries", "golf-cart-lithium-conversion-mistakes", "golf-cart-lithium-battery-calculator", "how-to-charge-48v-lifepo4-battery"],
    },
]


# ---------- Dec 22, 2026: 12V runtime pages folded into capacity pages ----------
from content_runtime_matrix import hub_section as _rt_hub_section
_FOLDED = {"how-long-will-12v-100ah-run-a-fridge": "12v-100ah-lifepo4-battery",
           "how-long-will-12v-100ah-run-starlink-mini": "12v-100ah-lifepo4-battery",
           "how-long-will-a-12v-lifepo4-battery-run": "battery-runtime-calculator"}
_g12 = GUIDES["12vlifepo4battery.com"]
_fridge = next(g for g in _g12 if g["slug"] == "how-long-will-12v-100ah-run-a-fridge")
# The hand-written fridge guide's sections render on the 12V 100Ah page.
FRIDGE_FOLDED = {"sections": _fridge["sections"], "faqs": _fridge.get("faqs", [])}
_g12.remove(_fridge)
for _site_guides in GUIDES.values():
    for _g in _site_guides:
        if _g.get("related"):
            _rel = [_FOLDED.get(r, r) for r in _g["related"]]
            _g["related"] = [r for i, r in enumerate(_rel) if r != _g["slug"] and r not in _rel[:i]]
        if _g["slug"] == "battery-runtime-calculator":
            _g["sections"] = list(_g["sections"]) + [
                ("Runtime table for eight common loads", [_rt_hub_section()])]

# Fill ({year}) in titles here so every page gets it, whatever its table filter.
_TITLE_YEAR = title_year()
for _site_guides in GUIDES.values():
    for _g in _site_guides:
        _g["title"] = _g["title"].replace("{year}", _TITLE_YEAR)
