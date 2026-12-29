"""Comparison pages, live picks and sitemap rules (added 2026-12-28).

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import re
import unittest
from pathlib import Path

import build_sites as b
import content_compare as c

SITES = Path(__file__).resolve().parent.parent / "sites"
NEW = {
    c.D12: ["litime-vs-redodo", "is-battle-born-worth-it", "best-12v-lifepo4-battery", "kayak-fish-finder-battery"],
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
        stripped = re.sub(r'<span class="pricedata">.*?</span>', "", html, flags=re.S)
        stripped = re.sub(r"\$\d+\.\d\d\b", "", stripped)  # the dated parts prices in the source note
        stripped = stripped.replace("$40 to $90", "")  # the thread's estimate range, labelled as one
        self.assertNotRegex(stripped, r"\$\d")
        self.assertNotIn("\u2014", html)

    def test_no_rated_string_means_no_table(self):
        c.POOLS["12v"] = [bat("Acme 12V 100Ah Unrated", 150, 100)]
        self.assertEqual(c.series_true_cost(), "")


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


if __name__ == "__main__":
    unittest.main()
