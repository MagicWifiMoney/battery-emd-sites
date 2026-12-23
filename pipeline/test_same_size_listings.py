"""The 24V 230Ah listing comparison must only say what the rows support.

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import unittest
from unittest import mock

import build_sites as b

SITE = {"domain": "24vlifepo4battery.com"}
C = {"slug": "24v-230ah-lifepo4-battery"}
TS = [f"2026-11-2{d}T12:00:00Z" for d in range(1, 5)]


def row(title, price, ah=230.0, wh=5888, brand="LiTime", available=True):
    return {"title": title, "brand": brand, "price": price, "ah": ah, "wh": wh, "voltage": 25.6,
            "price_per_wh": round(price / wh, 3), "available": available, "type": "bare-battery",
            "url": "https://example.com/" + title.replace(" ", "-")}


TRUCK, RV = row("24V 230Ah for Truck", 1000), row("24V 230Ah for RV", 1000)
HOT_TRUCK = row("24V 230Ah Self Heating for Truck", 1050)
HOT_RV = row("24V 230Ah Self Heating for RV", 1050)
SMALL = row("24V 100Ah", 400, ah=100.0, wh=2560)


def render(sub, pool, changed=None, fed=True):
    changed = changed or {}
    tracked = sub + (pool if fed else [])
    snaps = [{"ts": t, "prices": {p["url"]: changed.get((p["url"], t), p["price"]) for p in tracked}} for t in TS]
    with mock.patch.object(b, "load_snapshots", lambda: snaps), mock.patch.object(b, "_SNAP_CACHE", snaps):
        return b.same_size_listings(SITE, C, sub, pool)


class SameSizeListings(unittest.TestCase):
    def test_matching_prices_and_heater_gap(self):
        html, faqs = render([TRUCK, RV, HOT_TRUCK, HOT_RV], [SMALL])
        self.assertEqual(html.count("had the same price in all 4 snapshots"), 2)
        self.assertIn("$50.00 today, or 5.0% more", html)
        self.assertIn("costs $200 more and stores 768Wh more", html)
        self.assertIn("$0.260/Wh", html)
        self.assertEqual(len(faqs), 2)

    def test_reports_a_split_and_which_side_cost_more(self):
        html, _ = render([TRUCK, RV], [SMALL], {(RV["url"], TS[1]): 1209})
        self.assertIn("different prices in 1 of 4 snapshots, on November 22, 2026, "
                      "when the RV listing cost up to $209 more", html)
        html, _ = render([TRUCK, RV], [SMALL], {(TRUCK["url"], TS[1]): 1209})
        self.assertIn("when the truck listing cost up to $209 more", html)

    def test_no_heater_claim_when_heated_is_out_of_stock(self):
        html, faqs = render([TRUCK, RV, dict(HOT_TRUCK, available=False)], [SMALL])
        self.assertNotIn("What the heater adds", html)
        self.assertEqual(len(faqs), 1)

    def test_two_small_packs_dearer_than_one(self):
        html, _ = render([TRUCK, RV], [dict(SMALL, price=600)])
        self.assertIn("does not cost more", html)

    def test_hand_entered_price_is_never_compared(self):
        html, _ = render([TRUCK, RV], [SMALL], fed=False)
        self.assertNotIn("two 100Ah packs", html)

    def test_silent_with_mixed_brands_or_on_other_pages(self):
        self.assertEqual(render([TRUCK, row("24V 230Ah", 900, brand="Other")], [SMALL]), ("", []))
        self.assertEqual(b.same_size_listings(SITE, {"slug": "solar-batteries"}, [TRUCK, RV], [SMALL]), ("", []))


if __name__ == "__main__":
    unittest.main()
