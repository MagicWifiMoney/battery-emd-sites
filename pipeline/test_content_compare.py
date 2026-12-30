"""Comparison pages, live picks and sitemap rules (added 2026-12-28).

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import contextlib
import io
import json
import re
import unittest
from pathlib import Path
from unittest import mock

import build_sites as b
import content_compare as c

SITES = Path(__file__).resolve().parent.parent / "sites"
NEW = {
    c.D12: ["litime-vs-redodo", "is-battle-born-worth-it", "best-12v-lifepo4-battery", "kayak-fish-finder-battery",
            "lifepo4-tested-vs-rated-capacity"],
    c.D24: ["24v-battery-for-80-lb-trolling-motor", "24v-vs-36v-trolling-motor-battery"],
    c.D48: ["best-48v-lifepo4-battery", "36v-vs-48v-golf-cart-battery"],
    c.RACK: ["eg4-vs-sok-vs-ruixu-vs-eco-worthy", "vatrer-vs-eco-worthy-server-rack-battery", "server-rack-vs-wall-mount-battery"],
}


def bat(title, price, ah, volts=12.8, **k):
    wh = k.pop("wh", ah * volts)
    return {"title": title, "price": price, "ah": ah, "voltage": volts, "wh": wh, "price_per_wh": price / wh,
            "brand": k.pop("brand", "Acme"), "available": k.pop("available", True), "type": "bare-battery",
            "url": "https://example.com/" + re.sub(r"\W+", "-", title.lower()), "compare_at": None, **k}


class InStock(unittest.TestCase):
    """What a page calls the cheapest has to be something a reader can order."""
    ROWS = [bat("Acme 24V 100Ah Sold Out", 100, 100, 25.6, available=False), bat("Acme 24V 50Ah", 200, 50, 25.6),
            bat("Acme 24V 60Ah", 300, 60, 25.6), bat("Acme 24V 100Ah", 450, 100, 25.6), bat("Acme 24V 200Ah", 950, 200, 25.6)]
    SITE = {"domain": c.D24}

    def test_copy_and_stats_never_call_a_sold_out_battery_cheapest(self):
        ctx = b.guide_ctx(self.ROWS, self.ROWS, "today")
        self.assertNotIn("Sold Out", ctx["cheap_title"] + ctx["acme_cheap_title"])
        self.assertEqual(ctx["minprice"], b.money(200))
        self.assertNotIn("$100 to", b.stats_html(self.ROWS))

    def test_picks_say_when_a_cheaper_one_is_sold_out(self):
        self.assertIn("Check stock", b.verdict_html(self.SITE, self.ROWS))
        self.assertNotIn("Check stock", b.verdict_html(self.SITE, self.ROWS[1:]))

    def test_trolling_guides_do_not_pick_a_battery_under_the_motor_draw(self):
        self.assertIn("24V 50Ah", b.verdict_html(self.SITE, self.ROWS))
        self.assertNotIn("24V 50Ah", b.verdict_html(self.SITE, self.ROWS, min_ah=60))

    def test_golf_pages_do_not_warn_about_inverters(self):
        for slug in ("golf-cart-batteries", "36v-vs-48v-golf-cart-battery", "golf-cart-battery-cost"):
            self.assertNotIn("your inverter needs", b.verdict_html({"domain": c.D48}, self.ROWS, slug=slug))


class Picks(unittest.TestCase):
    def setUp(self):
        self.saved = dict(c.POOLS), c.H
        c.setup(vars(b), {"12v": [
            bat("Acme 12V 100Ah Battery", 250, 100),
            bat("Acme 12V 100Ah Bluetooth Battery with Low-Temp Protection", 250, 100),
            bat("Acme 12V 100Ah Self-Heating Battery", 300, 100),
            bat("Acme 12V 100Ah Sold Out Battery", 100, 100, available=False),
            bat("Acme 12V 100Ah Conversion Kit", 120, 100),
            bat("Acme 2 X 12V 100Ah Battery", 150, 100, wh=2560),
            bat("Acme 12V 300Ah Battery", 480, 300),
        ]})

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H = self.saved[1]

    def test_picks_skip_sold_out_kits_and_multipacks(self):
        got = {p["title"] for p in c.rows("12v")}
        self.assertEqual(len(got), 4)
        self.assertFalse([t for t in got if re.search(r"Sold Out|Kit|2 X", t)])

    def test_same_price_goes_to_the_battery_with_more_features(self):
        self.assertIn("Bluetooth", c.cheapest("12v", 95, 105)["title"])

    def test_budget_pick_never_goes_over_budget(self):
        self.assertEqual(c.biggest("12v", cap=500)["ah"], 300)
        self.assertEqual(c.biggest("12v", cap=479)["ah"], 100)
        self.assertIsNone(c.biggest("12v", cap=200))

    def test_every_price_in_a_table_can_be_hidden_when_stale(self):
        html = c.budget_ladder("12v", (260, 500), "12V battery")
        stripped = re.sub(r'<span class="pricedata">.*?</span>', "", html)
        self.assertNotRegex(re.sub(r"Under \$[\d,]+", "", stripped), r"\$\d")


    def test_an_empty_catalog_never_breaks_the_build(self):
        c.setup(vars(b), {"12v": []})
        blocks = [f for g in (x for gs in b.GUIDES.values() for x in gs) for f in
                  [g["lede"]] + [y for _, bl in g.get("sections", []) for y in bl] + [a for _, a in g.get("faqs", [])]
                  if callable(f)] + [f for t in (c.EXTRA_TABLES, c.LEAD_TABLES) for v in t.values() for f in v]
        self.assertGreater(len(blocks), 25)
        for f in blocks:
            self.assertIsInstance(c.render(f), str)


class SeriesTrueCost(unittest.TestCase):
    """The 4 x 12V vs 48V table (golf cart calculator page)."""
    ECO = next(u for u, s in c.SERIES_SPECS.items() if s[2])
    LT_GOLF = "https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery"
    RENOGY = "https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery"

    def setUp(self):
        self.saved = dict(c.POOLS), c.H
        c.setup(vars(b), {
            "12v": [bat("Acme 12V 100Ah Unrated", 150, 100), bat("Eco 12V 100Ah", 200, 100, url=self.ECO)],
            "48v": [bat("Acme 48V 100Ah Unrated", 500, 100, 51.2), bat("LiTime 48V 100Ah Golf Cart", 1000, 100, 51.2, url=self.LT_GOLF),
                    bat("Renogy Golf Cart 48V 105Ah", 1500, 105, 51.2, url=self.RENOGY)]})

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H = self.saved[1]

    def test_only_batteries_with_a_rating_on_record_are_compared(self):
        html = c.series_true_cost()
        self.assertNotIn("Unrated", html)
        self.assertIn("210A", html)

    def test_true_cost_adds_the_parts_and_the_charger(self):
        html = c.series_true_cost()
        string = 4 * 200 + c._parts_cost() + c.SERIES_PARTS["charger"][1]
        self.assertIn(b.money(string), html)
        self.assertIn(b.money(1500), html)  # Renogy ships with a charger
        self.assertIn("Comes with one", html)

    def test_prices_hide_when_stale_and_no_em_dash(self):
        html = c.series_true_cost() + c.series_bms_note()
        stripped = re.sub(r'<(span|p) class="(?:note )?pricedata">.*?</\1>', "", html, flags=re.S)
        self.assertNotRegex(stripped, "comes to|against <|rises from|best case")  # a sentence about prices goes as a whole
        self.assertIn("The string also has to be looked after", stripped)
        stripped = re.sub(r"\$\d+\.\d\d\b", "", stripped)  # the dated parts prices in the source note
        stripped = stripped.replace("$40 to $90", "")  # the thread's estimate range, labelled as one
        self.assertNotRegex(stripped, r"\$\d")
        self.assertNotIn("\u2014", html)

    def test_no_rated_string_means_no_table(self):
        c.POOLS["12v"] = [bat("Acme 12V 100Ah Unrated", 150, 100)]
        self.assertEqual(c.series_true_cost(), c.NO_STOCK)


class ChargingCards(unittest.TestCase):
    """Device settings cards, converter fixes and DC-DC sizing (Dec 28, 2026)."""
    BLOCKS = [c.VICTRON_MPPT_CARD, c.VICTRON_BSC_CARD, c.RENOGY_ROVER_CARD, c.RENOGY_WANDERER_CARD, c.WFCO_CARD,
              c.PD_CARD, c.CONVERTER_DIAG, c.DCDC_TABLE, c.EG4_CARD, c.GROWATT_CARD, c.CONTROLLERS_48V]

    def guide(self, dom, slug):
        return next(g for g in c.GUIDES[dom] if g["slug"] == slug)

    def test_every_table_is_closed_and_cites_a_dated_source(self):
        for blk in self.BLOCKS:
            self.assertEqual(blk.count("<table>"), blk.count("</table>"))
            self.assertIn(f"read {c.CHARGE_CHECKED}", blk)
            self.assertIn('rel="nofollow noopener"', blk)

    def test_no_em_dash_and_unknowns_use_the_stated_wording(self):
        for blk in self.BLOCKS:
            self.assertNotIn("\u2014", blk)
        self.assertEqual(c.NS, "Not stated in the maker's published guidance (checked Dec 28, 2026)")
        self.assertIn(c.NS, c.EG4_CARD)

    def test_sections_land_on_the_right_guides(self):
        heads = [h for h, _ in self.guide(c.D12, "12v-lifepo4-charging-guide")["sections"]]
        for h, _ in c.CHARGE_12V_SECTIONS:
            self.assertIn(h, heads)
        self.assertLess(heads.index(c.CHARGE_12V_SECTIONS[0][0]), next(i for i, h in enumerate(heads) if h.startswith("Charge times")))
        heads48 = [h for h, _ in self.guide(c.D48, "how-to-charge-48v-lifepo4-battery")["sections"]]
        self.assertIn(c.CHARGE_48V_SECTIONS[0][0], heads48)
        self.assertIn("What to set on your device", [h for h, _ in self.guide(c.D24, "charging-24v-lifepo4-battery")["sections"]])

    def test_community_report_is_labelled(self):
        self.assertIn("<i>Community-reported:</i>", c.CONVERTER_DIAG)


class CompatibilityMatrix(unittest.TestCase):
    """Two-sided closed-loop matrix on the rack site (Dec 28, 2026)."""
    import content_guides as g

    def test_every_cell_has_a_known_class_and_a_source_link(self):
        g = self.g
        classes = {g.MX_BOTH, g.MX_BAT, g.MX_INV, g.MX_OPEN}
        html = g.matrix_html()
        rows = re.findall(r"<tr>(.*?)</tr>", html.split("<tbody>")[1].split("</tbody>")[0])
        self.assertEqual(len(rows), len(g.MX_INVERTERS))
        for r in rows:
            cells = re.findall(r"<td>(.*?)</td>", r)[1:]
            self.assertEqual(len(cells), len(g.MX_ROWS))
            for cell in cells:
                self.assertRegex(cell, r'<a href="https?://')
                self.assertTrue(any(k in cell for k in classes) or cell.startswith("Not stated in"), cell)
        for _, src, cells in g.MX_ROWS:
            for inv, (cls, _, extra) in cells.items():
                self.assertIn(inv, g.MX_INVERTERS)
                self.assertIn(cls, classes)
                for k in src + extra:
                    self.assertIn(k, g.MX_SRC)

    def test_the_eg4_sol_ark_asymmetry_is_shown(self):
        g = self.g
        eg4 = dict((n, cells) for n, _, cells in g.MX_ROWS)["EG4 LifePower4 V2/V3 and LL-S"]
        self.assertEqual(eg4["Sol-Ark"][0], g.MX_BAT)
        self.assertEqual(eg4["Growatt"][0], g.MX_BOTH)
        self.assertIn("has not been certified", "".join(g._MATRIX_SECTION[1][2:4]))

    def test_matrix_replaces_the_one_sided_table(self):
        guide = next(x for x in self.g.GUIDES[c.RACK] if x["slug"] == "inverter-compatibility")
        heads = [h for h, _ in guide["sections"]]
        self.assertIn(self.g._MATRIX_SECTION[0], heads)
        self.assertNotIn("Which inverters each rack brand names (sourced, dated)", heads)
        self.assertIn("What the error codes mean", heads)
        self.assertNotIn("\u2014", "".join(str(x) for _, bl in [self.g._MATRIX_SECTION, self.g._PROTOCOL_SECTION] for x in bl))


class Tier2Tables(unittest.TestCase):
    """CPAP nights, trolling grid, runtime matrix, lead-acid swap, SoC range and BMS table (Dec 29, 2026)."""
    SECTIONS = [c.RUNTIME_MATRIX_SECTION, *c.CPAP_SECTIONS, *c.BMS_SECTIONS, *c.SOC_SECTIONS, c.LEAD_SECTION]

    def setUp(self):
        self.saved = dict(c.POOLS), c.H
        c.setup(vars(b), {"12v": [bat("Acme 12V 100Ah", 250, 100), bat("Acme 12V 200Ah", 450, 200),
                                  bat("Acme 12V 300Ah", 600, 300), bat("Acme 12V 314Ah", 500, 314)]})

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H = self.saved[1]

    def html(self):
        return "".join(c.render(x) if callable(x) else x for _, bl in self.SECTIONS for x in bl) + c.trolling_section()

    def guide(self, slug):
        return next(g for g in c.GUIDES[c.D12] if g["slug"] == slug)

    def test_runtime_matrix_is_the_stated_arithmetic(self):
        self.assertAlmostEqual(c._usable(100), 1088)
        html = c.runtime_matrix()
        self.assertIn("1,088 Wh", html)
        self.assertIn("138A", html)  # 1,500W through an inverter at 12.8V
        self.assertIn(f"{1088 * .85 / 500:.1f} h", html)
        self.assertIn("None open for orders", html)  # no 400Ah in this catalog

    def test_cpap_nights_come_from_resmed_amps(self):
        self.assertAlmostEqual(c.cpap_wh(0.93), 89.28)
        self.assertAlmostEqual(c.cpap_nights(100, c.cpap_wh(3.66), "dc"), 1088 / (3.66 * 96))
        self.assertAlmostEqual(c.cpap_nights(100, c.cpap_wh(3.66), "ac"), 1088 * .85 / (3.66 * 96))
        nights = c.cpap_nights_table("dc")
        self.assertNotIn("DreamStation", nights)  # no maker figure, so no nights
        self.assertIn("Not stated", c.cpap_wh_table())

    def test_cpap_page_stays_editorial_only(self):
        g = self.guide("12v-battery-for-cpap")
        self.assertTrue(g["editorial_only"])
        self.assertNotIn("filter", g)
        self.assertIn("Do not change treatment settings", "".join(x for _, bl in g["sections"] for x in bl if isinstance(x, str)))

    def test_trolling_bms_check_flags_the_short_battery(self):
        grid = c.trolling_grid()
        self.assertIn("6A short", grid)  # 80 lb at 56A against a 50A battery
        self.assertIn("no headroom", grid)  # 55 lb at 50A against a 50A battery
        self.assertIn(f"{100 * .85 / 42:.1f}h", grid)

    def test_lead_acid_energy_match(self):
        self.assertAlmostEqual(c.lead_energy_match(225), 225 * 12 * .5 / (12.8 * .85))
        html = c.lead_table()
        self.assertIn("124Ah", html)
        self.assertIn("75Ah", html)

    def test_soc_range_is_computed_from_the_cells(self):
        self.assertEqual(len(c.SOC_ROWS), 11)
        self.assertEqual(c.soc_spread(c.SOC_ROWS[0]), (13.33, 13.6))
        self.assertIn("1.00V apart", c.soc_table())  # 20%: 12.0 to 13.0V

    def test_sections_land_and_carry_no_em_dash(self):
        self.assertIn(c.RUNTIME_MATRIX_SECTION[0], [h for h, _ in self.guide("battery-runtime-calculator")["sections"]])
        heads = [h for h, _ in self.guide("12v-lifepo4-voltage-chart")["sections"]]
        self.assertIn(c.SOC_SECTIONS[0][0], heads)
        self.assertFalse(any(h.startswith("The chart: rested voltage") for h in heads))
        self.assertIn(c.BMS_SECTIONS[0][0], [h for h, _ in self.guide("lifepo4-battery-wont-charge-bms")["sections"]])
        self.assertIn(c.LEAD_SECTION[0], [h for h, _ in self.guide("lifepo4-vs-lead-acid-cost")["sections"]])
        self.assertNotIn("five days</b>", self.guide("lifepo4-battery-wont-charge-bms")["lede"])
        html = self.html()
        self.assertNotIn("\u2014", html)
        self.assertEqual(html.count("<table>"), html.count("</table>"))
        self.assertIn("read Dec 29, 2026", html)


class Tier3Tables(unittest.TestCase):
    """Tested vs rated, warranty-adjusted value and the balancer table (Dec 29, 2026)."""
    EW = "https://www.eco-worthy.com/products/eco-worthy-12v-314ah-metal-case-lifepo4-lithium-battery-with-bluetooth-and-low-temp-protection"

    def setUp(self):
        self.saved = dict(c.POOLS), c.H, dict(c.WV_YEARS), dict(c.WV_CYCLES)
        ew = bat("Eco-Worthy 12V 314Ah Bluetooth", 450, 314, brand="Eco-Worthy", url=self.EW)
        lt = bat("LiTime 12V 100Ah", 300, 100, brand="LiTime")
        small = bat("LiTime 12V 12Ah", 70, 12, brand="LiTime")
        odd = bat("Nobrand 12V 100Ah", 200, 100, brand="Nobrand")
        c.setup(vars(b), {"12v": [ew, lt, small, odd]})
        c.WV_CYCLES[lt["url"]] = (4000, 1.0, "4000+ Cycles at 100% DOD")
        c.WV_CYCLES[odd["url"]] = (4000, None, "4000 cycles")
        self.lt, self.small, self.odd, self.ew = lt, small, odd, ew

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H = self.saved[1]
        c.WV_YEARS.clear(); c.WV_YEARS.update(self.saved[2])
        c.WV_CYCLES.clear(); c.WV_CYCLES.update(self.saved[3])

    def test_tested_wh_is_price_over_measured_energy(self):
        html = c.cap_table()
        self.assertIn(f"${450 / (330 * 12.8):.3f}/Wh", html)  # tester gave Ah only
        self.assertIn("105.1% of rating", html)
        self.assertEqual(html.count("One unit."), len(c.CAP_TESTS))
        self.assertIn("Not open for orders today", html)  # the 48V rows are not in this catalog
        self.assertEqual(c._cap_wh(next(t for t in c.CAP_TESTS if t["tester"] == "Charged Reviews")), 5080)

    def test_warranty_columns_follow_the_printed_formulas(self):
        r = c._wv_row(self.lt)
        self.assertEqual(r["y"], 5)
        self.assertAlmostEqual(r["adj"], b.ppw(self.lt) / 5)
        self.assertAlmostEqual(r["life"], 300 / (4000 * 1.28 * 1.0))
        self.assertAlmostEqual(c._wv_row(self.odd)["life"], 200 / (4000 * 1.28))  # no DoD basis: cycles as-is
        self.assertIsNone(c._wv_row(self.odd)["adj"])  # no warranty found: excluded, never estimated
        self.assertIsNone(c._wv_row(self.small)["y"])  # LiTime's table starts at 20Ah for 12V
        self.assertEqual(c._wv_row(self.ew)["y"], 3)
        html = c.wv_tables()
        self.assertIn("DoD basis not stated", html)
        self.assertIn("Excluded", html)

    def test_balancer_rows_are_sourced_and_mostly_not_stated(self):
        for row in c.BAL_ROWS:
            self.assertTrue(row[5] and all(k in c._BAL for k in row[5]), row[0])
        html = c.bal_table()
        self.assertIn("4 of the 19 rows give a current", html)
        self.assertIn("checked Dec 29, 2026", html)

    def test_sections_land_link_and_carry_no_em_dash(self):
        g = {x["slug"]: x for x in c.GUIDES[c.D12]}
        self.assertIn(c.BAL_SECTION[0], [h for h, _ in g["lifepo4-cell-imbalance"]["sections"]])
        self.assertIn(c.WV_SECTION[0], [h for h, _ in g["lifepo4-battery-warranty"]["sections"]])
        self.assertIn("/lifepo4-tested-vs-rated-capacity/", c.home_links(c.D12))
        self.assertIn("https://12vlifepo4battery.com/lifepo4-battery-warranty/", c.home_links(c.RACK))
        text = "".join(str(x) for _, bl in [c.BAL_SECTION, c.WV_SECTION, *c.CAP_GUIDE["sections"]] for x in bl) + c.CAP_GUIDE["lede"]
        self.assertNotIn("\u2014", text + c.cap_table() + c.bal_table() + c.wv_tables())


class SitemapRules(unittest.TestCase):
    def test_pages_with_impressions_always_stay(self):
        for dom, paths in c.SITEMAP_KEEP.items():
            for p in paths:
                self.assertEqual(c.sitemap_reason(dom, p, set()), "", p)
            self.assertFalse(paths & c.SITEMAP_DROP[dom])

    def test_templates_and_duplicates_leave(self):
        self.assertTrue(c.sitemap_reason(c.D12, "/litime-alternatives/", set()))
        self.assertTrue(c.sitemap_reason(c.D12, "/product/x/", set()))
        self.assertFalse(c.sitemap_reason(c.D12, "/product/x/", {"/product/x/"}))
        self.assertFalse(c.sitemap_reason(c.RACK, "/product/x/", set()))
        self.assertFalse(c.sitemap_reason(c.D12, "/", set()))

    def test_rules_ignore_price_and_stock(self):
        c.H = c.H or vars(b)
        rows = [("/product/a/", bat("Acme 12V 100Ah", 250, 100)), ("/product/a-long/", bat("Acme 12V 100Ah Marine", 200, 100))]
        first = c.product_keepers(c.D12, rows)
        for _, p in rows:
            p["price"], p["price_per_wh"], p["available"] = 999, .9, False
        self.assertEqual(first, c.product_keepers(c.D12, rows))
        self.assertEqual(first, {"/product/a/"})
        rows.append(("/product/a-much-longer/", bat("Acme 12V 100Ah Bluetooth", 300, 100)))
        self.assertEqual(c.product_keepers(c.D12, rows), {"/product/a-much-longer/"})


class BuiltPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b.build()

    def test_new_pages_render_link_and_are_listed(self):
        for dom, slugs in NEW.items():
            sm = (SITES / dom / "sitemap.xml").read_text()
            pages = {f: f.read_text() for f in (SITES / dom).rglob("index.html") if "/go/" not in str(f)}
            for s in slugs:
                f = SITES / dom / s / "index.html"
                t = pages[f]
                self.assertIn(f"https://{dom}/{s}/</loc>", sm)
                self.assertNotIn("<function", t)
                self.assertNotRegex(re.sub(r"<(script|style)\b.*?</\1>", "", t, flags=re.S), r"[{}\u2014]")
                self.assertGreaterEqual(sum(f'href="/{s}/"' in x for p, x in pages.items() if p != f), 3, s)

    def test_sitemap_has_no_dropped_page_and_every_page_still_exists(self):
        for dom in NEW:
            listed = re.findall(rf"<loc>https://{re.escape(dom)}(.*?)</loc>", (SITES / dom / "sitemap.xml").read_text())
            self.assertEqual(len(listed), len(set(listed)))
            for u in listed:
                self.assertTrue(b.page_file(SITES / dom, u).exists(), u)
                self.assertFalse(c.sitemap_reason(dom, u), u)
            for u in c.SITEMAP_KEEP[dom]:
                self.assertIn(u, listed)
            for u in c.SITEMAP_DROP[dom]:
                self.assertTrue(b.page_file(SITES / dom, u).exists(), u)


class DraftFixes(unittest.TestCase):
    """What the review of drafts #86 to #90 found (Dec 30, 2026)."""
    REDODO = "https://www.redodopower.com/products/redodo-51-2v-100ah-lithium-solar-battery"
    CUBIX = c._CUBIX

    def setUp(self):
        self.saved = dict(c.POOLS), c.H
        self.redodo = bat("Redodo 48V 100Ah Battery", 800, 100, 51.2, brand="Redodo", url=self.REDODO)
        self.cubix = bat("ECO-WORTHY Cubix100 48V 100Ah Server Rack Battery", 900, 100, 51.2, brand="Eco-Worthy", url=self.CUBIX)

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H = self.saved[1]

    def setup(self, **pools):
        c.setup(vars(b), {"12v": [], "24v": [], "48v": [], "rack": [], **pools})

    def test_a_bank_holds_the_full_energy_and_stays_within_the_makers_limit(self):
        self.setup(**{"48v": [self.redodo], "rack": [self.cubix]})
        self.assertEqual(c._bank(5.12), (1, self.redodo))
        self.assertEqual(c._bank(5.2), (2, self.redodo))            # not one that is 2% short
        self.assertEqual(c._bank(20.48), (4, self.redodo))
        self.assertEqual(c._bank(21.8), (5, self.cubix))            # Redodo allows four
        self.assertIsNone(c._bank(200))                             # 40 of them, and the makers allow 32 at most
        for lab, w, n, p in c._day_sets():
            self.assertGreaterEqual(n * p["wh"] * c._DAY_EFF, w * 24, lab)

    def test_a_maker_without_a_published_limit_is_never_in_a_bank(self):
        acme = bat("Acme 48V 100Ah Battery", 100, 100, 51.2)
        other = bat("Redodo 48V 100Ah Trolling Battery", 90, 100, 51.2, brand="Redodo")  # Redodo's own rule for other models doesn't count
        self.setup(**{"48v": [acme, other, self.redodo], "rack": [dict(acme, title="Acme 48V 100Ah Server Rack Battery"), self.cubix]})
        self.assertEqual(c._bank(5)[0], 1)                          # one alone needs no limit
        self.assertEqual(c._bank(10), (2, self.redodo))
        self.assertEqual([(n, p) for _, n, p in c._paths()], [(1, None), (2, self.cubix), (2, None), (2, self.redodo)])
        self.assertEqual(c._offgrid_bank(5), (3, self.cubix))

    def test_an_off_grid_count_uses_the_size_of_the_battery_it_names(self):
        big = dict(self.cubix, wh=5376, display_ah=105)
        self.setup(rack=[big])
        self.assertEqual(c._offgrid_bank(13), (7, big))             # 32.5kWh is six and a bit of these
        self.setup(rack=[self.cubix])
        self.assertEqual(c._offgrid_bank(15), (8, self.cubix))
        self.assertIn("stores 40.96kWh", c._offgrid_banks())

    def test_twelve_against_48_volts_never_shows_less_than_it_promises(self):
        short = bat("Redodo 12V 99Ah Battery", 100, 99, brand="Redodo")
        self.setup(**{"12v": [short], "48v": [self.redodo]})
        self.assertIsNone(c._reach(c.rows("12v"), 5120))            # four hold 5,069Wh
        html = c._v12_v48()
        self.assertIn("No option you can order within four batteries", html)
        self.assertIn("stores 5,120Wh", html)

    def test_the_powerwall_answer_never_calls_a_parts_price_a_saving(self):
        for price in (900, 4000, 5000):
            self.setup(rack=[dict(self.cubix, price=price)])
            text = c._pw_lede() + c._pw_answer() + c._pw_bill()
            self.assertIn(f"${3 * price + 900:,}", c._pw_answer())       # three batteries and the low end of the inverter estimate, nothing else
            self.assertNotRegex(text, r"\$-|cheaper|[Ss]av(e|es) |\d% ")
            for part in (c._pw_lede(), c._pw_answer()):
                self.assertIn("leaves out the rack, bus bars, transfer equipment, breakers, wiring, an electrician and a permit", part)
        self.assertIn("EnergySage", c._pw_bill())
        self.assertIn("$15,300 to $16,200", c._pw_bill())
        self.setup(rack=[dict(self.cubix, wh=5376, display_ah=105)])
        self.assertIn("16.13kWh on the label. As household power, about 14.2kWh if you empty them or 11.4kWh with a fifth in reserve", c._pw_bill())

    def test_with_nothing_in_stock_the_page_says_so_and_the_log_names_it(self):
        import content_data as d
        self.setup()
        c.at("serverrackbatteries.com/server-rack-battery-vs-powerwall-cost/")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            for block in (c._pw_bill, c._offgrid_banks, c._used_ceiling, c._day_banks, c._offgrid_cost, c._system_cost, c._v12_v48, c._maker_prices,
                          c._pack_prices, c._five_cases, c._stickers, d.jobs_24, d.inverter_24, d.ppw_by_size, d.one_or_two_24, d.series_pair_24):
                self.assertEqual(block(), c.NO_STOCK, block.__name__)
        self.assertIn("serverrackbatteries.com/server-rack-battery-vs-powerwall-cost/: _pw_bill", out.getvalue())
        for lede in (c._pw_lede, c._kwh_lede, c._pw_answer, c._used_lede, c._used_answer):
            self.assertEqual(lede(), "")                            # so the hand-written line takes over, and it says prices are unavailable
        for slug in ("server-rack-battery-vs-powerwall-cost", "server-rack-battery-price-per-kwh"):
            guide = next(g for g in b.GUIDES[c.RACK] if g["slug"] == slug)
            with contextlib.redirect_stdout(out):
                self.assertIn("Current rack prices are unavailable", guide["lede"]())

    def test_the_used_battery_page_never_shows_an_empty_price(self):
        guide = next(g for g in b.GUIDES[c.RACK] if g["slug"] == "used-server-rack-batteries")
        faq = lambda: next(a for q, a in guide["faqs"] if q == "How much should a used server rack battery cost?")
        self.setup()
        with contextlib.redirect_stdout(io.StringIO()):
            for text in (guide["lede"](), faq() if callable(faq()) else faq()):
                self.assertIn("unavailable right now", text() if callable(text) else text)
        self.setup(rack=[self.cubix])
        self.assertIn("$900", c._used_lede())
        self.assertIn("$900", c._used_answer())

    def test_the_three_way_table_keeps_its_specs_when_nothing_is_in_stock(self):
        self.setup()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            html = c._trio_table()
        self.assertTrue(html.startswith(c.NO_STOCK))
        self.assertIn("_trio_table", out.getvalue())
        self.assertIn("10 years", html)
        self.assertNotIn("Price today", html)
        self.setup(rack=[self.cubix])
        self.assertIn("Price today", c._trio_table())
        self.assertNotIn(c.NO_STOCK, c._trio_table())

    def test_prices_side_by_side_are_exact_and_a_tie_names_both(self):
        flex = bat("LiTime 48V 100Ah ComFlex Server Rack Battery", 900, 100, 51.2, brand="LiTime", url=dict(c._TRIO)["LiTime ComFlex"])
        for price, words in ((900, "cost the same today, $900"), (900.4, "is the cheapest of the two you can order today at"), (899.6, "The <b>LiTime ComFlex</b> is the cheapest")):
            self.setup(rack=[self.cubix, dict(flex, price=price)])
            self.assertIn(words, re.sub(r"</?span[^>]*>", "", c._trio_lede()))
            self.assertIn("$900.40" if price == 900.4 else "$899.60" if price == 899.6 else "$900", c._trio_lede())
        self.assertIn("$0.40", c._cheaper(.4, "a", "b"))
        self.assertEqual(c._cheaper(.001, "a", "b"), "Same price")
        self.assertIn("a, by $12", c._cheaper(-12, "a", "b"))

    def test_the_10kwh_page_names_every_build_it_cannot_price(self):
        one = bat("Redodo 48V 200Ah Battery", 1600, 200, 51.2, brand="Redodo")
        self.setup(**{"48v": [one], "rack": []})
        html = c._ten_paths()
        self.assertIn("The only one you can buy today: one 200Ah battery.", html)
        self.assertIn("No listing we track qualifies today for two rack batteries or two wall-mounted batteries or two in a plain sealed case.", html)
        self.setup(**{"48v": [one, self.redodo], "rack": []})
        self.assertIn("Cheapest right now: one 200Ah battery and two in a plain sealed case, at the same price.", c._ten_paths())

    def test_a_pack_is_compared_only_with_the_same_model(self):
        url = "https://sungoldpower.com/products/"
        one = bat("SunGoldPower 48V 100Ah Server Rack Battery SG48100P", 1000, 100, 51.2, brand="SunGoldPower", url=url + "one")
        heat = bat("SunGoldPower 48V 100Ah Self-Heating Server Rack Battery SGH48100T", 1100, 100, 51.2, brand="SunGoldPower", url=url + "heat")
        pack = lambda title, price: bat(title, price, 400, 51.2, brand="SunGoldPower", url=url + "pack")
        named = pack("SunGoldPower 4 x 48V 100Ah Server Rack Battery SG48100P Pack", 3800)
        self.assertEqual((c._pack_n(named), c._model_no(named)), (4, "SG48100P"))
        self.assertIs(c._single_of(named, [heat, one]), one)
        bare = pack("SunGoldPower 4 x 48V 100Ah Server Rack Battery Pack", 3800)
        self.assertIsNone(c._single_of(bare, [heat, one]))          # no title proves which model is in it
        self.assertEqual(c._pack_n(one), 1)
        unsaid = pack("SunGoldPower 48V 100Ah Server Rack Battery Pack Bundle", 3800)
        if b._multipack(unsaid):
            self.assertEqual(c._pack_n(unsaid), 0)

    def test_the_rack_tables_ask_the_maker_where_no_limit_is_published(self):
        acme = bat("Acme 48V 100Ah Server Rack Battery", 700, 100, 51.2)
        self.setup(rack=[acme, self.cubix])
        row = lambda html, name_: next(r for r in html.split("<tr>") if name_ in r)
        self.assertEqual(row(c._bank_by_brand(), "Acme").count("Ask the maker"), 3)
        self.assertNotIn("Ask the maker", row(c._bank_by_brand(), "Cubix100"))
        self.assertIn("Ask the maker", row(c._ten_kwh(), "Acme"))
        self.assertNotIn("Ask the maker", row(c._ten_kwh(), "Cubix100"))
        self.assertNotIn("$1,400", c._ten_kwh())                    # and no price for a pair of those either
        self.assertIn("None that we track", c._ten_kwh())
        self.setup(rack=[acme])
        self.assertEqual(c._bank_by_brand().count("7.0h"), 1)       # no hours for a bank it may not be part of
        self.assertNotIn("batteries</td>", c._bank_by_brand())
        self.setup(rack=[acme, dict(acme, title="Acme 48V 100Ah Server Rack Battery Two", price=750, url=self.CUBIX)])
        self.assertIn("$1,500", c._ten_kwh())                       # the cheapest pair that is allowed, not the cheapest battery
        odd = dict(self.cubix, wh=5376, display_ah=105)
        self.setup(rack=[odd])
        self.assertIn("10.8kWh", c._bank_by_brand())                # the real size, not a round 10.24kWh
        self.assertIn("10.75kWh", c._ten_kwh())

    def test_a_battery_that_ships_later_is_marked_until_a_while_after_that(self):
        flex = bat("LiTime 48V 100Ah ComFlex Server Rack Battery", 1100, 100, 51.2, brand="LiTime", url=dict(c._TRIO)["LiTime ComFlex"])
        self.setup(**{"48v": [self.redodo], "rack": [self.cubix, flex]})
        c.at("a page")
        with mock.patch.object(c, "_today", lambda: "2027-01-29"):
            self.assertEqual(c.later(self.cubix), " (preorder on December 30, shipping about January 15)")
            self.assertEqual((c.later(self.redodo), c.ships_later(dict(self.cubix, available=False))), ("", ""))
            for html in (c._trio_lede(), c._kwh_lede(), c._ten_paths(), c._q_bank(2), c._used_answer(), c._pw_lede() + c._pw_bill()):
                self.assertIn("(preorder on December 30, shipping about January 15)", html)
                self.assertNotIn("in stock", html.replace("None in stock", ""))
            table = b.table_html([dict(self.cubix, price=700, price_per_wh=700 / 5120), self.redodo])
            self.assertIn("Best value to order", table)
            self.assertIn('<span class="oos">Preorder</span>', table)
            self.assertIn("schema.org/PreOrder", self.offer(self.cubix))
        with mock.patch.object(c, "_today", lambda: "2027-01-30"):  # nobody has read the page since, so it is neither a preorder nor in stock
            self.assertEqual((c.later(self.cubix), c.ships_later(self.cubix)),
                             (" (preorder on December 30, so ask the maker when it ships)", "check shipping"))
            self.assertEqual((c.to_order(self.redodo), c.to_order(self.redodo, self.cubix), c.to_order(None)), ("in stock", "you can order", "in stock"))
            self.assertNotIn("availability", self.offer(self.cubix))
            self.assertIn("schema.org/InStock", self.offer(self.redodo))
            self.assertIn("schema.org/OutOfStock", self.offer(dict(self.cubix, available=False)))
        with mock.patch.dict(c._AT, page=c.D12 + "/deals/"), mock.patch.object(c, "_today", lambda: "2027-01-01"):
            self.assertEqual(c.later(self.cubix), "")               # that site is frozen
        for url, (what, when, last) in c.SHIPS_LATER.items():
            self.assertTrue(what in ("preorder", "backordered") and when and re.fullmatch(r"2027-01-\d\d", last), url)

    def offer(self, p):
        return json.dumps(b.product_ld(p, b.SITES[0], "x"))

    def test_a_battery_placed_by_its_manual_is_compared_but_never_on_the_12v_site(self):
        wall = {n: {"title": t, "price": price, "wh": 5120 * n, "price_per_wh": price / 5120 / n, "brand": "SunGoldPower", "available": True, "url": u, "type": "battery"}
                for (u, _), t, n, price in zip(c.READ_SPECS.items(), ("5.12KWH Wall Mounted LiFePO4 Lithium Battery SG48100M UL1973",
                                               "2 X 5.12KWH PowerWall LiFePO4 Lithium Battery SG48100M", "4 X 5.12KWH PowerWall LiFePO4 Lithium Battery SG48100M"),
                                               (1, 2, 4), (1130, 2250, 4480))}
        self.setup(**{"48v": [self.redodo], "rack": [self.cubix], "all": list(wall.values())})
        self.assertEqual([(p["voltage"], p["ah"]) for p in c.EXTRA], [(51.2, 100.0), (51.2, 200.0), (51.2, 400.0)])
        c.at(c.RACK + "/10kwh-battery-bank/")
        html = c._ten_paths()
        self.assertIn("$2,260", html)
        self.assertIn("own 2-pack", html)
        self.assertIn("$2,250", html)
        self.assertIn("less than two bought singly", html)
        self.assertEqual(c._fits(c.EXTRA[0], 63), True)
        self.assertEqual(c._fits(c.EXTRA[0], 64), False)
        c.at(c.D12 + "/48v/")
        self.assertEqual(c.pool("48v"), [self.redodo])
        c.at("a page")
        self.setup(**{"48v": [self.redodo], "all": [dict(p, available=False) for p in wall.values()]})
        self.assertNotIn("SG48100M", c._ten_paths())

    def test_only_the_12v_site_calls_every_listing_in_stock(self):
        c.at(c.D12 + "/deals/")
        self.assertIn("Single batteries in stock", c.rule())
        c.at(c.D48 + "/")
        self.assertIn("Single batteries you can order", c.rule())
        self.assertNotIn("multi-packs and", c.RULE_PACKS)
        c.at("a page")

    def test_a_table_with_no_row_says_that_prices_are_unavailable(self):
        c.at(c.D48 + "/")
        self.assertEqual(c.table(["A"], []), c.NO_STOCK)
        c.at(c.D12 + "/")
        self.assertIn("<tbody></tbody>", c.table(["A"], []))        # that site is frozen
        c.at("a page")

    def test_a_pack_that_ships_later_says_so_beside_its_price(self):
        one = bat("SunGoldPower 48V 100Ah Server Rack Battery SG48100P", 1000, 100, 51.2, brand="SunGoldPower", url=dict(c._TRIO)["SunGoldPower SG48100P"])
        two = dict(one, title="2 X 48V 100Ah Server Rack Battery SG48100P", price=1900, wh=10240, url="https://sungoldpower.com/products/two")
        self.setup(rack=[one, two])
        with mock.patch.dict(c.SHIPS_LATER, {two["url"]: ("preorder", "shipping in January", "2027-01-29")}, clear=True), \
             mock.patch.object(c, "_today", lambda: "2027-01-02"):
            html = c._sgp_packs()
        self.assertIn("$1,900</span> (preorder on December 30, shipping in January)", html)
        self.assertEqual(html.count("(preorder"), 1)

    def golf(self, **renogy):
        rows = [bat("LiTime 48V 100Ah Golf Cart Battery", 1000, 100, 51.2, url="https://www.litime.com/products/a"),
                bat("Renogy Golf Cart 48V 105Ah Battery", 1584, 105, 51.2, brand="Renogy", url="https://www.renogy.com/products/b", **renogy),
                bat("LiTime 48V 150Ah Golf Cart Battery", 900, 150, 51.2, url="https://www.litime.com/products/c", available=False)]
        self.setup(**{"48v": rows})
        c.at(c.D48 + "/golf-cart-batteries/")
        return rows

    def golf_texts(self, rows):
        ctx = b.golf_ctx(rows, "December 30, 2026", 2026)
        pages = [g for g in b.GUIDES[c.D48] if g.get("golf_ctx")]
        self.assertEqual(len(pages), 2)
        text = " ".join(b.fmt(s, dict(ctx, date="December 30, 2026")) for g in pages for s in
                        [g["title"], g["desc"], g["lede"]] + [x for _, xs in g["sections"] for x in xs] + [a for _, a in g["faqs"]])
        self.assertNotIn("{", text)
        return ctx, text

    def test_golf_prices_cover_only_packs_that_can_be_ordered(self):
        rows = self.golf()
        with mock.patch.dict(c.SHIPS_LATER, {rows[1]["url"]: ("backordered", "no date given", "2027-01-29")}, clear=True), \
             mock.patch.object(c, "_today", lambda: "2027-01-02"):
            ctx, text = self.golf_texts(rows)
        self.assertIn("$1,000 to $1,584", ctx["golf_faq"])
        self.assertNotIn("$900", ctx["golf_faq"] + ctx["golf_lede"] + ctx["golf_class_table"] + ctx["golf_vs_lead_table"])
        self.assertIn("(none to order)", ctx["golf_class_table"])
        self.assertIn("No current price", ctx["golf_class_table"])
        for table in ("golf_pack_table", "golf_vs_lead_table"):
            self.assertEqual(ctx[table].count("(backordered on December 30"), 1, table)

    def test_golf_pages_say_when_no_pack_can_be_ordered(self):
        rows = [dict(p, available=False) for p in self.golf()]
        ctx, text = self.golf_texts(rows)
        for key in ("golf_lede", "golf_cost_lede", "golf_faq", "golf_cost_faq", "golf_cost_li_faq"):
            self.assertIn("No 48V lithium golf cart pack can be ordered", ctx[key], key)
        self.assertIn("no lithium price to compare", ctx["golf_vs_lead_faq"])
        self.assertNotIn("yes on this count", text)
        self.assertNotIn("$1,000", text.replace(ctx["golf_pack_table"], ""))

    def test_golf_prices_are_those_of_the_size_they_name(self):
        rows = [bat("Acme 48V 120Ah Golf Cart Battery", 700, 120, wh=6144), bat("Acme 48V 30Ah GC2 Golf Cart Battery", 300, 30, wh=1536),
                bat("Acme 48V 60Ah Golf Cart Battery", 800, 60, wh=3072)]
        ctx, text = self.golf_texts(rows)
        self.assertIn("so the table has only the lead-acid set at two retailers", ctx["golf_vs_lead_line"])
        self.assertIn("None of the 100 to 105Ah packs", ctx["golf_cost_lede"])
        self.assertNotIn("Acme", ctx["golf_vs_lead_table"])
        for key in ("golf_lede", "golf_cost_lede", "golf_faq", "golf_cost_faq", "golf_cost_li_faq"):
            self.assertRegex(ctx[key], r"\$700 to \$800[\w </>]* \(GC2 size not counted\)", key)
        self.assertIn("The 30Ah GC2 packs start at $300 each.", ctx["golf_lede"])
        self.assertIn("Whether one is enough depends on how much current your controller draws from the battery", ctx["golf_lede"])
        self.assertNotRegex(text, "by itself|building block|GC2 modules|modules, not")
        ctx, text = self.golf_texts(rows[1:2])  # only that size is left
        self.assertIn("No 48V lithium golf cart pack apart from the GC2 size can be ordered", ctx["golf_lede"])
        self.assertIn("The 30Ah GC2 packs start at $300 each.", ctx["golf_faq"])
        ctx, text = self.golf_texts(rows[::2])
        self.assertNotIn("GC2 size", " ".join(map(str, ctx.values())))

    def test_golf_pages_stay_whole_when_no_golf_pack_is_in_the_feed(self):
        ctx, text = self.golf_texts([])
        self.assertNotRegex(re.sub("<[^>]+>", "", text), r"  |\bfrom today|\bmeans for\b| ,|\bfrom \.")
        self.assertIn("No 48V golf cart pack is in the price feeds this site reads as of December 30, 2026. Below: a cart sizing table", text)
        self.assertIn("no 48V golf cart pack is in those feeds as of December 30, 2026", text)
        self.assertEqual(text.count("so there is no table to show"), 3)

    def test_a_page_on_which_nothing_can_be_ordered_says_so_first(self):
        rows = [bat(f"Acme 48V {n}00Ah Battery", 700 * n, 100 * n, wh=5120 * n, available=False) for n in (1, 2)]
        c.at(c.D48 + "/wholesale-48v-lifepo4-batteries/")
        self.assertIn("None of the 2 lithium batteries behind this page could be ordered", b.none_to_order(rows, "December 30, 2026"))
        self.assertEqual(b.stats_html(rows).count("last recorded"), 3)
        self.assertEqual(b.none_to_order(rows + self.golf(), "December 30, 2026"), "")
        c.at(c.D12 + "/")
        self.assertEqual((b.none_to_order(rows, "December 30, 2026"), b.stats_html(rows).count("last recorded")), ("", 0))

    def test_old_prices_are_hidden_outside_the_frozen_site(self):
        site = lambda domain: next(s for s in b.SITES if s["domain"] == domain)
        body = lambda: "<p>From $900.</p>" + b.disclosure([], "2026-12-30T00:00:00Z", "December 30, 2026")
        c.at(c.D48 + "/golf-cart-battery-cost/")
        self.assertIn(b.STALE_JS, b.page(site(c.D48), "golf-cart-battery-cost", "t", "d", body()))
        self.assertNotIn(b.STALE_JS, b.page(site(c.D48), "about", "t", "d", "<p>No prices.</p>"))
        c.at(c.D12 + "/")
        self.assertNotIn("location.reload", b.page(site(c.D12), "about", "t", "d", body()))
        self.assertIn(r"replace(/\$\s?\d[\d,]*(\.\d+)?/g", b.STALE_JS)  # only the figure goes, so links and advice stay
        self.assertNotIn("textContent", b.STALE_JS)
        self.assertIn(",a,h1,h2,h3,.why", b.STALE_JS)  # the figures there are price brackets

    def test_the_golf_calculator_names_no_pack(self):
        """The feed has no discharge ratings, so nothing here can tell which pack fits a cart."""
        guide = next(g for g in b.GUIDES[c.D48] if g["slug"] == "golf-cart-lithium-battery-calculator")
        script = next(x for _, xs in guide["sections"] for x in xs if 'getElementById("gcc")' in x)
        for word in ('q("t")', "querySelector", "$", "data-v"):
            self.assertNotIn(word, script, word)
        self.assertIn("n%1", script)
        self.assertNotIn("Math.round(amps)", script)  # a limit of 100.4A needs 101A, in every sentence
        self.assertIs(guide["picks"], False)
        # The number on a controller is often its motor amps or a peak, so only the battery side is asked for and answered.
        form = next(x for _, xs in guide["sections"] for x in xs if "id='gcc-a'" in x)
        self.assertIn("Most amps your controller can draw from the battery", form)
        self.assertIn("a peak or boost mode can go above the battery limit", form)
        self.assertIn("can draw from the battery", script)
        self.assertIn("only if the controller's maker confirms that the limit then holds in every mode", script)
        self.assertIn("setV===48?\"If the pack's page also gives a power limit", script)
        self.assertIn("W at the pack's nominal 51.2V, and more at a higher voltage", script)
        for word in ("upgraded", "Alltrax", ">=300", "for example 300"):
            self.assertNotIn(word, script + form, word)
        self.assertNotRegex(" ".join([guide["desc"], guide["lede"], guide["blurb"], guide["table_heading"]]), "match|picks|lowest-priced")

    def test_the_about_example_says_which_prices_and_when(self):
        """It is the lowest price among batteries open for orders, and a price that was read by hand has a day of its own."""
        site = next(s for s in b.SITES if s["domain"] == c.D24)
        rows = [dict(bat("Acme 24V 50Ah Battery", 270, 50, wh=1280), checked="2026-12-28"), bat("Acme 24V 100Ah Battery", 423, 100, wh=2560),
                bat("Acme 24V 20Ah Battery", 90, 20, wh=512, available=False)]
        c.at(c.D24 + "/about/")
        text = re.sub(r"<[^>]+>", "", b.about_html(site, rows, "December 30, 2026"))
        self.assertIn("In our December 30, 2026 snapshot, the lowest price of a battery open for orders was $270 (read on December 28, 2026)", text)
        self.assertIn("cost $423 but only", text)
        self.assertNotIn("$90", text)

    def test_the_about_page_has_no_example_when_no_single_battery_can_be_ordered(self):
        gone, bundle = bat("Acme 24V 50Ah Battery", 270, 50, wh=1280, available=False), bat("Acme 24V 100Ah Battery, 4 Pack", 1600, 400, wh=10240)
        self.assertTrue(b._multipack(bundle))
        site = lambda d: next(s for s in b.SITES if s["domain"] == d)
        for rows in ([gone], [gone, bundle]):
            c.at(c.D24 + "/about/")
            html = b.about_html(site(c.D24), rows, "December 30, 2026")
            self.assertIn("In our December 30, 2026 snapshot no single battery was open for orders", html)
            self.assertNotIn("$270", html)
            self.assertNotIn("$1,600", html)
        c.at(c.D12 + "/about/")  # that site is frozen
        self.assertIn("Today the lowest sticker here is $270", b.about_html(site(c.D12), [gone], "December 30, 2026"))

    def test_the_golf_table_prints_both_limits_a_maker_gives(self):
        """LiTime gives a cart less power than amps times volts, and a pack has to meet both limits."""
        self.assertLessEqual(set(b.GOLF_POWER), set(b.GOLF_SPECS))
        gc2 = "https://www.litime.com/products/48v-30ah-lithium-golf-cart-battery-gc2"
        renogy = "https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery"
        rows = [bat("LiTime 48V 30Ah GC2 Golf Cart Battery", 400, 30, wh=1536, url=gc2), bat("Renogy 48V 105Ah Golf Cart Battery", 1500, 105, wh=5376, url=renogy),
                bat("Acme 48V 100Ah Golf Cart Battery", 900, 100, wh=5120, url="https://acme.example/x")]
        c.at(c.D48 + "/golf-cart-batteries/")
        table = b.golf_ctx(rows, "December 30, 2026", 2026)["golf_pack_table"]
        cells = [re.findall(r"<td[^>]*>(.*?)</td>", r) for r in re.findall(r"<tr>(.*?)</tr>", table)]
        got = {x[2]: (x[6], x[7]) for x in cells if x}
        self.assertEqual(got, {"30Ah": ("80A", "Cart 3,000W; energy storage 4,096W"), "105Ah": ("210A", "none found"), "100Ah": ("not checked", "not checked")})
        text = " ".join(x for g in b.GUIDES[c.D48] for _, xs in g["sections"] for x in xs if isinstance(x, str))
        self.assertIn("60A or 80A", text)
        for near in re.findall(r"60A or 80A.{0,160}", text):
            self.assertIn("2,000W or 3,000W", near)
        self.assertNotRegex(text, "which (limit|of the two) applies")

    def test_a_module_is_no_answer_to_which_battery_to_buy(self):
        rows = [bat(f"Acme 48V {n}Ah Golf Cart Battery", 10 * n, n, wh=51.2 * n) for n in (60, 100, 150, 200)] + [bat("Acme 48V 30Ah GC2 Golf Cart Battery", 300, 30, wh=1536)]
        site = next(s for s in b.SITES if s["domain"] == c.D48)
        c.at(c.D48 + "/golf-cart-batteries/")
        html = b.verdict_html(site, rows, slug="golf-cart-batteries")
        self.assertIn("Which one to buy", html)
        self.assertNotIn("GC2", html)

    def test_a_quoted_price_links_to_the_listing_it_was_read_from(self):
        url = next(iter(c.READ_SPECS))
        self.setup(**{"48v": [self.redodo], "all": [{"title": "5.12KWH Wall Mounted Battery SG48100M", "price": 700, "wh": 5120, "price_per_wh": 700 / 5120,
                                                     "brand": "SunGoldPower", "available": True, "url": url, "type": "battery"}]})
        c.at(c.D48 + "/5kwh-battery/")
        p = c.EXTRA[0]
        for html in (c.name(p), b._pname(p), b.table_html([p]).split('<td class="t">')[1].split("</td>")[0], b.pick_row("why", p).split('class="go"')[0]):
            self.assertIn(f'href="{url}" rel="nofollow sponsored noopener"', html)
            self.assertNotIn("amazon", html)
        self.assertIn("amazon", b.table_html([p]).split('class="num by"')[1])       # the button there says "Search Amazon"
        self.assertIn("Search Amazon", b.table_html([p], show_buy_destination=True))

    def test_nothing_is_called_the_best_in_stock_when_all_is_sold_out(self):
        gone = [dict(p, available=False) for p in (self.redodo, self.cubix)]
        self.setup(**{"48v": gone})
        c.at(c.D48 + "/")
        self.assertNotIn("besttag", b.table_html(gone))
        self.assertEqual(b._stk(*gone), "listed")
        self.assertIn("not in stock at our last check", b.guide_ctx(gone, gone, "today")["cheap_title"])
        self.assertIn("besttag", b.table_html([self.redodo, gone[1]]))
        c.at(c.D12 + "/")                                            # that site is frozen
        self.assertIn("Best value in stock", b.table_html(gone))
        self.assertEqual(b._stk(*gone), "in stock")
        self.assertNotIn("last check", b.guide_ctx(gone, gone, "today")["cheap_title"])

    def test_a_share_of_the_floor_price_is_never_called_the_price_of_a_module(self):
        for dom in (c.D48, c.RACK):
            for g in b.GUIDES[dom]:
                text = json.dumps([g["lede"] if isinstance(g["lede"], str) else "", g["sections"], g["faqs"]], default=str)
                self.assertNotRegex(text, r"(module|battery) (costs|runs)( about)? \{low(5|10)k\}", g["slug"])

    def test_every_vatrer_rack_model_has_its_makers_limit(self):
        for tail in ("48v-100ah-wifi-bluetooth-server-rack-lithium-solar-battery", "48v-51-2v-100ah-wifi-heated-server-rack-lithium-solar-battery",
                     "48v-100ah-self-heating-lifepo4-lithium-solar-battery", "51-2v-100ah-lifepo4-lithium-solar-battery-built-in-100a-bms-max-5120w-load-power"):
            v = bat("Vatrer 48V 100Ah Battery", 900, 100, 51.2, brand="Vatrer", url="https://www.vatrerpower.com/products/vatrer-" + tail)
            self.assertEqual((c._fits(v, 10), c._fits(v, 11)), (True, False), tail)

    def test_a_makers_page_is_linked_only_while_it_exists(self):
        self.setup(rack=[self.cubix])
        self.addCleanup(c.BRAND_PAGES.update, dict(c.BRAND_PAGES))
        c.BRAND_PAGES[c.D48] = {"LiTime"}
        self.assertEqual(c._brand(c.D48, "Eco-Worthy"), "Eco-Worthy")
        c.BRAND_PAGES[c.D48] = {"LiTime", "Eco-Worthy"}
        self.assertIn('href="/brand/eco-worthy/"', c._brand(c.D48, "Eco-Worthy"))

    def test_same_price_is_said_only_when_it_is_the_same(self):
        p = bat("Acme 24V 100Ah Battery for RV", 500, 100, 25.6)
        for price, words in ((500, "The two cost the same today."), (499.5, "$0.50</span> more today."), (500.5, "$0.50</span> less today."),
                             (460, "$40</span> more today.")):
            self.setup(**{"24v": [p, bat("Acme 24V 100Ah Battery", price, 100, 25.6)]})
            c.H = dict(c.H, PROD_TITLE={})
            html = c.same_battery_listings(c.D24, p)
            self.assertIn(words, html)
            self.assertEqual("none of the others in stock costs less today" in html, price >= 500, price)

    def test_the_most_similar_listing_has_the_same_case_when_that_is_known(self):
        mine = bat("Acme 24V 100Ah Group 31 Battery for RV", 500, 100, 25.6)
        case = bat("Acme 24V 100Ah Group 31 Battery", 700, 100, 25.6)
        use = bat("Acme 24V 100Ah Battery for RV", 500, 100, 25.6, available=False)
        self.setup(**{"24v": [mine, case, use]})
        c.H = dict(c.H, PROD_TITLE={})
        html = c.same_battery_listings(c.D24, mine)
        self.assertRegex(html, r"Most similar listing title:</b> <a [^>]*>[^<]*Group 31")
        self.assertEqual(html.count("Last recorded: "), 1)

    def two_24(self):
        import content_data as d
        url = {s["model"]: u for u, s in d.COLD_SPECS.items()}
        small = bat("Redodo 24V 100Ah Battery", 400, 100, 25.6, brand="Redodo", url=url["Redodo 24V 100Ah"])
        big = bat("Redodo 24V 200Ah Battery", 900, 200, 25.6, brand="Redodo", url=url["Redodo 24V 200Ah"])
        return d, small, big

    def test_a_pair_is_priced_without_a_cable_that_cannot_carry_it(self):
        d, small, big = self.two_24()
        self.setup(**{"24v": [small, big]})
        html = d.one_or_two_24()
        self.assertIn("$800", html)
        self.assertIn("Wiring sized separately for the load", html)
        self.assertNotIn("28.99", html)

    def test_an_inverter_is_sized_for_a_battery_that_is_nearly_empty(self):
        d, small, big = self.two_24()
        self.assertEqual([round(a, 1) for _, a in d.JOBS_24], [42, 56, 53.5, 107.0, 160.4])
        self.setup(**{"24v": [small, big]})
        rows = {re.sub(r"<.*?>", "", r.split("</td>")[0]): r for r in d.jobs_24().split("<tr>")}
        self.assertIn("100Ah", rows["1,000W inverter at full output"])
        self.assertIn("200Ah", rows["2,000W inverter at full output"])   # 100A can't carry 107A
        self.assertIn("2,200W", d.inverter_24())
        self.assertIn("About 1,800W", d.inverter_24())
        self.assertEqual([re.search(r"<td[^>]*>(\d+)A</td>", r).group(1) for r in d.jobs_24().split("<tr>")[2:6]], ["42", "56", "54", "107"])
        self.assertIn("at least 161A continuous", d._for_3000w())        # 160.4A, so 160A would fall short
        self.assertIn("$800 for both", d._for_3000w())
        self.setup(**{"24v": [big]})
        self.assertNotIn("for both", d._for_3000w())
        self.setup(**{"24v": [bat("Acme 24V 100Ah Battery", 1, 100, 25.6)]})
        self.assertIn("No battery you can order today", d._for_3000w())       # nothing with a rating on record

    def test_native_against_two_in_series_is_compared_to_the_cent(self):
        import content_data as d
        half = bat("LiTime 12V 100Ah Battery", 200, 100, brand="LiTime")
        extra = d._cable()[1] + c.SERIES_PARTS["balancer"][1]
        for off, words, answer in ((0, "the two cost the same", "They cost the same today."), (.4, "the pair costs $0.40 less", "Yes, today."), (-.4, "the native battery costs $0.40 less", "No, not today.")):
            native = bat("LiTime 24V 100Ah Battery", round(400 + extra + off, 2), 100, 25.6, brand="LiTime")
            with mock.patch.object(d, "_pair_24", lambda: (native, half)), mock.patch.object(d, "_spec_amps", lambda p: 100):
                self.setup(**{"24v": [native], "12v": [half]})
                self.assertIn(words, re.sub(r"<[^>]+>", "", d.series_pair_24()))
                self.assertIn(c._exact(native["price"]), d.series_pair_24())
                self.assertTrue(d._native_dearer().startswith(answer), d._native_dearer())


if __name__ == "__main__":
    unittest.main()
