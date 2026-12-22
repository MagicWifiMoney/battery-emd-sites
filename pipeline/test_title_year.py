"""Evergreen guide titles roll to the new year on their own.

Run: python3 -m unittest discover -s pipeline -p "test_*.py"
"""
import re
import unittest
from datetime import datetime, timezone
from pathlib import Path

import content_guides
from content_guides import GUIDES, title_year


class TitleYear(unittest.TestCase):
    def test_rolls_at_midnight_in_chicago(self):
        # 2027-01-01 05:59 UTC is still 11:59 PM on Dec 31 in Chicago.
        self.assertEqual(title_year(datetime(2027, 1, 1, 5, 59, tzinfo=timezone.utc)), "2026")
        self.assertEqual(title_year(datetime(2027, 1, 1, 6, 0, tzinfo=timezone.utc)), "2027")

    def test_no_title_keeps_the_placeholder(self):
        for guides in GUIDES.values():
            for g in guides:
                self.assertNotIn("{year}", g["title"], g["slug"])

    def test_no_literal_year_in_title_source(self):
        src = Path(content_guides.__file__).read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'^\s*"title": .*\(20\d\d\)",$', src, re.M), [])


if __name__ == "__main__":
    unittest.main()
