#!/usr/bin/env python3
"""Automated site audit (playbook rule 16, Dec 20, 2026).

Runs after every price refresh build (and weekly with --outbound) and
writes two files:
  data/audit_report.json   machine-readable results
  docs/audit-latest.md     the same, for a human or an agent to skim

Checks:
  1. Broken internal links: every same-site and sister-site <a href> in the
     built pages must resolve to a built file. /go/ redirects included.
  2. Unavailable products: catalog rows the maker store lists as not
     available, per site pool, and products that dropped out of the feed in
     the last 7 days of snapshots.
  3. Price changes: the biggest moves against the snapshot ~24h and ~7d ago.
  4. Freshness: hours since the last successful fetch (pages hide prices
     past 72h, so this warns early).
  5. Outbound routing: how many /go/ redirects send to Awin, Impact, Amazon
     or a plain maker link, per site.
  6. With --outbound: each Awin deep link is requested once (no redirect
     follow) and flagged when it points at Awin's closed-merchant page.

The audit never changes the sites and always exits 0, so it can never
block a price refresh. Problems show up in the report, not as failures.
"""
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITES = ROOT / "sites"
DOMAINS = ["48vlifepo4battery.com", "12vlifepo4battery.com",
           "24vlifepo4battery.com", "serverrackbatteries.com"]
HREF = re.compile(r'href="([^"#?]+)')


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def resolves(dom, path):
    base = SITES / dom
    path = path.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return (base / "index.html").exists()
    rel = path.lstrip("/")
    return (base / rel).is_file() or (base / rel / "index.html").exists()


def internal_links():
    broken = {}
    checked = 0
    for dom in DOMAINS:
        for f in (SITES / dom).rglob("index.html"):
            page = "/" + str(f.parent.relative_to(SITES / dom)).replace(".", "").strip("/")
            page = page if page.endswith("/") else page + "/"
            for href in HREF.findall(f.read_text(errors="ignore")):
                target = None
                if href.startswith("/") and not href.startswith("//"):
                    if href.startswith("/_vercel/") or href.startswith("/fonts/"):
                        continue
                    target = (dom, href)
                else:
                    m = re.match(r"https://(?:www\.)?([^/]+)(/.*)?$", href)
                    if m and m.group(1) in DOMAINS:
                        target = (m.group(1), m.group(2) or "/")
                if not target:
                    continue
                checked += 1
                if not resolves(*target):
                    key = f"https://{target[0]}{target[1]}"
                    broken.setdefault(key, set()).add(f"https://{dom}{page}")
    return checked, {k: sorted(v)[:5] for k, v in sorted(broken.items())}


def snapshots():
    try:
        h = json.loads((ROOT / "data" / "price_history.json").read_text())
        return sorted((s for s in h.get("snapshots", []) if s.get("ts") and s.get("prices")),
                      key=lambda s: s["ts"])
    except Exception:
        return []


def nearest_before(snaps, when):
    best = None
    for s in snaps:
        if ts(s["ts"]) <= when:
            best = s
    return best


def catalog_checks():
    data = json.loads((ROOT / "data" / "products.json").read_text())
    prods = data["products"]
    fetched = ts(data["fetched_at"])
    now = datetime.now(timezone.utc)
    by_url = {p["url"]: p for p in prods}
    unavailable = sorted({p["url"]: p for p in prods if not p.get("available", True)}.values(),
                         key=lambda p: p["title"])
    snaps = snapshots()
    out = {"fetched_at": data["fetched_at"],
           "hours_since_fetch": round((now - fetched).total_seconds() / 3600, 1),
           "products": len(by_url),
           "unavailable": [{"title": p["title"], "brand": p.get("brand"), "url": p["url"]} for p in unavailable],
           "dropped_from_feed_7d": [], "moves_24h": [], "moves_7d": []}
    if snaps:
        latest = snaps[-1]
        wk = nearest_before(snaps, ts(latest["ts"]) - timedelta(days=7))
        if wk:
            gone = sorted(set(wk["prices"]) - set(latest["prices"]))
            out["dropped_from_feed_7d"] = gone[:50]
        for key, days in (("moves_24h", 1), ("moves_7d", 7)):
            base = nearest_before(snaps, ts(latest["ts"]) - timedelta(days=days))
            if not base:
                continue
            moves = []
            for u, new in latest["prices"].items():
                old = base["prices"].get(u)
                if old and new and abs(new - old) / old >= 0.05:
                    p = by_url.get(u, {})
                    moves.append({"title": p.get("title", u), "url": u, "old": old, "new": new,
                                  "pct": round((new - old) / old * 100, 1)})
            out[key] = sorted(moves, key=lambda m: m["pct"])[:15]
            out[key + "_since"] = base["ts"]
    return out


