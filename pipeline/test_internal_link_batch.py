"""Approved tiered internal-link batch: routes, tiers, copy, and injection.

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import unittest
from pathlib import Path
from urllib.parse import urlparse

import build_sites as b
import internal_link_batch as batch

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "sites"
DOMAINS = [
    "12vlifepo4battery.com",
    "24vlifepo4battery.com",
    "48vlifepo4battery.com",
    "serverrackbatteries.com",
]


def resolves(domain, path):
    base = SITES / domain
    if path in ("", "/"):
        return (base / "index.html").is_file()
    rel = path.lstrip("/")
    return (base / rel).is_file() or (base / rel / "index.html").is_file()


class InternalLinkBatch(unittest.TestCase):
    def test_batch_shape_and_tier_rules(self):
        self.assertEqual(len(batch.LINKS), 140)
        self.assertEqual(batch.SKIPPED, [])
        seen = set()
        per_site = {d: 0 for d in DOMAINS}
        for item in batch.LINKS:
            key = (item["domain"], item["source"], item["target"])
            self.assertNotIn(key, seen)
            seen.add(key)
            per_site[item["domain"]] += 1
            src, tgt = item["source_tier"], item["target_tier"]
            self.assertLessEqual(tgt, src)
            if src == 3:
                self.assertIn(tgt, (2, 3))
            elif src == 2:
                self.assertIn(tgt, (1, 2))
            else:
                self.fail(f"unexpected source tier {src}")
            copy = item["sentence"].replace("{link}", item["anchor"])
            self.assertNotIn("\u2014", copy)
            self.assertNotIn("\u2013", copy)
            self.assertNotIn("—", copy)
            self.assertIn("{link}", item["sentence"])
        self.assertEqual(per_site, {d: 35 for d in DOMAINS})

    def test_injection_is_editorial_and_idempotent(self):
        body = (
            '<h1>Brand</h1><p class="lede">lede</p>'
            '<div class="alertbox"><p>Leave an email and we will send one short alert.</p></div>'
            '<div class="prose"><p>This tracker has recorded 1 snapshot.</p></div>'
            '<div class="prose"><p>Eco-Worthy lists 5 models.</p></div>'
            '<h2>Keep comparing</h2>'
        )
        out = batch.apply_internal_links(
            "12vlifepo4battery.com", "/brand/eco-worthy/", body)
        self.assertIn('class="ctx-internal"', out)
        self.assertIn('href="/ice-fishing-battery-guide/"', out)
        self.assertLess(out.index("Eco-Worthy lists"), out.index("ctx-internal"))
        self.assertLess(out.index("ctx-internal"), out.index("Keep comparing"))
        self.assertNotIn("Leave an email and we will send one short alert. <a", out)
        self.assertEqual(
            batch.apply_internal_links(
                "12vlifepo4battery.com", "/brand/eco-worthy/", out),
            out,
        )

    def test_built_pages_contain_links_and_targets_resolve(self):
        sample = SITES / "12vlifepo4battery.com" / "brand" / "eco-worthy" / "index.html"
        if (not sample.exists()) or ('class="ctx-internal"' not in sample.read_text()):
            b.build()
        missing = []
        unresolved = []
        for item in batch.LINKS:
            domain = item["domain"]
            source = item["source"]
            target = item["target"]
            src_file = SITES / domain / source.strip("/") / "index.html"
            if source == "/":
                src_file = SITES / domain / "index.html"
            html = src_file.read_text()
            needle = f'href="{target}"'
            if 'class="ctx-internal"' not in html or needle not in html:
                missing.append(f"{domain}{source} -> {target}")
            if not resolves(domain, target):
                unresolved.append(f"{domain}{target}")
            # Contextual block must sit in main, not footer/nav.
            main = html.split("<main", 1)[-1].split("</main>", 1)[0]
            self.assertIn('class="ctx-internal"', main)
            self.assertNotIn("\u2014", main[main.find("ctx-internal"):main.find("ctx-internal") + 800])
        self.assertEqual(missing, [])
        self.assertEqual(unresolved, [])

    def test_affiliate_and_nav_markup_still_present(self):
        html = (SITES / "12vlifepo4battery.com" / "brand" / "eco-worthy" / "index.html").read_text()
        self.assertIn("We may earn a commission", html)
        self.assertIn('rel="nofollow sponsored noopener"', html)
        self.assertIn('aria-label="Main"', html)
        self.assertIn("Affiliate disclosure", html)


if __name__ == "__main__":
    unittest.main()
