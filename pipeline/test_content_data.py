"""Tier 3 data products: price index, market behaviour, kWh ranking, cold/BMS
columns and the CSV (added 2026-12-29).

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import csv
import io
import re
import unittest
from pathlib import Path

import build_sites as b
import content_compare as c
import content_data as d
import market_history as mh

from test_content_compare import bat

PIPE = Path(__file__).resolve().parent


class Index(unittest.TestCase):
    def setUp(self):
        self.saved = dict(c.POOLS), c.H, d._SNAPS
        self.a = bat("Acme 12V 100Ah Battery", 256, 100)
        self.z = bat("Zed 12V 100Ah Battery", 300, 100, brand="Zed")
        c.setup(vars(b), {"12v": [self.a, self.z]})
        d._SNAPS = [
            {"ts": "2026-11-24T10:00:00Z", "prices": {self.a["url"]: 256, self.z["url"]: 300}},
            {"ts": "2026-12-29T10:00:00Z", "prices": {self.a["url"]: 128, self.z["url"]: 300}},
        ]

    def tearDown(self):
        c.POOLS.clear()
        c.POOLS.update(self.saved[0])
        c.H, d._SNAPS = self.saved[1], self.saved[2]

    def test_only_weeks_with_snapshots_exist(self):
        self.assertEqual([w[1].isoformat() for w in d.weeks()], ["2026-11-24", "2026-12-29"])

    def test_no_four_weeks_column_without_four_weeks_of_history(self):
        labels = [lab for lab, _ in d._periods()]
        self.assertEqual(labels, ["This week", "First recorded week"])
        self.assertNotIn("4 weeks", d.index_table())

    def test_median_and_floor_use_recorded_prices(self):
        html = d.index_table()
        self.assertIn("$0.100 floor", html)   # 128 / 1280 Wh this week
        self.assertIn("$0.200 floor", html)   # 256 / 1280 Wh in the first week

    def test_brand_rows_need_three_models(self):
        self.assertIn("No brand has three", d.brand_table())


class Behaviour(unittest.TestCase):
    def snaps(self, *rows):
        return [(f"2026-12-{i + 1:02d}T00:00:00Z", {"u": r}) for i, r in enumerate(rows)]

    def test_whole_window_sale_needs_was_price_every_time_and_a_flat_price(self):
        m = mh.summarise(self.snaps(*[{"price": 100, "compare_at": 150, "available": True}] * 3))["u"]
        m["in_every_snapshot"] = True
        self.assertTrue(d._perpetual(m))
        moved = mh.summarise(self.snaps({"price": 100, "compare_at": 150}, {"price": 90, "compare_at": 150}))["u"]
        self.assertEqual(moved["price_changes"], 1)
        self.assertFalse(d._perpetual(moved))
        gap = mh.summarise(self.snaps({"price": 100, "compare_at": 150}, {"price": 100, "compare_at": None}))["u"]
        self.assertFalse(gap["compare_at_every_snapshot"])

    def test_days_follow_the_stock_flag(self):
        m = mh.summarise(self.snaps({"price": 1, "available": True}, {"price": 1, "available": False},
                                    {"price": 1, "available": True}))["u"]
        self.assertEqual((m["days_available"], m["days_unavailable"]), (1.0, 1.0))


class ColdColumns(unittest.TestCase):
    def setUp(self):
        self.saved = dict(d.COLD_SPECS)
        self.p = bat("Acme 12V 100Ah Battery", 256, 100)

    def tearDown(self):
        d.COLD_SPECS.clear()
        d.COLD_SPECS.update(self.saved)

    def test_unread_model_shows_a_dash_and_no_figures(self):
        d.COLD_SPECS.pop(self.p["url"], None)
        cell = d.cold_cell(self.p)
        self.assertIn("&ndash;", cell)
        self.assertNotRegex(cell, r"\d")
        self.assertEqual(d.cold_csv(self.p), [""] * 6)

    def test_unpublished_field_is_a_dash_never_borrowed(self):
        d.COLD_SPECS[self.p["url"]] = {"cutoff": "0°C (32°F)", "resume": None, "heater": None, "cont": "100A", "peak": None,
                                       "wiring": None, "par": None, "src": "x", "src_url": "https://example.com", "model": "Acme"}
        cell = d.cold_cell(self.p)
        self.assertIn("stops 0°C (32°F)</span>", cell)
        self.assertIn("<i>Heater</i> &ndash;", cell)
        self.assertNotIn("peak", cell)
        self.assertFalse(d.bms_200(self.p))

    def test_parallel_limit_blocks_a_bigger_bank(self):
        saved = dict(c.POOLS), c.H
        try:
            p = bat("Acme 12V 100Ah Battery", 200, 100)
            c.setup(vars(b), {"12v": [p]})
            d.COLD_SPECS[p["url"]] = {"par": 2, "wiring": "2P", "src": "x", "src_url": "", "model": "Acme"}
            self.assertIsNotNone(d.best_route("12v", 2500))      # 2 batteries
            self.assertIsNone(d.best_route("12v", 5000))         # would need 4
        finally:
            c.POOLS.clear()
            c.POOLS.update(saved[0])
            c.H = saved[1]


class Csv(unittest.TestCase):
    def test_old_columns_keep_their_place_and_rows_parse(self):
        p = bat("Acme 12V 100Ah Battery", 256, 100)
        rows = list(csv.reader(io.StringIO(b.prices_csv([p], "2026-12-29T06:00:23Z"))))
        self.assertEqual(rows[0][:10], ["rank", "brand", "model", "capacity_ah", "energy_wh", "price_usd", "usd_per_wh",
                                        "usd_per_kwh", "in_stock", "page"])
        self.assertEqual(len(rows[1]), len(rows[0]))
        self.assertEqual(rows[1][rows[0].index("last_updated")], "2026-12-29T06:00:23Z")
        self.assertEqual(rows[1][rows[0].index("price_source")], "maker store feed")


class History(unittest.TestCase):
    def test_lowest_row_carries_the_date_it_was_recorded(self):
        p = bat("Acme 12V 100Ah Battery", 256, 100)
        html = b.price_history_table(p, [("2026-12-01T00:00:00Z", 300.0), ("2026-12-05T00:00:00Z", 250.0),
                                         ("2026-12-09T00:00:00Z", 280.0)])
        self.assertRegex(html, r"Lowest recorded</td><td[^>]*>\$250</td><td[^>]*>\$0\.195</td><td>December 5, 2026")
        self.assertIn("2 price changes across 3 snapshots", html)


class CrossLinks(unittest.TestCase):
    def test_index_method_links_to_the_warranty_adjusted_anchor(self):
        g = {x["slug"]: x for x in c.GUIDES[c.D12]}
        method = dict(g["lifepo4-price-index"]["sections"])["Method"]
        self.assertTrue(any("/lifepo4-battery-warranty/#warranty-adjusted" in x for x in method if isinstance(x, str)))
        self.assertIn("id='warranty-adjusted'", c.WV_SECTION[1][0])
        self.assertIn(c.WV_SECTION[0], [h for h, _ in g["lifepo4-battery-warranty"]["sections"]])


class Copy(unittest.TestCase):
    def test_no_em_dashes_in_new_copy(self):
        for f in ("content_data.py", "market_history.py"):
            self.assertNotIn("\u2014", (PIPE / f).read_text(), f)


if __name__ == "__main__":
    unittest.main()
