"""Crawl basics and page titles (Dec 29, 2026).

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import html
import json
import re
import tempfile
import unittest
from pathlib import Path

import build_sites as b
import content_compare as c

SITES = Path(__file__).resolve().parent.parent / "sites"
DOMAINS = [s["domain"] for s in b.SITES]


class Crawl(unittest.TestCase):
    def test_www_goes_to_the_apex_and_nothing_else_redirects(self):
        for d in DOMAINS:
            cfg = json.loads((SITES / d / "vercel.json").read_text())
            if "redirects" not in cfg:
                self.skipTest("sites/ not rebuilt yet")
            (r,) = cfg["redirects"]
            self.assertEqual(r["has"], [{"type": "host", "value": f"www.{d}"}])
            self.assertEqual(r["destination"], f"https://{d}/$1")

    def test_changes_from_earlier_refreshes_wait_for_the_daily_ping(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "x.json"
            f.write_text(json.dumps({"changed_at": {"a.com": {
                "https://a.com/old/": "2026-12-27T00:00:00Z", "https://a.com/recent/": "2026-12-28T20:00:00Z"}}}))
            got = b.pending_changes({"a.com": ["https://a.com/new/"]}, "2026-12-29T08:00:00Z", path=f)
        self.assertEqual(sorted(got["a.com"]), ["https://a.com/new/", "https://a.com/recent/"])

    def test_list_markup_makes_no_product_claims(self):
        p = {"title": "X 12V 100Ah", "brand": "X", "url": "u", "price": 1, "wh": 1280, "type": "bare-battery", "voltage": 12.8}
        b.PROD_URL[(b.segment(p), "u")] = "https://a.com/product/x/"
        try:
            out = b.itemlist_ld([p], None)
        finally:
            b.PROD_URL.pop((b.segment(p), "u"))
        self.assertIn("ItemList", out)
        self.assertNotIn("Offer", out)
        self.assertNotIn('"Product"', out)


class Snippets(unittest.TestCase):
    def test_descriptions_fit_and_end_cleanly(self):
        long = "First sentence that says what the page is about in plain words, and a bit more. " * 4
        out = b.meta_desc(long)
        self.assertLessEqual(len(out), 165)
        self.assertTrue(out.endswith("."))
        self.assertEqual(b.meta_desc("Short one."), "Short one.")
        self.assertLessEqual(len(b.meta_desc("word " * 80)), 165)

    def test_written_titles_and_descriptions_fit(self):
        for (d, slug), t in c.TITLE_META.items():
            self.assertLessEqual(len(t), 65, (d, slug))
        for (d, slug), t in c.DESC_META.items():
            self.assertLessEqual(len(t), 165, (d, slug))

    def test_no_two_pages_share_a_title(self):
        for d in DOMAINS:
            if not (SITES / d / "404.html").exists():
                self.skipTest("sites/ not rebuilt yet")
            seen = {}
            for f in (SITES / d).rglob("index.html"):
                if "/go/" in str(f):
                    continue
                t = html.unescape(re.search(r"<title>(.*?)</title>", f.read_text(), re.S)[1])
                self.assertNotIn(t, seen, f)
                seen[t] = f


if __name__ == "__main__":
    unittest.main()