def routing():
    res = {}
    awin = []
    for dom in DOMAINS:
        counts = {"awin": 0, "impact": 0, "amazon": 0, "maker": 0}
        for f in (SITES / dom / "go").glob("*/index.html"):
            m = re.search(r'window\.location\.replace\("([^"]+)"\)', f.read_text(errors="ignore"))
            if not m:
                continue
            d = m.group(1)
            if "awin1.com" in d:
                counts["awin"] += 1
                awin.append((dom, f.parent.name, d))
            elif "sjv.io" in d or "impact" in d or "pxf.io" in d:
                counts["impact"] += 1
            elif "amazon." in d:
                counts["amazon"] += 1
            else:
                counts["maker"] += 1
        res[dom] = counts
    return res, awin


def outbound(awin):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    flagged, ok = [], 0
    seen = set()
    for dom, slug, url in awin:
        if url in seen:
            continue
        seen.add(url)
        loc, code = "", 0
        try:
            r = opener.open(urllib.request.Request(url, headers={"User-Agent": "battery-site-audit"}), timeout=20)
            code = r.status
        except urllib.error.HTTPError as e:
            code, loc = e.code, e.headers.get("Location", "")
        except Exception as e:
            flagged.append({"site": dom, "go": slug, "problem": f"request failed: {type(e).__name__}"})
            continue
        if "closedMerchant" in loc or code >= 400:
            flagged.append({"site": dom, "go": slug, "problem": f"HTTP {code} {loc[:120]}"})
        else:
            ok += 1
    return {"awin_links_checked": len(seen), "ok": ok, "flagged": flagged}


def main():
    checked, broken = internal_links()
    cat = catalog_checks()
    route, awin = routing()
    report = {"internal_links_checked": checked, "broken_internal_links": broken,
              "catalog": cat, "outbound_routing": route}
    if "--outbound" in sys.argv:
        report["outbound_check"] = outbound(awin)
    else:
        prev = ROOT / "data" / "audit_report.json"
        try:
            old = json.loads(prev.read_text())
            if "outbound_check" in old:
                report["outbound_check"] = old["outbound_check"]
        except Exception:
            pass
    (ROOT / "data" / "audit_report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")

    warn = []
    if broken:
        warn.append(f"{len(broken)} broken internal link targets")
    if cat["hours_since_fetch"] > 24:
        warn.append(f"prices are {cat['hours_since_fetch']}h old (pages hide prices past 72h)")
    if report.get("outbound_check", {}).get("flagged"):
        warn.append(f"{len(report['outbound_check']['flagged'])} Awin links flagged")
    lines = ["# Site audit (automated)", "",
             f"Snapshot: {cat['fetched_at']}. Written by `pipeline/site_audit.py` after each refresh build.", "",
             "## Needs attention", ""]
    lines += [f"- {w}" for w in warn] or ["- Nothing flagged."]
    lines += ["", f"## Internal links", "", f"{checked} links checked, {len(broken)} broken targets."]
    for t, pages in list(broken.items())[:20]:
        lines.append(f"- {t} (linked from {pages[0]})")
    lines += ["", "## Catalog", "", f"- Products in feed: {cat['products']}",
              f"- Listed as unavailable at the maker: {len(cat['unavailable'])}",
              f"- Dropped out of the feed in the last 7 days: {len(cat['dropped_from_feed_7d'])}"]
    for key, lab in (("moves_7d", "7 days"), ("moves_24h", "24 hours")):
        mv = cat.get(key) or []
        lines += ["", f"## Biggest price moves, last {lab} (5% or more)", ""]
        lines += [f"- {m['pct']:+.1f}%: {m['title'][:80]} (${m['old']:,.0f} to ${m['new']:,.0f})" for m in mv[:10]] or ["- None."]
    lines += ["", "## Outbound routing (/go/ redirects)", ""]
    for dom, c in route.items():
        lines.append(f"- {dom}: Awin {c['awin']}, Impact {c['impact']}, Amazon {c['amazon']}, plain maker {c['maker']}")
    oc = report.get("outbound_check")
    if oc:
        lines += ["", "## Awin link check (weekly)", "",
                  f"{oc['awin_links_checked']} checked, {oc['ok']} fine, {len(oc['flagged'])} flagged."]
        lines += [f"- {x['site']} /go/{x['go']}/: {x['problem']}" for x in oc["flagged"][:20]]
    (ROOT / "docs" / "audit-latest.md").write_text("\n".join(lines) + "\n")
    print(f"[audit] {checked} internal links, {len(broken)} broken; {len(cat['unavailable'])} unavailable; "
          f"warnings: {'; '.join(warn) or 'none'}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # never block the refresh
        print(f"[audit] failed: {type(e).__name__}: {e}")
    sys.exit(0)
