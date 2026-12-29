#!/usr/bin/env python3
"""Stock and sale behaviour per model, read from the committed refresh snapshots.

data/price_history.json keeps prices only, and only for 365 days. Stock status
and the maker's struck-through (compare-at) price are recorded nowhere else,
but every refresh commits the full data/products.json, so git history holds
each snapshot exactly as the fetcher wrote it. This script reads those commits
(read-only: it never changes how snapshots are collected) and writes one
summary per product URL to data/market_behaviour.json.

The refresh workflow checks out one commit with no history, so this can't run
inside the build. Run it by hand on the two-week re-read round:

    python3 pipeline/market_history.py

The page prints the window and the date this file was computed, so a stale
file says so on the page instead of passing as live.
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "market_behaviour.json"
SRC = "data/products.json"


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def snapshots():
    """[(fetched_at, {url: row})] oldest first, one per distinct fetch."""
    log = subprocess.run(["git", "log", "--format=%H", "--", SRC], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    seen, out = set(), []
    for h in log:
        raw = subprocess.run(["git", "show", f"{h}:{SRC}"], cwd=ROOT, capture_output=True, text=True).stdout
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        ts = d.get("fetched_at")
        if not ts or ts in seen or not d.get("products"):
            continue
        seen.add(ts)
        # Last row per URL wins, the same rule the builder and price_history use.
        out.append((ts, {p["url"]: p for p in d["products"] if p.get("url")}))
    out.sort(key=lambda s: s[0])
    return out


def summarise(snaps):
    t_end = _ts(snaps[-1][0])
    models = {}
    for i, (ts, rows) in enumerate(snaps):
        nxt = _ts(snaps[i + 1][0]) if i + 1 < len(snaps) else t_end
        dur = (nxt - _ts(ts)).total_seconds() / 86400
        for url, p in rows.items():
            m = models.setdefault(url, {
                "brand": p.get("brand"), "title": p.get("title"), "first": ts, "n": 0,
                "days_available": 0.0, "days_unavailable": 0.0, "price_changes": 0,
                "price_first": p.get("price"), "price_min": p.get("price"), "price_max": p.get("price"),
                "compare_at_every_snapshot": True, "_last_price": None, "_last_i": None, "gaps": 0})
            price = p.get("price")
            if m["_last_price"] is not None and price != m["_last_price"]:
                m["price_changes"] += 1
            if m["_last_i"] is not None and m["_last_i"] != i - 1:
                m["gaps"] += 1
            m["_last_price"], m["_last_i"] = price, i
            m["n"] += 1
            m["last"] = ts
            m["title"] = p.get("title")
            m["price_last"] = price
            m["price_min"] = min(m["price_min"], price)
            m["price_max"] = max(m["price_max"], price)
            if p.get("available", True):
                m["days_available"] += dur
            else:
                m["days_unavailable"] += dur
            ca = p.get("compare_at")
            if not (ca and price and ca > price):
                m["compare_at_every_snapshot"] = False
    for m in models.values():
        m["in_every_snapshot"] = m["n"] == len(snaps)
        m["days_available"] = round(m["days_available"], 2)
        m["days_unavailable"] = round(m["days_unavailable"], 2)
        del m["_last_price"], m["_last_i"]
    return models


def main():
    snaps = snapshots()
    if len(snaps) < 2:
        print("[market] fewer than two committed snapshots; nothing written", file=sys.stderr)
        return 1
    models = summarise(snaps)
    out = {
        "v": 1,
        "computed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": f"git history of {SRC}: every committed price refresh",
        "window": {"first": snaps[0][0], "last": snaps[-1][0], "snapshots": len(snaps)},
        "models": dict(sorted(models.items())),
    }
    OUT.write_text(json.dumps(out, indent=0, sort_keys=True) + "\n")
    print(f"[market] {len(snaps)} snapshots, {snaps[0][0]} to {snaps[-1][0]}, {len(models)} URLs -> {OUT}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
