#!/usr/bin/env python3
"""
build_sites.py - render the four EMD sites from data/products.json.

Sites (each standalone, no redirects, cross-linked):
  48vlifepo4battery.com   - 48V bare + rack batteries
  12vlifepo4battery.com   - 12V bare batteries
  24vlifepo4battery.com   - 24V bare batteries
  serverrackbatteries.com - server-rack batteries

Playbook rules baked in (Notion AEO/GEO Playbook, Part 3):
  * All text in raw HTML (SSR static), JSON-LD, sitemap, robots allowing AI crawlers
  * Answer-first intros with live numbers + dates (quotable)
  * Affiliate disclosure + method on every site; no invented ratings; no fake was-prices
    (compare_at shown only when the maker feed itself lists it)
  * Focused page counts (~9-11 pages/site), no thin-page spam
Compliance: maker-store prices only; Amazon appears only as a no-price search
link on product pages, tagged with the Associates tag in
config/affiliate_links.json (no Amazon prices are ever shown). Affiliate swap point: product url field -
after Awin/Impact approval the fetcher/config maps urls to network deep links.
Freshness: prices carry the fetched_at date in copy; a JS guard hides numeric
prices when data is >72h old and shows "Check price" instead.
"""
import json, re, html, statistics, hashlib, shutil, math
from pathlib import Path
from datetime import datetime, timezone

try:
    from content_guides import GUIDES
except ImportError:
    GUIDES = {}

try:
    from internal_link_batch import apply_internal_links
except ImportError:
    def apply_internal_links(domain, path, body):
        return body

import content_compare  # noqa: E402  comparison pages, tables and sitemap rules (Dec 28, 2026)
import content_data  # noqa: E402  price index, market behaviour, kWh ranking, cold/BMS specs (Dec 29, 2026)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "products.json"
OUT = ROOT / "sites"

# ---------- classification ----------
def volts(p):
    if p.get("voltage"):
        return float(p["voltage"])
    m = re.search(r"\b(12\.8|25\.6|38\.4|51\.2|12|24|36|48)\s?v\b", p["title"], re.I)
    if m:
        return float(m.group(1))
    if p.get("ah") and p.get("wh"):
        return round(p["wh"] / p["ah"], 1)
    return None

def ah_of(p):
    if p.get("ah"):
        return float(p["ah"])
    if p.get("wh") and volts(p):
        return p["wh"] / volts(p)
    return None

def segment(p):
    if p["type"] == "rack-battery":
        return "rack"
    if p["type"] == "bare-battery":
        v = volts(p)
        if v and v >= 44: return "48v"
        # 24V guard: a row whose voltage comes ONLY from title text (no
        # rated voltage and no rated Ah in the feed) is not classifiable -
        # e.g. LiTime's RV conversion-kit listing, whose variants span
        # 12V/24V systems under one shared URL and whose "Wh" is a
        # kWh/day usage figure, not rated storage.
        if v and 22 <= v <= 28 and not (p.get("voltage") is None and p.get("ah") is None):
            return "24v"
        if v and 11 <= v <= 14.5: return "12v"
    return None

def title_has(p, *words):
    t = p["title"].lower()
    return any(w in t for w in words)

# ---------- formatting ----------
# Display-title corrections for garbled strings in maker feeds. Literal
# pairs only, each verified in the live feed - no fuzzy rewriting. Applied
# to the in-memory catalog inside build() AFTER slug assignment, so a
# correction can never change a product URL; stored data and feed
# matching are never touched.
TITLE_FIXES = {
    "Home Energy Stroage": "Home Energy Storage",
    "40Ah4 8V": "40Ah 48V",
}

def fix_display_title(t):
    for bad, good in TITLE_FIXES.items():
        if bad in t:
            t = t.replace(bad, good)
    # House style: no em dashes in copy. The fetcher joins product and
    # variant titles with one, and some maker titles carry their own.
    # Display only; catalog data and slugs are untouched.
    t = t.replace(" \u2014 ", " - ").replace("\u2014", "-")
    # Playbook refresh (Dec 20, 2026): maker sale banners and emoji
    # ("\u26a1Flash Sale\u26a1") are promotions, not product names; they
    # leaked into H1s, title tags and the 12V 100Ah snapshot passage.
    t = re.sub(r"\u26a1?\s*flash\s*sale\s*\u26a1?", "", t, flags=re.I)
    t = re.sub(r"[\u26a1\U0001F300-\U0001FAFF]\ufe0f?", "", t)
    t = re.sub(r"\s{2,}", " ", t).strip()
    return t

# Display names (Dec 18, 2026): tables, top-pick cards, class tables and
# deals rows show a short name: sale banners, emoji, trademark marks and
# repeated variant suffixes ('- 1 Pack ...') are dropped and the brand is
# prefixed when the maker title omits it. Display only: product page H1s,
# title tags, JSON-LD, slugs and the catalog keep the full maker title.
_NOISE = re.compile(r'⚡?\s*flash\s*sale\s*⚡?|[⚡®™]|[\U0001F300-\U0001FAFF\u2600-\u27BF]\ufe0f?', re.I)
_PACK = re.compile(r'^(?:\d+\s*(?:x\s*)?)?(?:pack|packs|unit|units|pcs|pc|set)\b[\w\s.()/-]*$|^\d+\s*(?:pack|unit)s?\b.*$', re.I)
def _toks(s): return set(re.findall(r'[a-z0-9]+', s.lower()))
def short_name(title, brand):
    s = _NOISE.sub('', title.replace('\u2014', ' - '))
    parts = re.split(r'\s+-\s+', s)
    head, tail = parts[0], parts[1:]
    keep = []
    for t in tail:
        tt = _toks(t)
        if _PACK.match(t.strip()):
            continue
        if tt and len(tt & _toks(head)) / len(tt) >= 0.6:
            continue
        keep.append(t)
    s = ' - '.join([head] + keep)
    s = re.sub(r'\s*[|｜]\s*', ', ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip(' ,-')
    if re.sub(r'[^a-z0-9]', '', brand.lower()) not in re.sub(r'[^a-z0-9]', '', s.lower()):
        s = f'{brand} {s}'
    return s


def money(x): return f"${x:,.0f}" if x >= 100 else f"${x:,.2f}"
def ppw(p): return p["price_per_wh"]
def cap_label(p):
    a = p.get("display_ah") or ah_of(p)
    if a: return f"{a:,.0f}Ah · {p['wh']:,.0f}Wh"
    return f"{p['wh']:,.0f}Wh"

# Shared look and behaviour live in pipeline/assets/site.css and site.js and
# are inlined into every page (no extra request before first paint).
ASSETS = ROOT / "pipeline" / "assets"

def _min_css(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    return re.sub(r"\s*\n\s*", "", t)

def _min_js(t):
    t = re.sub(r"^\s*/\*.*?\*/\s*$", "", t, flags=re.S | re.M)
    return "\n".join(l.strip() for l in t.splitlines() if l.strip())

CSS = _min_css((ASSETS / "site.css").read_text())
JS = "<script>\n" + _min_js((ASSETS / "site.js").read_text()) + "\n</script>"
# Same-site links are prefetched on hover, so the next page opens at once.
# /go/ must stay excluded: those pages count clicks and lead to merchants.
SPECULATION = ('<script type="speculationrules">' + json.dumps({"prefetch": [{
    "where": {"and": [{"href_matches": "/*"}, {"not": {"href_matches": "/go/*"}},
                      {"not": {"selector_matches": "[rel~=nofollow]"}}]},
    "eagerness": "moderate"}]}) + "</script>")

def esc(s): return html.escape(str(s), quote=True)

# ---------- affiliate links ----------
# config/affiliate_links.json maps maker hosts to network deep-link
# templates. Only status "joined" programs apply. The catalog url stays the
# product's identity (slugs, history, dedupe); only outbound hrefs change.
# LINK POLICY (Jay, 2026-12-05): outbound Buy/View hrefs go ONLY to a
# joined affiliate partner's tracked deep link, or to Amazon with the
# Associates tag. A product with no joined program never renders its plain
# maker URL as a buy link - it renders the Amazon search link instead.
# When a pending brand flips to "joined", its pages automatically return
# to tracked maker deep links on the next build.
from urllib.parse import quote as _quote, urlparse as _urlparse
_AFF = None

def affiliate_url(url):
    global _AFF
    if _AFF is None:
        try:
            cfg = json.loads((ROOT / "config" / "affiliate_links.json").read_text())
            _AFF = [p for p in cfg.get("programs", []) if p.get("status") == "joined"]
        except Exception:
            _AFF = []
    host = (_urlparse(url).hostname or "").lower()
    for prog in _AFF:
        if any(host == h or host.endswith("." + h) for h in prog.get("hosts", [])):
            return prog["template"].replace("{url}", _quote(url, safe=""))
    return url

def out(p):
    """The product's outbound Buy/View href under the link policy: the
    joined partner's tracked deep link when affiliate_url rewrote the
    catalog url; otherwise the Amazon search link (Associates tag, no
    Amazon price shown); the plain maker URL only if no Amazon tag is
    configured at all."""
    aff = affiliate_url(p["url"])
    if aff != p["url"]:
        return aff
    return amazon_url(p) or p["url"]

# ---------- click layer (/go/ redirects, added 2026-12-08, Mila playbook run) ----------
# Every outbound Buy/View href routes through a same-portfolio /go/<slug>/
# redirect page on the product's home site (pattern: the pre-existing
# /go/medium-48v-cost/ parasite redirect). The /go/ page redirects instantly
# to the policy destination (out() / amazon_url()) and carries the tracking:
# Awin destinations get a per-product clickref (segment-slug), so clicks and
# commissions are attributable per product in Awin reporting from day one.
# A cookieless analytics beacon can be added later via
# config/click_tracking.json {"beacon_js": "..."} - it is injected into every
# /go/ page before the redirect fires. /go/ pages are noindex and never join
# the sitemap. Generated slugs are manifest-tracked (go/.generated.json) so
# stale product pages are cleaned without touching hand-made /go/ pages.
_CLICK_BEACON = None

def _click_beacon():
    global _CLICK_BEACON
    if _CLICK_BEACON is None:
        try:
            cfg = json.loads((ROOT / "config" / "click_tracking.json").read_text())
            _CLICK_BEACON = cfg.get("beacon_js") or ""
        except Exception:
            _CLICK_BEACON = ""
    return _CLICK_BEACON

def go_slug(p):
    return SLUG_OF.get((segment(p), p["url"]))

def _clickref(p):
    return f"{segment(p)}-{go_slug(p) or 'x'}"[:50]

def dest_url(p, amazon=False):
    """Final destination behind a /go/ page, with the network click
    reference appended on Awin deep links."""
    d = amazon_url(p) if amazon else out(p)
    if d and "awin1.com" in d:
        d += ("&" if "?" in d else "?") + "clickref=" + _quote(_clickref(p), safe="")
    return d

def go_url(p, amazon=False):
    """The /go/ redirect URL for this product (absolute, on its home site).
    Falls back to the direct destination when the product has no slug."""
    slug = go_slug(p)
    dom = HOME_DOMAIN.get(segment(p))
    if not slug or not dom:
        return amazon_url(p) or out(p) if amazon else out(p)
    return f"https://{dom}/go/{slug}{'-amazon' if amazon else ''}/"

def go_page(p, dest):
    beacon = _click_beacon()
    beacon_js = f"<script>{beacon}</script>\n" if beacon else ""
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"robots\" content=\"noindex, nofollow\">\n"
            f"<title>Redirecting to {esc(p['brand'])}…</title>\n"
            f"<meta http-equiv=\"refresh\" content=\"1; url={esc(dest)}\">\n"
            f"{beacon_js}<script>var gone=0;function go(){{if(gone)return;gone=1;window.location.replace({json.dumps(dest)});}}"
            "setTimeout(go,600);</script>\n"
            "<script defer src=\"/_vercel/insights/script.js\" onload=\"setTimeout(go,150)\" onerror=\"go()\"></script>\n"
            "</head>\n<body>\n"
            f"<p>Redirecting to {esc(p['title'])} at {esc(p['brand'])}'s store. "
            "This site's outbound links pass through this redirect so clicks can be counted; "
            "the destination is the affiliate link for this product. "
            f"If nothing happens, <a href=\"{esc(dest)}\" rel=\"nofollow sponsored noopener\">continue here</a>.</p>\n"
            "</body>\n</html>\n")

def amazon_url(p):
    """Amazon search link (no price shown - Amazon only permits prices from
    its own API) for this model, tagged with the Associates tag. None when
    no tag is configured."""
    global _AMZ
    try:
        _AMZ
    except NameError:
        try:
            cfg = json.loads((ROOT / "config" / "affiliate_links.json").read_text())
            _AMZ = (cfg.get("amazon") or {}).get("tag") or None
        except Exception:
            _AMZ = None
    if not _AMZ:
        return None
    parts = [p["brand"]]
    ci, a = class_int(p), ah_of(p)
    if ci and a:
        parts += [f"{ci}V", f"{int(round(a))}Ah"]
    parts.append("LiFePO4 battery")
    return ("https://www.amazon.com/s?k=" + _quote(" ".join(parts), safe="")
            + "&tag=" + _quote(_AMZ, safe=""))

AMAZON_DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
SHOPPING_DISCLOSURE = ('<p class="muted">We may earn a commission if you buy through these shopping links.</p>')

def buy_button_label(p, default, show_destination):
    if not show_destination:
        return default
    amazon = amazon_url(p)
    return "Search Amazon" if amazon and out(p) == amazon else "View at maker"


# Quick filter chips (2026-12-19). Capacity bands and feature chips are only
# shown when they match at least 2 rows and not every row, so a chip never
# leads to an empty table or a no-op. Features come from the maker's own
# product title (Bluetooth, self-heating) or the maker's own struck-through
# price (on sale), never from guesses.
CAP_BANDS = [("lt100", "Under 100Ah", 0, 99.5), ("100", "100Ah", 99.5, 100.5),
             ("101_199", "101 to 199Ah", 100.5, 199.5), ("200", "200Ah", 199.5, 200.5),
             ("200up", "Over 200Ah", 200.5, 1e9)]
WH_BANDS = [("lt5k", "Under 5kWh", 0, 4999.5), ("5k", "5 to 10kWh", 4999.5, 10000.5),
            ("10kup", "Over 10kWh", 10000.5, 1e9)]

def _row_feats(p):
    t = (p.get("title") or "").lower()
    f = []
    if "bluetooth" in t or re.search(r"\bbt\b", t):
        f.append("bt")
    if re.search(r"self[- ]?heat|\bheat(?:ed|ing)\b|liheat|duoheat", t):
        f.append("heat")
    if p.get("compare_at") and p["compare_at"] > p["price"]:
        f.append("sale")
    return f

def _band(p, bands, use_wh):
    v = p.get("wh") if use_wh else ah_of(p)
    if not v:
        return ""
    for key, _lab, lo, hi in bands:
        if lo <= v < hi:
            return key
    return ""

def filter_chips(rows, specs=False):
    """(chips html, use_wh). Bands by Ah; by kWh when Ah gives fewer than
    two useful bands (server racks are nearly all 48V 100Ah)."""
    n = len(rows)
    def band_chips(use_wh):
        bands = WH_BANDS if use_wh else CAP_BANDS
        out = []
        for key, lab, _lo, _hi in bands:
            c = sum(1 for p in rows if _band(p, bands, use_wh) == key)
            if 2 <= c < n:
                out.append(f'<button type="button" class="fchip" data-g="cap" data-f="{key}" aria-pressed="false">{lab} <i>{c}</i></button>')
        return out
    use_wh = False
    cap = band_chips(False)
    if len(cap) < 2:
        alt = band_chips(True)
        if len(alt) >= 2:
            use_wh, cap = True, alt
    feats = []
    live = sum(1 for p in rows if p.get("available", True))
    if 2 <= live < n:
        feats.append(f'<button type="button" class="fchip" data-g="stock" data-f="1" aria-pressed="false">{'In stock' if _stk(*(p for p in rows if p.get("available", True))) == "in stock" else "Open for orders"} <i>{live}</i></button>')
    for key, lab in (("sale", "On sale"), ("bt", "Bluetooth"), ("heat", "Self-heating")):
        c = sum(1 for p in rows if key in _row_feats(p))
        if 2 <= c < n:
            feats.append(f'<button type="button" class="fchip" data-g="{key}" data-f="1" aria-pressed="false">{lab} <i>{c}</i></button>')
    c = sum(1 for p in rows if content_data.bms_200(p)) if specs else 0
    if 2 <= c < n:
        feats.append(f'<button type="button" class="fchip" data-g="bms" data-f="1" aria-pressed="false">BMS 200A+ <i>{c}</i></button>')
    if not cap and not feats:
        return "", use_wh
    # a thin rule between the feature chips and the size chips
    sep = '<span class="fsep" aria-hidden="true"></span>' if feats and cap else ""
    return ('<div class="fchips" role="group" aria-label="Quick filters">' + "".join(feats) + sep + "".join(cap)
            + '</div><div class="fstate"><span class="fcount" id="fcount" aria-live="polite"></span></div>'), use_wh

def name_html(p):
    """Short product name with the brand in bold, as plain text otherwise."""
    n = short_name(p["title"], p["brand"])
    m = re.match(r"[\s-]*".join(re.escape(c) for c in re.sub(r"[^A-Za-z0-9]", "", p["brand"])) + r"\b", n, re.I)
    if not m or m.end() >= len(n):
        return esc(n)
    return f'<b>{esc(p["brand"])}</b> {esc(n[m.end():].strip(" ,-"))}'

def ppw_bar(p, top):
    return (f'<div class="pwc"><span class="bar" aria-hidden="true"><i style="--w:{min(100, ppw(p) / top * 100):.0f}"></i></span>'
            f'<span class="ppw">${ppw(p):.3f}</span></div>')

def hand_checked_note(rows):
    """Say which rows' prices are read by hand, and when they were last read."""
    hand = [p for p in rows if p.get("checked")]
    if not hand:
        return ""
    names = " and ".join(sorted({p["brand"] for p in hand}))
    a, z = min(p["checked"] for p in hand), max(p["checked"] for p in hand)
    when = f"on {_long_date(a)}" if a == z else f"between {_long_date(a)} and {_long_date(z)}"
    return (f'<p class="muted">{esc(names)} prices are read by hand on the maker\'s own product pages, last {when}. '
            'Every other price refreshes several times a day.</p>')

def table_html(rows, show_brand_filter=False, tid="t", show_buy_destination=False, specs=False):
    brands = sorted({p["brand"] for p in rows})
    ctrl = ""
    use_wh = False
    if show_brand_filter:
        opts = "".join(f'<option value="{esc(b)}">{esc(b)}</option>' for b in brands)
        chips, use_wh = filter_chips(rows, specs)
        ctrl = (f'<div class="controls"><input id="q" type="search" aria-label="Search products" placeholder="Search: 100Ah, Bluetooth, golf cart">'
                f'<select id="brandf" aria-label="Filter by brand"><option value="">All brands</option>{opts}</select></div>'
                + chips)
    bands = WH_BANDS if use_wh else CAP_BANDS
    # No badge when nothing here can be ordered (the frozen 12V site keeps it).
    _instock = [p for p in rows if p.get("available", True)] or (rows if content_compare.frozen() else [])
    best_url = min(_instock, key=ppw)["url"] if _instock else None
    # bar scale stops at twice the median, so one outlier cannot flatten the rest
    top = min(max(map(ppw, rows)), 2 * statistics.median(map(ppw, rows))) if rows else 1
    trs = []
    for i, p in enumerate(rows):
        was = f' <span class="was">{money(p["compare_at"])}</span>' if p.get("compare_at") and p["compare_at"] > p["price"] else ""
        a = ah_of(p)
        title_cell = _plink(p, name_html(p))
        is_best = p["url"] == best_url
        wait = content_compare.ships_later(p)  # "preorder", "backordered" or ""
        tags = (f'<span class="besttag">Best value {"to order" if wait else "in stock"}</span>' if is_best else "") \
            + (f'<span class="oos">{wait.capitalize()}</span>' if wait else "" if p.get("available", True) else '<span class="oos">Check stock</span>')
        if tags:
            tags = f'<span class="tags">{tags}</span>'
        fattr = ""
        if show_brand_filter:
            fattr = (f' data-cap="{_band(p, bands, use_wh)}"'
                     + (' data-stock="1"' if p.get("available", True) else "")
                     + "".join(f' data-{k}="1"' for k in _row_feats(p))
                     + (' data-bms="1"' if specs and content_data.bms_200(p) else ""))
        label = buy_button_label(p, "View deal", show_buy_destination)
        alt = buy_button_label(p, "Check price", show_buy_destination)
        best_cls = ' class="best"' if is_best else ""
        trs.append(
            f'<tr data-i="{i}" data-p="{money(p["price"])}" data-brand="{esc(p["brand"])}" data-s="{esc(p["title"])}"{fattr}{best_cls}>'
            f'<td class="rk">{i + 1}</td>'
            f'<td class="t">{title_cell}{tags}</td>'
            f'<td class="num cp" data-v="{a or 0}">{cap_label(p)}</td>'
            f'<td class="num pc pricedata" data-v="{p["price"]}">{money(p["price"])}{was}</td>'
            f'<td class="num pw pricedata" data-v="{ppw(p)}">{ppw_bar(p, top)}</td>'
            f'<td class="num kw pricedata" data-v="{ppw(p)*1000}">${ppw(p)*1000:,.0f}</td>'
            + (content_data.cold_cell(p) if specs else "")
            + f'<td class="num by"><a class="buy" href="{esc(go_url(p))}" rel="nofollow sponsored noopener" target="_blank"'
            + (f' data-alt="{esc(alt)}"' if alt != label else "") + f'>{esc(label)}</a></td></tr>')
    # Long tables show 25 rows (12 on phones) until "Show all" is pressed.
    # Every row is in the HTML; without JavaScript nothing is hidden.
    more = ""
    if len(rows) > 14:
        more = (f'<script>document.getElementById("tw-{tid}").setAttribute("data-cap","1")</script>'
                f'<p class="showall{"" if len(rows) > 25 else " m"}"><button type="button" id="showall-{tid}">Show all {len(rows)} models</button></p>')
    def th(label, cls, sorted_=""):
        return f'<th scope="col" class="{cls}"{sorted_}><button type="button" class="sort">{label}</button></th>'
    return (ctrl + f'<div class="tw rank" id="tw-{tid}"><table id="{tid}">'
            '<caption class="sr">Batteries ranked by price per watt-hour, cheapest first</caption><thead><tr>'
            '<th scope="col" class="rk">#</th>' + th("Battery", "t") + th("Capacity", "num cp") + th("Price", "num pc")
            + th("$/Wh", "num pw", ' aria-sort="ascending"') + th("$/kWh", "num kw")
            + (th("Cold and BMS (maker's figures)", "num sp") if specs else "")
            + '<th scope="col" class="by"><span class="sr">Store link</span></th></tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table></div>' + more + hand_checked_note(rows)
            + (content_data.cold_note(rows) if specs else ""))

def spread_html(rows, me=None, note="", sizes=False):
    """One dot per tracked model on a $/Wh scale, stacked where prices match.
    Plain positioned HTML, so it scales to any width; the ranked table on the
    same page holds the same numbers. Values past the end of the scale are
    parked on a last tick marked '+', never dropped."""
    if len(rows) < 6:
        return ""
    vals = [ppw(p) for p in rows]
    med, lo, hi = statistics.median(vals), min(vals), max(vals)
    capped = hi > 2.4 * med
    end = 2 * med if capped else hi
    step = next(st for st in (.01, .02, .05, .1, .2, .5, 1, 2) if math.ceil(end / st - 1e-9) - math.floor(lo / st + 1e-9) <= 6)
    d0 = math.floor(lo / step + 1e-9) * step
    d1 = math.ceil(end / step - 1e-9) * step
    x = lambda v: 1.5 + 97 * (min(v, d1) - d0) / (d1 - d0)
    live = [p for p in rows if p.get("available", True)] or rows
    best = min(live, key=ppw)
    bins, dots = {}, []
    whs = [math.log(p["wh"]) for p in rows]
    w0, w1 = min(whs), max(whs)
    # second view: same dots, height = battery size (log scale)
    sizes = sizes and math.exp(w1 - w0) >= 2.5
    fy = lambda wh: (math.log(wh) - w0) / (w1 - w0)
    for i, p in enumerate(rows):
        b = round(x(ppw(p)) / 97 * 40)
        n = bins.get(b, 0)
        bins[b] = n + 1
        cls = " ".join(c for c, on in (("o", not p.get("available", True)), ("b", p["url"] == best["url"]),
                                       ("me", me is not None and p["url"] == me["url"])) if on)
        dots.append(f'<i data-i="{i}" style="--x:{min(98.5, b / 40 * 97):.1f};--n:{n}'
                    + (f';--tx:{x(ppw(p)):.1f};--y:{fy(p["wh"]):.2f}' if sizes else "") + '"' + (f' class="{cls}"' if cls else "") + '></i>')
    ticks, t = [], d0
    while t <= d1 + 1e-9:
        lab = f'${t:.2f}' + ("+" if capped and t > d1 - step / 2 else "")
        ticks.append(f'<span style="--x:{x(t):.1f}">{lab}</span>')
        t += step
    has_o = any(not p.get("available", True) for p in rows)
    key = note or f'<b>Each dot is one battery.</b> Further left is cheaper energy{"; hollow means check stock" if has_o else ""}.'
    alt = (f'Price per watt-hour of {len(rows)} batteries: lowest ${lo:.3f}, median ${med:.3f}, highest ${hi:.3f}.')
    ctl = "<span>Price per watt-hour</span>"
    ylab = ""
    if sizes:
        ctl = ('<span class="seg" role="group" aria-label="Chart view"><button type="button" aria-pressed="true">By price</button>'
               '<button type="button" aria-pressed="false" data-sz>By price and size</button></span>')
        kwh = lambda v: f"{v / 1000:.1f}".rstrip("0").rstrip(".") + "kWh"
        lw, hw = min(p["wh"] for p in rows), max(p["wh"] for p in rows)
        mid = statistics.median_low(p["wh"] for p in rows)
        marks = [lw] + ([mid] if .18 < fy(mid) < .82 else []) + [hw]
        ylab = "".join(f'<span class="yl" style="--y:{fy(w):.2f}">{kwh(w)}</span>' for w in marks)
    bx = min(98.5, round(x(ppw(best)) / 97 * 40) / 40 * 97)  # same column as its dot
    low = (f'<span class="med lowm" style="--x:{bx:.1f};--tx:{x(ppw(best)):.1f}"><span>cheapest {'to order' if content_compare.ships_later(best) else _stk(best)} ${ppw(best):.3f}</span></span>' if x(med) - bx > 3 else "")
    return (f'<figure class="spread pricedata{" two-v" if sizes else ""}" style="--rows:{max(bins.values())}"><figcaption><span>{key}</span>'
            f'{ctl}</figcaption>'
            f'<div class="dots" role="img" aria-label="{alt}">{ylab}{low}<span class="med" style="--x:{x(med):.1f}"><span>median ${med:.3f}</span></span>'
            f'{"".join(dots)}</div><div class="ax{" many" if len(ticks) == 7 else ""}" aria-hidden="true">{"".join(ticks)}</div></figure>')

def linechart_html(pts, fmt, label):
    """Step line of recorded values [(iso timestamp, value)], one point a day.
    Nothing is interpolated. Returns '' for a flat or very short series."""
    daily = {}
    for ts, v in pts:
        daily[ts[:10]] = (ts, v)
    pts = [daily[k] for k in sorted(daily)]
    vals = [v for _, v in pts]
    if len(pts) < 3 or max(vals) == min(vals):
        return ""
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * .2
    t0, t1 = _parse_ts(pts[0][0]).timestamp(), _parse_ts(pts[-1][0]).timestamp()
    fx = lambda ts: (_parse_ts(ts).timestamp() - t0) / (t1 - t0) * 100
    fy = lambda v: (hi + pad - v) / (hi - lo + 2 * pad) * 100
    P = [(round(fx(ts), 1), round(fy(v), 1), fmt(v), _parse_ts(ts).strftime("%b %d").replace(" 0", " ")) for ts, v in pts]
    d = f"M{P[0][0]},{P[0][1]}" + "".join(f"H{a[0]}V{a[1]}" for a in P[1:])
    now = P[-1]
    # first day at the recorded low, marked on the line unless that is today
    low = next(a for a, (_, v) in zip(P, pts) if v == lo)
    side = "r" if low[0] > 60 else ""
    lowmark = (f'<span class="lo" style="left:{low[0]}%;top:{low[1]}%"></span><span class="lol {side}" style="left:{low[0]}%;top:{low[1]}%">'
               f'Low {low[2]}, {low[3]}</span>') if vals[-1] != lo else ""
    grid = "".join(f'<span class="g" style="top:{fy(v):.1f}%"></span>'
                   + (f'<span class="y" style="top:{fy(v):.1f}%">{fmt(v)}</span>' if abs(fy(v) - now[1]) > 11 and not (v == lo and lowmark) else "")
                   for v in (hi, lo))
    return (f'<figure class="lc pricedata" data-p="{esc(json.dumps(P, separators=(",", ":")))}"><div class="plot" role="img" aria-label="{esc(label)}">'
            f'{grid}<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path class="wash" d="{d}V100H0Z"/><path d="{d}" fill="none" stroke="var(--accs)" '
            f'stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>'
            f'{lowmark}<span class="xh"></span><span class="end" style="left:100%;top:{now[1]}%"></span><span class="cur"></span>'
            f'<span class="y now" style="top:{now[1]}%">{now[2]}</span></div>'
            f'<div class="x" aria-hidden="true"><span>{P[0][3]}</span><span>{now[3]}</span></div></figure>')

def buys_html(items, note=""):
    """What $100 buys, drawn as batteries: one cell is 50Wh. items is a list
    of (label, $/Wh)."""
    whs = [(lab, 100 / v) for lab, v in items]
    n = math.ceil(max(w for _, w in whs) / 50)
    lis = "".join(f'<li><span class="bl">{lab}</span><span class="bt"><i style="--w:{w / 50 / n * 100:.1f}"></i></span>'
                  f'<b>{w:,.0f}Wh</b></li>' for lab, w in whs)
    return (f'<figure class="buys pricedata" style="--c:{n}"><figcaption><b>What $100 buys</b>'
            f'<span>One cell is 50Wh of rated energy.{note}</span></figcaption><ul>{lis}</ul></figure>')

def pool_buys(rows):
    if len(rows) < 5:
        return ""
    live = [p for p in rows if p.get("available", True)] or rows
    lo, hi = min(live, key=ppw), max(rows, key=ppw)
    return buys_html([(f'Cheapest {_stk(lo)}<small>{esc(lo["brand"])}</small>', ppw(lo)),
                      (f'Median<small>of {len(rows)} models</small>', statistics.median(map(ppw, rows))),
                      (f'Dearest tracked<small>{esc(hi["brand"])}</small>', ppw(hi))])

def movers_html(rows, n=6):
    """Small charts of the biggest recorded price moves among these models
    since tracking began. Real snapshots only."""
    snaps = load_snapshots()
    if len(snaps) < 3:
        return ""
    first, mv = snaps[0]["prices"], []
    for p in rows:
        a = first.get(p["url"])
        link = PROD_URL.get((segment(p), p["url"]))
        if not a or not link or not p.get("available", True):
            continue
        pct = (p["price"] - a) / a * 100
        if abs(pct) >= 3:
            mv.append((pct, a, p, link))
    if len(mv) < 3:
        return ""
    top, per = [], {}
    for m in sorted(mv, key=lambda m: -abs(m[0])):
        b = m[2]["brand"]
        per[b] = per.get(b, 0) + 1
        if per[b] <= 2:  # one brand's bundles must not fill the grid
            top.append(m)
    mv = sorted(top[:n] if len(top) >= n else top[:3], key=lambda m: m[0])
    if len(mv) < 3:
        return ""
    t0, t1 = _parse_ts(snaps[0]["ts"]).timestamp(), _parse_ts(snaps[-1]["ts"]).timestamp()
    out_ = []
    for pct, a, p, link in mv:
        daily = {ts[:10]: (ts, v) for ts, v in price_series(p["url"])}
        vals = [v for _, v in daily.values()] + [p["price"]]
        lo, hi = min(vals), max(vals)
        xy = [((_parse_ts(ts).timestamp() - t0) / (t1 - t0) * 100, (hi - v) / (hi - lo) * 100) for ts, v in (daily[k] for k in sorted(daily))]
        d = f"M0,{xy[0][1]:.1f}"
        last = xy[0][1]
        for x_, y_ in xy[1:]:
            if abs(y_ - last) > .05:
                d += f"H{x_:.1f}V{y_:.1f}"
                last = y_
        d += "H100"
        cls, word = ("tdown", "Down") if pct < 0 else ("tup", "Up")
        out_.append(f'<li><a href="{esc(link)}">{name_html(p)}</a><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
                    f'<path d="{d}" fill="none" stroke="var(--accs)" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>'
                    f'<span class="mvn"><b class="{cls}">{word} {abs(pct):.0f}%</b><span>{money(a)} to {money(p["price"])}</span></span></li>')
    since = _parse_ts(snaps[0]["ts"]).strftime("%B %d").replace(" 0", " ")
    now_ = "in stock" if _stk(*(p for _, _, p, _ in mv)) == "in stock" else "open for orders"
    return (f'<figure class="movers pricedata"><figcaption><b>Biggest price moves since {since}</b>'
            f'<span>The maker\'s own price, {now_} now. Each chart has its own scale.</span></figcaption>'
            f'<ul>{"".join(out_)}</ul></figure>')

def voltage_curve(block):
    """The state-of-charge table drawn as a curve with a slider. Reads the
    table that follows it, so chart and table cannot disagree."""
    rows = re.findall(r"<tr><td>(\d+)%(?:, rested)?</td><td class='num'>([\d.]+)V</td><td class='num'>([\d.]+)V</td></tr>", block)
    if len(rows) != 11:
        return ""
    pts = sorted((int(a), float(b), float(c)) for a, b, c in rows)
    lo, hi = pts[0][1], pts[-1][1]
    pad = (hi - lo) * .08
    fy = lambda v: (hi + pad - v) / (hi - lo + 2 * pad) * 100
    d = "M" + "L".join(f"{a},{fy(v):.1f}" for a, v, _ in pts)
    data = json.dumps([[a, round(fy(v), 1), f"{v:.1f}", f"{c:.2f}"] for a, v, c in pts], separators=(",", ":"))
    mid = pts[5]
    rng = f"{pts[2][1]:.1f}V to {pts[9][1]:.1f}V"
    ys = "".join(f'<span class="g" style="top:{fy(v):.1f}%"></span><span class="y" style="top:{fy(v):.1f}%">{v:.1f}V</span>' for v in (hi, pts[2][1], pts[1][1], lo))
    dots = "".join(f'<span class="pt" style="left:{a}%;top:{fy(v):.1f}%"></span>' for a, v, _ in pts)
    return (f'<figure class="vc" data-p="{esc(data)}"><figcaption><b>Voltage barely moves from 90% down to 20%</b>'
            f'<span>Rested pack voltage: {rng} across most of the battery, then a steep drop.</span></figcaption>'
            f'<div class="vcg"><div class="plot" role="img" aria-label="Rested voltage by state of charge, {lo:.1f}V at empty to {hi:.1f}V at full. The table below lists every point.">'
            f'<span class="flat"></span>{ys}<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><path d="{d}" fill="none" stroke="var(--accs)" stroke-width="2.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>'
            f'{dots}<span class="xh" style="left:50%"></span><span class="cur" style="left:50%;top:{fy(mid[1]):.1f}%"></span></div>'
            f'<div class="x" aria-hidden="true"><span>Empty</span><span>50%</span><span>Full</span></div>'
            f'<label class="sl"><span class="sr">State of charge, percent</span><input type="range" min="0" max="100" step="10" value="50"></label></div>'
            f'<div class="cell"><span class="can" aria-hidden="true"><i style="--w:50"></i></span>'
            f'<p aria-live="polite"><b class="vv">{mid[1]:.1f}V</b><span class="vs">50% charged, {mid[2]:.2f}V per cell</span></p></div></figure>')

def in_stock(rows):
    """Rows open for orders, or all of them when none is."""
    return [p for p in rows if p.get("available", True)] or list(rows)

def stats_html(rows):
    live = in_stock(rows)
    prices = [p["price"] for p in live]; ppws = [ppw(p) for p in rows]
    cheap = min(live, key=ppw)
    last = ", last recorded" if not content_compare.frozen() and not any(p.get("available", True) for p in rows) else ""
    stk = lambda *ps: (last if len(live) == len(rows) else " in stock" if _stk(*ps) == "in stock" else " to order")
    return ('<div class="stats pricedata">'
            f'<div class="stat"><b>${ppw(cheap):.3f}/Wh</b><span>lowest{stk(cheap)}, {esc(cheap["brand"])}</span></div>'
            f'<div class="stat"><b>${statistics.median(ppws):.3f}/Wh</b><span>median{last}</span></div>'
            f'<div class="stat"><b>{money(min(prices))} to {money(max(prices))}</b><span>price range{stk(*live)}</span></div>'
            f'<div class="stat"><b>{len(rows)}</b><span>models tracked</span></div></div>')

def faq_html(faqs):
    items = "".join(f'<details{" open" if i == 0 else ""}><summary><h3>{esc(q)}</h3></summary><p>{a}</p></details>'
                    for i, (q, a) in enumerate(faqs))
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]}
    return f'<section class="faq"><h2>Frequently asked questions</h2>{items}</section><script type="application/ld+json">{json.dumps(ld)}</script>'


# ---------- page-specific FAQs (playbook pass 2026-11-22) ----------
# Product, cluster and hub pages used to repeat the same 2-3 site-wide
# questions on every page. These builders compute FAQs from the page's own
# rows instead: named cheapest model, rank, counts, price range, and a
# freshness answer carrying the refresh date. No invented facts - every
# number comes from the catalog rows rendered on the page itself.

def _long_date(iso):
    try:
        return datetime.fromisoformat(iso).strftime("%B %d, %Y")
    except Exception:
        return iso


def product_faqs(p, cc, site, date_str):
    myppw = ppw(p)
    cheap = cc["cheap"]
    if cheap["url"] == p["url"]:
        rank_a = (f"It is the cheapest in its class right now: #1 of {cc['n']} in the "
                  f"{cc['label']} class by $/Wh, against a class median of ${cc['median']:.3f}/Wh.")
    else:
        rank_a = (f"It ranks #{cc['rank']} of {cc['n']} in the {cc['label']} class by $/Wh. "
                  f"The class median is ${cc['median']:.3f}/Wh and the cheapest in class is a "
                  f"{cheap['brand']} model at ${ppw(cheap):.3f}/Wh ({money(cheap['price'])}).")
    avail = ("The maker's store listed it as available" + content_compare.later(p) if p.get("available", True)
             else "The maker's store did not list it as available")
    return [
        (f"What does this {p['brand']} battery cost per watt-hour?",
         f"As of {date_str} it is listed at {money(p['price'])} in {p['brand']}'s own store - "
         f"${myppw:.3f}/Wh (${myppw * 1000:,.0f}/kWh) for its rated {p['wh']:,.0f}Wh."),
        (f"How does this {p['brand']} battery rank on value?",
         rank_a),
        (f"Is this {p['brand']} battery in stock?",
         f"{avail} when prices were refreshed on {date_str}. Stock moves faster than price "
         "tracking, so confirm on the maker's page (linked above) before ordering."),
    ]


def cluster_faqs(c, sub, site, date_str):
    rows = sorted(in_stock(sub) or sub, key=ppw)
    cheap = rows[0]
    ppws = [ppw(p) for p in rows]
    brands = sorted({p["brand"] for p in rows})
    faqs = [
        ("Which battery on this page is cheapest per watt-hour?",
         f"Of the ones {_stk(cheap)} in this page's price table, the {short_name(cheap['title'], cheap['brand'])}{_note(cheap)}, at ${ppw(cheap):.3f}/Wh "
         f"({money(cheap['price'])}) as of {date_str}."),
    ]
    if "100ah" in c["slug"] and site["domain"] == "serverrackbatteries.com":
        faqs.append(("Is a 48V 100Ah server rack battery the same as a 51.2V 100Ah battery?",
                     "Yes - same battery, two labels. LiFePO4 cells are 3.2V nominal, so a "
                     "16-cell '48V' pack is 51.2V nominal and stores 5,120Wh at 100Ah. Makers "
                     "title the identical class both ways; this page tracks them together."))
    return faqs + content_compare.extra_faqs(site["domain"], c["slug"])


def hub_faqs(h, rows, site, date_str):
    rows = sorted(in_stock(rows) or rows, key=ppw)
    cheap = rows[0]
    ppws = [ppw(p) for p in rows]
    if h["kind"] == "brand":
        first = (f"Which {h['key']} battery is the best value?",
                 f"By price per watt-hour, the {short_name(cheap['title'], cheap['brand'])}{_note(cheap)} at ${ppw(cheap):.3f}/Wh "
                 f"({money(cheap['price'])})."
                 + (f" The median across its {len(rows)} models {_stk(*rows)} is ${statistics.median(ppws):.3f}/Wh." if len(rows) > 1 else ""))
    elif h["kind"] == "price":
        first = (f"What is the best-value battery {h['key'].lower()}?",
                 f"The {short_name(cheap['title'], cheap['brand'])}{_note(cheap)} stores energy cheapest in this "
                 f"band at ${ppw(cheap):.3f}/Wh ({money(cheap['price'])}); the band median "
                 f"is ${statistics.median(ppws):.3f}/Wh.")
    else:
        first = ("Which battery on this page is cheapest per watt-hour?",
                 f"Of the ones {_stk(cheap)} in this page's price table, the {short_name(cheap['title'], cheap['brand'])}{_note(cheap)} at ${ppw(cheap):.3f}/Wh "
                 f"({money(cheap['price'])}), as of {date_str}.")
    return [first] + content_compare.extra_faqs(site["domain"], h["slug"])


def _hash_tree(root):
    """{url path: sha1} for every built page under root, with the volatile
    fetch timestamp normalized out - a page counts as changed only when its
    prices, date text or copy actually changed (IndexNow change detection)."""
    out = {}
    if not root.exists():
        return out
    for f in sorted(root.rglob("index.html")):
        rel = f.relative_to(root)
        parts = rel.parts[:-1]
        url = "/" + "/".join(parts) + ("/" if parts else "")
        out[url] = content_hash(f)
    return out


# ---------- sitemap lastmod (indexing fix, 2026-12-18) ----------
# Before this, every page without an editorial "updated" date took the build
# date as its sitemap <lastmod>, so ~120 URLs per site claimed a change on
# every 6-hourly refresh even when only the "refreshed <date>" text moved.
# Google discounts lastmod that is always "today". Now a page's lastmod moves
# only when its content changes with every date and timestamp normalized
# out (prices, rankings and copy still count as changes). State persists in
# data/sitemap_lastmod.json, which the refresh workflow commits back.
LASTMOD_PATH = ROOT / "data" / "sitemap_lastmod.json"
_MONTHS = (b"January|February|March|April|May|June|July|August|September|"
           b"October|November|December")
_VOLATILE = [
    re.compile(rb'data-ts="[^"]*"'),
    re.compile(rb"(?:" + _MONTHS + rb") \d{1,2}, \d{4}"),
    re.compile(rb"\d{4}-\d{2}-\d{2}(?:T[0-9:.]+Z?)?"),
    # snapshot counters tick up on every refresh; that is not new content
    re.compile(rb"\d+ (?=(?:recorded |price )?snapshots)"),
]


HASH_V = 2  # bump when content_hash changes; old entries then keep their date


def content_hash(f):
    """Hash of the words and numbers inside <main>. Markup, styles, scripts
    and chart figures are left out, so a design change or a new day on a
    chart never moves a page's lastmod."""
    raw = f.read_bytes()
    m = re.search(rb"<main.*?</main>", raw, re.S)
    raw = m.group(0) if m else raw
    raw = re.sub(rb"<(script|style|figure)\b.*?</\1>", b"", raw, flags=re.S)
    raw = re.sub(rb'<(span|p) class="gx.*?</\1>', b"", raw, flags=re.S)  # chart keys inside tables
    raw = re.sub(rb"\s+", b" ", re.sub(rb"<[^>]+>", b" ", raw))
    for rx in _VOLATILE:
        raw = rx.sub(b"", raw)
    return hashlib.sha1(raw).hexdigest()


def load_lastmods():
    try:
        return json.loads(LASTMOD_PATH.read_text())
    except Exception:
        return {}


def previous_sitemap_lastmods(root):
    """Seed for URLs the state file has not seen yet: the lastmod the live
    sitemap already declared, so the first run keeps real history."""
    try:
        sm = (root / "sitemap.xml").read_text()
    except Exception:
        return {}
    return {m.group(1): m.group(2) for m in re.finditer(
        r"<loc>https://[^/]+(/[^<]*)</loc><lastmod>([^<]+)</lastmod>", sm)}


def page_file(root, path):
    return root.joinpath(*[x for x in path.split("/") if x], "index.html")


# ---------- site index + related links (indexing fix, 2026-12-18) ----------
SITE_INDEX_SLUG = "guides"
LASTMOD_ALL = {}
PAGE_H1 = {}   # domain -> {path: plain-text H1}, filled by page()
CRUMB_PARENT = {}  # (domain, path) -> parent path for the breadcrumb (product -> brand hub)


def related_list(items, heading="Related guides"):
    """items: [(path, label, blurb)] -> plain <a href> list (no JS)."""
    if not items:
        return ""
    lis = "".join(f'<li><a href="{esc(u)}">{esc(t)}</a>' + (f'<p>{esc(b)}</p>' if b else "") + '</li>'
                  for u, t, b in items)
    return f'<h2>{esc(heading)}</h2><ul class="links">{lis}</ul>'


# Site-verification meta tags (homepage only), keyed by domain: Impact
# affiliate network, Google Search Console, and Bing Webmaster Tools
# (the Bing msvalidate.01 code is account-wide, identical on every site).
BING_VERIFY = "<meta name='msvalidate.01' content='2FA47358EA1D4A7E3DF926ACEF53F410'>"
# IndexNow: the key is public by design - it is hosted at /<key>.txt on
# every site so search engines can verify URL submissions (playbook:
# "run IndexNow only when the main content really changes" - the build
# writes indexnow-changed.json with just the pages whose content moved).
INDEXNOW_KEY = "bc6f8735fbff4ded8c2d59d70508943f"
VERIFY_META = {
    "48vlifepo4battery.com": "<meta name='impact-site-verification' value='ec050c2d-1e9d-48e1-a271-857624705cd2'>"
        "<meta name='google-site-verification' content='tbW4-K0LffGFfy0K6yYDgyJc1MuJYpSJqktIZnji4HE'>" + BING_VERIFY,
    "12vlifepo4battery.com": "<meta name='impact-site-verification' value='09d7df7a-711d-4ada-bc8b-67df34ab4b5a'>"
        "<meta name='google-site-verification' content='TXRvIcGdrLCX9GsI012j_PXULUWzMRIMcpJZBBI_ZTE'>" + BING_VERIFY,
    "serverrackbatteries.com": "<meta name='impact-site-verification' value='63ba17d3-02ec-4189-ad44-68c1b729f522'>"
        "<meta name='google-site-verification' content='uLL1hkMpkzoAYLMgg5EKA_RplqdXOVGaw5r3fQCXyfY'>" + BING_VERIFY,
    "24vlifepo4battery.com": "<meta name='impact-site-verification' value='900cf588-76ca-4add-8122-f692fb2d1e15'>"
        "<meta name='google-site-verification' content='zMEySrHVfidP_xfgtt7h7DzB0QWHIrFbInLrlCms_Qs'>" + BING_VERIFY,
}


# ---------- per-site brand identity (redesign pass 2026-11-22) ----------
# Shared layout DNA, one brand per domain: its own accent (used for the
# logo mark, hero glow, pills, highlights and footer dot), a darker
# accent-strong for text on white, a soft tint, and a deep hero gradient
# stop. 48V = amber (high-voltage energy), 12V = blue (the marine/RV
# everyman class), 24V = teal (the in-between workhorse), rack = violet
# (datacenter hardware).
THEMES = {
    "48vlifepo4battery.com": {"acc": "#e0670a", "accs": "#a8430a",
        "accsoft": "#fdeedd", "hero2": "#4d1d05", "glow": "#ff9d45",
        "wm": "<b>48V</b>&nbsp;LiFePO4 Battery"},
    "12vlifepo4battery.com": {"acc": "#0b62d6", "accs": "#0a52b5",
        "accsoft": "#e2eefb", "hero2": "#12275e", "glow": "#78b6ff",
        "wm": "<b>12V</b>&nbsp;LiFePO4 Battery"},
    "24vlifepo4battery.com": {"acc": "#0a8a72", "accs": "#086b59",
        "accsoft": "#dcf3ec", "hero2": "#043f39", "glow": "#45dcb8",
        "wm": "<b>24V</b>&nbsp;LiFePO4 Battery"},
    "serverrackbatteries.com": {"acc": "#6a3fd0", "accs": "#5a30bd",
        "accsoft": "#ece7fa", "hero2": "#2c1065", "glow": "#b9a0ff",
        "wm": "Server Rack&nbsp;<b>Batteries</b>"},
}
# Header switcher between the four trackers.
VOLT_SWITCH = [("12vlifepo4battery.com", "12V"), ("24vlifepo4battery.com", "24V"),
               ("48vlifepo4battery.com", "48V"), ("serverrackbatteries.com", "Server rack")]

def logo_svg(acc):
    return (f'<svg width="40" height="26" viewBox="0 0 44 28" aria-hidden="true">'
            f'<rect x="1.6" y="4" width="35.5" height="20" rx="5.5" fill="none" stroke="{acc}" stroke-width="3"/>'
            f'<rect x="39.6" y="10" width="3.4" height="8" rx="1.7" fill="{acc}"/>'
            f'<path d="M20.6 6.6 13.2 15.4h4.8l-1.8 5.8 7.6-8.8h-4.9z" fill="{acc}"/></svg>')

def favicon_svg(acc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" rx="9" fill="{acc}"/>'
            '<path d="M27 6 12 27h10l-3 15 17-22H25z" fill="#fff"/></svg>')

# Real files, not a data: URI: Google only shows a favicon it can crawl.
FAVICON_LINKS = ('<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
                 '<link rel="icon" href="/favicon-96.png" sizes="96x96" type="image/png">\n'
                 '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')

# ---------- page shell ----------
# Phase D S1+O1 (2026-11-24): OG template pass + llms.txt, gated per
# domain - each sibling domain joins this set via its own Phase D row
# (48V shipped first; 12V added by its own S1+O1 row the same day).
OG_DOMAINS = {"48vlifepo4battery.com", "12vlifepo4battery.com"}
LLMS_CONFIG = {
    "48vlifepo4battery.com": {
        "entity": ("Entity statement: This site tracks 48V LiFePO4 battery prices from the "
                   "manufacturers' own online stores and ranks every tracked model by price "
                   "per watt-hour ($/Wh): the maker's listed price divided by the battery's "
                   "rated capacity in watt-hours (nominal voltage x amp-hours). Prices are "
                   "refreshed several times a day; listings are data, not hands-on reviews. "
                   "Sister trackers cover 12V LiFePO4, 24V LiFePO4 and server-rack batteries."),
        "groups": [
            ("Core and capacity pages", {"/", "/48v-100ah-lifepo4-battery/", "/48v-200ah-lifepo4-battery/", "/48v-314ah-lifepo4-battery/", "/5kwh-battery/", "/10kwh-battery/", "/price-per-watt-hour/"}),
            ("Use-case pages", {"/golf-cart-batteries/", "/solar-storage-batteries/", "/server-rack-batteries/", "/home-battery-backup/", "/home-battery-system/", "/whole-home-battery-backup/", "/off-grid-48v-battery-bank/"}),
            ("Guides and comparisons", {"/how-to-choose/", "/how-to-charge-48v-lifepo4-battery/", "/48v-lifepo4-series-parallel-guide/", "/golf-cart-lithium-conversion-mistakes/", "/golf-cart-lithium-winter-storage/", "/48v-vs-12v-for-solar/", "/eco-worthy-vs-litime-48v/", "/48v-lifepo4-voltage-chart/", "/what-size-inverter-for-48v-battery-bank/", "/repairable-48v-lifepo4-battery/"}),
            ("Brand hubs", None),  # /brand/*
            ("Price and feature facets", {"/under-1000/", "/1000-to-2000/", "/over-2000/", "/compact-batteries/", "/heated-batteries/", "/bluetooth-batteries/"}),
            ("Products", None),  # /product/*
            ("About and method", {"/about/"}),
        ],
    },
    "12vlifepo4battery.com": {
        "entity": ("Entity statement: This site tracks 12V LiFePO4 battery prices from the "
                   "manufacturers' own online stores and ranks every tracked model by price "
                   "per watt-hour ($/Wh): the maker's listed price divided by the battery's "
                   "rated capacity in watt-hours (nominal voltage x amp-hours). Prices are "
                   "refreshed several times a day; listings are data, not hands-on reviews. "
                   "Sister trackers cover 48V LiFePO4, 24V LiFePO4 and server-rack batteries."),
        "groups": [
            ("Core and capacity pages", {"/", "/12v-100ah-lifepo4-battery/", "/12v-200ah-lifepo4-battery/", "/12v-314ah-lifepo4-battery/", "/100ah-lifepo4-battery/", "/12v-50ah-lifepo4-battery/"}),
            ("Use-case pages", {"/rv-batteries/", "/marine-trolling-motor-batteries/", "/12v-lifepo4-battery-for-solar/", "/12v-battery-for-cpap/", "/ice-fishing-battery-guide/", "/van-life-battery-sizing/"}),
            ("Guides and comparisons", {"/how-to-choose/", "/12v-lifepo4-charging-guide/", "/lifepo4-battery-charger/", "/lifepo4-vs-lithium-ion/", "/12v-lifepo4-series-parallel-guide/", "/lifepo4-vs-lead-acid-cost/", "/litime-vs-renogy-12v-100ah/", "/eco-worthy-vs-litime-12v/", "/12v-lifepo4-voltage-chart/", "/what-size-inverter-for-12v-lifepo4-battery/"}),
            ("Brand hubs", None),  # /brand/*
            ("Price and feature facets", {"/under-500/", "/500-to-1000/", "/over-1000/", "/compact-batteries/", "/heated-batteries/", "/bluetooth-batteries/", "/group-size-batteries/"}),
            ("Products", None),  # /product/*
            ("About and method", {"/about/"}),
        ],
    },
}
LLMS_REGISTRY = {}

TOC_SKIP = {"Your next step", "Keep comparing", "The same guide for other systems"}

def anchor_headings(body):
    """Give every <h2> an id (deep links, 'jump to' results) and return the
    body plus [(id, text)]. Script blocks are left alone."""
    seen, toc = set(re.findall(r'\bid=["\']([^"\']+)', body)), []
    def sub(m):
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
        base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60].strip("-") or "section"
        hid, n = base, 2
        while hid in seen:
            hid, n = f"{base}-{n}", n + 1
        seen.add(hid)
        toc.append((hid, text))
        return f'<h2 id="{hid}">{m.group(1)}</h2>'
    parts = re.split(r"(<script\b.*?</script>)", body, flags=re.S)
    return "".join(x if x.startswith("<script") else re.sub(r"<h2>(.*?)</h2>", sub, x, flags=re.S)
                   for x in parts), toc

_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9$])")


def meta_desc(text, cap=165):
    """A search description that fits: whole sentences up to the limit, else
    the first sentence cut at a clause, never mid-word."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()
    if len(text) <= cap:
        return text
    out_ = ""
    for sent in _SENT.split(text):
        if len(out_) + len(sent) + 1 > cap:
            break
        out_ = f"{out_} {sent}".strip()
    if len(out_) >= 70:
        return out_
    cut = text[:cap - 1]
    at = max(cut.rfind(x) for x in (", ", ": ", "; ", " - "))
    return (cut[:at] if at >= 70 else cut[:cut.rfind(" ")]).rstrip(" ,:;-") + "."


# ---------- presentation polish (UX batch 6, Dec 29, 2026) ----------
# Markup only: classes and wrappers, never words, so content_hash (which
# strips tags) and sitemap lastmod do not move. Every table gets a .tw
# scroll box; columns whose cells are all figures are right-aligned with
# their header; tables of 5+ columns are marked .wide (sticky first column
# on phones); verdict cells get a status class; "(checked <date>)" in a
# heading and "Sources, checked" notes get their own quieter style.
_NUM_CELL = re.compile(
    r"[~<>≈]?\s?[-+]?\$?\d[\d,]*(?:\.\d+)?\s?(?:%|Wh|kWh|Ah|mAh|V|A|W|kW|h|hours?|nights?|days?|years?|cycles?|°[CF]|/Wh|/kWh)?"
    r"(?:\s?(?:to|-|/|\u2013)\s?\$?\d[\d,]*(?:\.\d+)?\s?(?:%|Wh|kWh|Ah|V|A|W|h|°[CF])?)?")
_BLANK_CELL = {"", "\u2013", "-", "\u2014", "n/a", "not recorded"}
# Lead phrases the matrices open a cell with, in bold, mapped to a status.
_VERDICT_LEADS = (
    ("Both makers confirm", "v-yes"), ("Allowed", "v-yes"),
    ("Battery maker claims only", "v-part"), ("Inverter maker lists it only", "v-part"),
    ("Open-loop only", "v-part"), ("Not recommended", "v-no"), ("Not allowed", "v-no"),
)


def _cell_text(c):
    return html.unescape(re.sub(r"<[^>]+>", " ", c)).replace("\xa0", " ").strip()


def _polish_table(t):
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", t, re.S)
    if not rows or "colspan" in t or "rowspan" in t:
        return t, 0
    grid = [re.findall(r"<(t[hd])\b([^>]*)>(.*?)</t[hd]>", r, re.S) for r in rows]
    ncols = max(len(r) for r in grid)
    head_n = 1 if "<thead" in t else 0
    body = [r for r in grid[head_n:] if len(r) == ncols]
    numcols, short = set(), set()
    for j in range(ncols):
        vals = [(a, _cell_text(c)) for _tag, a, c in (r[j] for r in body)]
        vals = [(a, v) for a, v in vals if v.lower() not in _BLANK_CELL]
        if j and vals and all("num" in a or _NUM_CELL.fullmatch(v) for a, v in vals):
            numcols.add(j)
        # short labels ("Warning 00", "Dec 28 to Dec 29") never split over two lines
        if vals and all(len(v) <= 18 for _a, v in vals):
            short.add(j)
    if not numcols and not short:
        return t, ncols

    def fix_row(m):
        k = [-1]
        def fix_cell(c):
            k[0] += 1
            tag, attrs = c.group(1), c.group(2)
            isnum = k[0] in numcols or re.search(r"class=[\"'][^\"']*\bnum\b", attrs)
            add = ("num " if k[0] in numcols else "") + ("nw " if tag == "td" and k[0] in short and not isnum else "")
            if re.search(r"class=[\"'][^\"']*\bnum\b", attrs):
                add = add.replace("num ", "")
            if not add:
                return c.group(0)
            if "class=" in attrs:
                attrs = re.sub(r"class=([\"'])", lambda q: f"class={q.group(1)}{add}", attrs, count=1)
            else:
                attrs += f' class="{add.strip()}"'
            return f"<{tag}{attrs}>"
        return re.sub(r"<(t[hd])\b([^>]*)>", fix_cell, m.group(0))
    return re.sub(r"<tr\b[^>]*>.*?</tr>", fix_row, t, flags=re.S), ncols


def _polish_tables(s):
    out, i = [], 0
    for m in re.finditer(r"<table\b.*?</table>", s, re.S):
        t, n = _polish_table(m.group(0))
        pre = s[i:m.start()]
        wrapped = re.search(r"<div class=[\"']tw[^\"']*[\"'][^>]*>\s*$", pre)
        if wrapped:
            if n >= 5 and " wide" not in wrapped.group(0) and "rank" not in wrapped.group(0):
                pre = pre[:wrapped.start()] + re.sub(r"class=([\"'])tw", r"class=\1tw wide", wrapped.group(0), count=1)
            out += [pre, t]
        else:
            out += [pre, f'<div class="tw{" wide" if n >= 5 else ""}">', t, "</div>"]
        i = m.end()
    out.append(s[i:])
    return "".join(out)


# Paragraphs that open with one of these bold leads read as a callout:
# warn = a safety or damage rule, verdict = the conclusion a table computes.
_CALLOUTS = (
    ("<b>Never charge below freezing without protection.", "warn"),
    ("<b>Never tap 12V or 24V from the middle of the pack.", "warn"),
    ("<b>Restart at least 1V above shutdown.", "warn"),
    ("Some troubleshooting advice online, including one maker's page, suggests opening the case", "warn"),
    ("<b>Resting voltage is not charging voltage.", "note"),
    ("<b>Parallel is not series.", "note"),
    ("<b>What the table says today.", "verdict"),
    ("<b>Cheapest route to ", "verdict"),
)


def polish(body):
    def part(x):
        x = _polish_tables(x)
        for lead, cls in _CALLOUTS:
            x = re.sub(r"<p>(" + re.escape(lead) + r".*?</p>)", rf'<div class="callout {cls}"><p>\1</div>', x, flags=re.S)
        for lead, cls in _VERDICT_LEADS:
            x = x.replace(f"<td><b>{lead}", f'<td class="{cls}"><b>{lead}')
        x = re.sub(r"<td>(Not stated in (?:either|the battery) maker)", r'<td class="v-none">\1', x)
        x = re.sub(r"(<h[23][^>]*>[^<]*?)\s(\(checked [A-Z][a-z]{2} \d{1,2}, \d{4}\))(</h[23]>)",
                   r'\1 <span class="chk">\2</span>\3', x)
        x = re.sub(r"<p class=([\"'])note\1>((?:Numbered s|S)ources)", r"<p class=\1note srcs\1>\2", x)
        x = x.replace("<p><b>Sources, checked", '<p class="note srcs"><b>Sources, checked')
        x = x.replace("<ol class='note'>", "<ol class='note srcs'>")
        return x
    parts = re.split(r"(<script\b.*?</script>)", body, flags=re.S)
    return "".join(x if x.startswith("<script") else part(x) for x in parts)


def page(site, path, title, desc, body, extra_head="", toc=False):
    title = content_compare.TITLE_META.get((site["domain"], path.strip("/")), title)
    desc = meta_desc(content_compare.DESC_META.get((site["domain"], path.strip("/")), desc))
    body = apply_internal_links(site["domain"], path, body)
    if 'id="fetched"' in body and not content_compare.frozen():
        body += STALE_JS
    body, heads = anchor_headings(body)
    body = polish(body)
    if site["domain"] in OG_DOMAINS:
        LLMS_REGISTRY.setdefault(site["domain"], []).append((path, title, desc))
    _h1 = re.search(r"<h1>(.*?)</h1>", body, re.S)
    PAGE_H1.setdefault(site["domain"], {})[path] = (
        html.unescape(re.sub(r"<[^>]+>", "", _h1.group(1))).strip() if _h1 else title)
    # Share previews (Dec 18, 2026): Open Graph + Twitter card tags on every
    # page of all four sites, with a static per-site share image (/og.jpg,
    # from pipeline/assets/og/). OG_DOMAINS still gates llms.txt and the
    # Google-Extended robots line; it no longer gates these tags.
    og = (f'<meta property="og:type" content="website">\n'
          f'<meta property="og:title" content="{esc(title)}">\n'
          f'<meta property="og:description" content="{esc(desc)}">\n'
          f'<meta property="og:url" content="https://{site["domain"]}{path}">\n'
          f'<meta property="og:site_name" content="{esc(site["name"])}">\n'
          f'<meta property="og:image" content="https://{site["domain"]}/og.jpg">\n'
          f'<meta property="og:image:width" content="1200">\n'
          f'<meta property="og:image:height" content="630">\n'
          f'<meta name="twitter:card" content="summary_large_image">\n')
    verify = VERIFY_META.get(site["domain"], "") if path == "/" else ""
    def nav_a(u, label):
        return f'<a href="{u}"{" aria-current=page" if u == path else ""}>{label}</a>'
    nav = "".join(nav_a(f'/{c["slug"]}/', esc(c["nav"])) for c in site["clusters"][:5])
    volts_nav = "".join(
        f'<a href="https://{d}/"{" aria-current=true" if d == site["domain"] else ""}>{n}</a>' for d, n in VOLT_SWITCH)
    th = THEMES[site["domain"]]
    theme_css = (f":root{{--acc:{th['acc']};--accs:{th['accs']};"
                 f"--accsoft:{th['accsoft']};--hero2:{th['hero2']};--glow:{th['glow']};--accd:{th['accs']}}}")
    # Inner pages: the leading H1 (+ lede) sits in a tinted page header
    # with a small link back to the tracker. Markup only; text unchanged.
    # Breadcrumbs (Dec 18, 2026): Home > [brand hub for product pages] >
    # this page, as a visible trail in the page header plus BreadcrumbList
    # JSON-LD. The trail shows the parents; the current page is its H1.
    has_toc = False
    if path != "/":
        parent = CRUMB_PARENT.get((site["domain"], path))
        h1s = PAGE_H1.get(site["domain"], {})
        trail = [(f'{site["display"]} price tracker', "/")]
        if parent:
            trail.append((h1s.get(parent) or parent.strip("/").split("/")[-1].replace("-", " ").title(), parent))
        crumbs = ('<nav class="crumbs" aria-label="Breadcrumb">'
                  + '<span aria-hidden="true">\u203a</span>'.join(
                      f'<a href="{esc(u)}">{esc(n)}</a>' for n, u in trail)
                  + '</nav>')
        items = [{"@type": "ListItem", "position": i, "name": n,
                  "item": f'https://{site["domain"]}{u}'} for i, (n, u) in enumerate(trail, 1)]
        items.append({"@type": "ListItem", "position": len(items) + 1,
                      "name": h1s.get(path, title), "item": f'https://{site["domain"]}{path}'})
        extra_head += ('<script type="application/ld+json">'
                       + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                                     "itemListElement": items}) + '</script>')
        # An optional <!--side--> block (the product buy card) sits beside it.
        m = re.match(r'\s*(<h1>.*?</h1>)((?:<p class="lede">.*?</p>)?)(?:<!--side-->(.*?)<!--/side-->)?', body, re.S)
        if m:
            rest = body[m.end():]
            if toc and len(heads) > 3:
                items = [(i, t) for i, t in heads if t not in TOC_SKIP]
                lis = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in items)
                has_toc = True
                rest = (f'<div class="read"><details class="toc" id="toc"><summary data-n="{len(items)} sections">On this page</summary><ol>{lis}</ol></details>'
                        '<script>if(innerWidth>1080)document.getElementById("toc").open=true</script>'
                        f'<div class="body">{rest}</div></div>')
            head = f'{crumbs}{m.group(1)}{m.group(2)}'
            if m.group(3):
                body = f'<div class="phead split"><div>{head}</div><div>{m.group(3)}</div></div>' + rest
            else:
                body = f'<div class="phead">{head}</div>' + rest
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="https://{site['domain']}{path}">
{"" if "noindex" in extra_head else '<meta name="robots" content="max-image-preview:large, max-snippet:-1">'}
<meta name="theme-color" content="#101418">
{og}{FAVICON_LINKS}
<link rel="preload" href="/fonts/archivo-v1.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}{theme_css}</style>
<script defer src="/_vercel/insights/script.js"></script>
{verify}
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="volts"><nav class="in" aria-label="Battery type"><span>Battery type</span>{volts_nav}<span class="note">Makers' own prices, refreshed several times a day</span></nav></div>
<header class="site"><div class="in">
<a class="brand" href="/">{logo_svg(th['acc'])}<span>{th['wm']}</span></a>
<nav aria-label="Main">{nav}{nav_a(f"/{SITE_INDEX_SLUG}/", "All guides")}{nav_a("/about/", "Method")}</nav>
</div></header>
<main id="main">
{body}
</main>
{'<a class="totoc" href="#toc" hidden>On this page</a>' if has_toc else ""}
<footer><div class="fin">
<div><h4>{esc(site['name'])}</h4>
<p><b>How prices are gathered:</b> automatically from the manufacturers' own online stores, refreshed several times a day. We compute price per watt-hour from each battery's rated capacity. We never invent ratings or discounts - a struck-through price appears only when the maker's own store lists one. Full method on the <a href="/about/">about page</a>. Every page on this site is listed in the <a href="/{SITE_INDEX_SLUG}/">site index</a>.</p></div>
<div><h4>Affiliate disclosure</h4>
<p>Some outbound links on this site are affiliate links. If you buy through them we may earn a commission at no extra cost to you. Prices shown come from the makers' stores, not from affiliate feeds. As an Amazon Associate I earn from qualifying purchases.</p></div>
</div></footer>
{JS}{SPECULATION}
</body>
</html>"""

# Tier 3 data pages (Dec 29, 2026) live on the 12V site; every homepage
# links them next to its CSV download.
_IDX = "https://12vlifepo4battery.com/lifepo4-price-index/"
_KWH = "https://12vlifepo4battery.com/cheapest-way-to-buy-kwh/"
DATA_LINKS = {
    "12vlifepo4battery.com": ('<p class="cite">More data: the weekly <a href="/lifepo4-price-index/">LiFePO4 price index</a> by class and brand, '
                              'and the <a href="/cheapest-way-to-buy-kwh/">cheapest way to buy 2.5, 5 or 10 kWh</a> at any voltage.</p>'),
    "24vlifepo4battery.com": (f'<p class="cite">More data: the weekly <a href="{_IDX}">LiFePO4 price index</a> (24V included), '
                              f'and the <a href="{_KWH}">cheapest way to buy 2.5, 5 or 10 kWh</a>, 24V against 12V, 48V and rack.</p>'),
    "48vlifepo4battery.com": (f'<p class="cite">More data: the weekly <a href="{_IDX}">LiFePO4 price index</a> (48V included), '
                              f'and the <a href="{_KWH}">cheapest way to buy 2.5, 5 or 10 kWh</a>, 48V against 12V, 24V and rack.</p>'),
    "serverrackbatteries.com": (f'<p class="cite">More data: the weekly <a href="{_IDX}">LiFePO4 price index</a>, '
                                'server rack batteries included, on our 12V sister site.</p>'),
}

DISCLOSURE = ('<p class="src">Prices from the makers\' own stores, refreshed <time id="fetched" data-ts="{ts}" datetime="{ts}">{date}</time>. '
              '{amz}Ranked by price per watt-hour. Listings are data, not reviews: we have not hands-on tested these batteries. '
              'We may earn a commission if you buy through links here. <a href="/about/">How it works</a></p>'
              '<p id="stale">These prices are more than 72 hours old, so we have hidden the numbers. Click through to the store for the current price.</p>')

def none_to_order(rows, date):
    """The line above everything else on a page when nothing on it can be ordered."""
    if not rows or content_compare.frozen() or any(p.get("available", True) for p in rows):
        return ""
    return (f'<p class="note"><b>None of the {len(rows)} lithium batteries behind this page could be ordered at our last check on {date}.</b> '
            'Every lithium price below is the last one recorded, not one you can buy at today.</p>')

def disclosure(rows, ts, date):
    """The source line. Says so when a link on the page opens an Amazon
    search, because the price beside it is still the maker's."""
    amz = any((a := amazon_url(p)) and out(p) == a for p in rows or [])
    return DISCLOSURE.format(ts=ts, date=date, amz=(
        "Links marked Search Amazon open a search there, and Amazon's price can differ. " if amz else ""))

def itemlist_ld(rows, site):
    """A plain list of the products ranked on the page. It carried Product and
    Offer markup until Dec 29, 2026: Google reads that as a merchant listing
    and reports every row as an error, because we have no product photos we
    may use. Each product page still carries its own Product markup."""
    items = []
    for p in rows[:20]:
        u = PROD_URL.get((segment(p), p["url"]))
        if u:
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": short_name(p["title"], p["brand"]), "url": u})
    ld = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}
    return f'<script type="application/ld+json">{json.dumps(ld)}</script>' if items else ""

def cluster_cards(site):
    lis = "".join(f'<li><a href="/{c["slug"]}/">{esc(c["h1"])}</a><p>{esc(c["blurb"])}</p></li>' for c in site["clusters"])
    return f'<h2>Browse by need</h2><ul class="links">{lis}</ul>'

# ---------- guide / comparison / blog pages (content_guides.py) ----------
def resolve_rows(spec, pool):
    """Guide table filter: None | FILTERS key | 'brand:A+B' | 'brand:A+B@filterkey'."""
    if not spec:
        return []
    rows = list(pool)
    if "@" in spec:
        spec, fk = spec.split("@", 1)
        rows = FILTERS[fk](rows)
    if spec.startswith("brand:"):
        brands = {b.strip() for b in spec[len("brand:"):].split("+")}
        rows = [p for p in rows if p["brand"] in brands]
    elif spec.startswith("altbrand:"):
        rows = [p for p in rows if p["brand"] != spec[len("altbrand:"):]]
    elif spec in FILTERS:
        rows = FILTERS[spec](rows)
    return sorted(rows, key=ppw)

def guide_ctx(rows, pool, date_str):
    base = rows if rows else pool
    ppws = [ppw(p) for p in base]; prices = [p["price"] for p in base]
    # "The cheapest today" has to be one a reader can order.
    cheap = min(in_stock(base), key=ppw); low = ppw(cheap)
    ctx = {"n": len(base), "minppw": f"{low:.3f}", "medppw": f"{statistics.median(ppws):.3f}",
           "maxppw": f"{max(ppws):.3f}", "minprice": money(min(p["price"] for p in in_stock(base))), "maxprice": money(max(prices)),
           "date": date_str, "cheap_title": esc(cheap["title"] + _note(cheap)), "cheap_stk": _stk(cheap), "cheap_brand": esc(cheap["brand"]),
           "cheap_price": money(cheap["price"]), "cheap_ppw": f"{ppw(cheap):.3f}",
           "cheap_cap": cap_label(cheap),
           "low5k": money(cheap["price"] / cheap["wh"] * 5120), "med5k": money(statistics.median(ppws) * 5120),
           "low10k": money(cheap["price"] / cheap["wh"] * 10240), "med10k": money(statistics.median(ppws) * 10240)}
    for b in sorted({p["brand"] for p in base}):
        brows = [p for p in base if p["brand"] == b]
        bk = re.sub(r"[^a-z0-9]+", "_", b.lower()).strip("_")
        bcheap = min(in_stock(brows), key=lambda p: p["price"])
        ctx[f"{bk}_n"] = len(brows)
        ctx[f"{bk}_min_price"] = money(bcheap["price"])
        ctx[f"{bk}_min_ppw"] = f"{ppw(bcheap):.3f}"
        ctx[f"{bk}_cheap_title"] = esc(bcheap["title"] + _note(bcheap))
    # A search result has no room for that note.
    ctx["meta"] = {"cheap_title": esc(cheap["title"])}
    return ctx

# ---------- golf cart hub + cost page tables (2026-12-18) ----------
# Specs below were read on the makers' own product pages on December 18,
# 2026, and are keyed by catalog URL, so a pack that leaves the feed simply
# drops out and a new pack shows "not checked" instead of a guessed figure.
# Prices never come from here: every price on these tables is the live
# catalog row's price.
GOLF_SPECS_CHECKED = "December 18, 2026"
GOLF_LIMITS_CHECKED = "December 30, 2026"   # the discharge ratings and GOLF_POWER
GOLF_SPECS = {
    "https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery":
        ("100A", "No; LiTime's Essential Kit adds one", "5 years"),
    "https://www.litime.com/products/48v-100ah-golf-cart-battery-kit":
        ("100A", "Yes: 58.4V 18A charger, plus 500A shunt monitor and hold-down bracket", "5 years"),
    "https://www.litime.com/products/48v-60ah-golf-cart-lithium-rs485-battery":
        ("120A", "No; the kit versions add an 18A charger", "5 years"),
    "https://www.litime.com/products/48v-150ah-lithium-golf-cart-utv-battery":
        ("300A", "No; LiTime recommends its 58.4V 18A charger", "5 years"),
    "https://www.litime.com/products/48v-100ah-bluetooth-golf-cart-lithium-battery":
        ("100A (200A for 2 minutes)", "No; LiTime suggests its 58.4V 18A charger", "5 years"),
    # This listing's page contradicts itself (1C and 200A; 5 and 3 years), so
    # both figures are shown rather than one picked.
    "https://www.litime.com/products/48v-lithium-lawn-mower-battery":
        ("Page states both 1C (about 100A) and 200A for 30 seconds", "Not with the base option; a charger option is sold",
         "Page shows both 5 and 3 years"),
    "https://www.litime.com/products/48v-30ah-lithium-golf-cart-battery-gc2":
        ("80A", "No; the Essential Kit adds one", "5 years"),
    "https://www.litime.com/products/48v-30ah-gc2-golf-cart-battery":
        ("60A", "No; the kit adds an 18A charger", "5 years"),
    "https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery":
        ("210A", "Yes: 20A charger", "5 years, prorated"),
}
# "Max. continuous output power" on the same pages. LiTime gives a cart less than
# its amps times 51.2V on most packs, and doesn't say which of the two rules, so
# both limits are printed. A pack that isn't here has no such figure on its page.
GOLF_POWER = {
    "https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery": "Cart 5,000W; energy storage 5,120W",
    "https://www.litime.com/products/48v-100ah-golf-cart-battery-kit": "Cart 5,000W; energy storage 5,120W",
    "https://www.litime.com/products/48v-60ah-golf-cart-lithium-rs485-battery": "Cart 4,000W; energy storage 6,144W",
    "https://www.litime.com/products/48v-150ah-lithium-golf-cart-utv-battery": "7,680, printed without a unit",
    "https://www.litime.com/products/48v-100ah-bluetooth-golf-cart-lithium-battery": "5,120W",
    "https://www.litime.com/products/48v-30ah-lithium-golf-cart-battery-gc2": "Cart 3,000W; energy storage 4,096W",
    "https://www.litime.com/products/48v-30ah-gc2-golf-cart-battery": "Cart 2,000W; energy storage 3,072W",
}
# Lead-acid sets for the cost comparison. The catalog tracks lithium only,
# so these are two golf cart retailers' listed prices for the same set, read
# December 30, 2026 (both list free freight shipping in the continental US).
LEAD_ACID_SETS_CHECKED = "December 30, 2026"
LEAD_ACID_SETS = [
    ("Trojan T-875, six 8V 170Ah (48V set)", 6, 8, 170, 1988.95, "Golf Cart Tire Supply",
     "https://www.golfcarttiresupply.com/8-volt-golf-cart-batteries-trojan-battery-8v-170ah-t-875-6-pack-48v/"),
    ("Trojan T-875, six 8V 170Ah (48V set)", 6, 8, 170, 1649.99, "Golf Cart Garage",
     "https://www.golfcartgarage.com/8-volt-golf-cart-batteries-trojan-battery-t-875-8v-170ah-6-pack-48v/"),
]
LEAD_USABLE, LITHIUM_USABLE = 0.5, 0.8   # same depths as the golf cart calculator

_GOLF_BUCKETS = [(0, 45), (45, 90), (90, 125), (125, 175), (175, 10_000)]


def _golf_bucket(a):
    return next(i for i, (lo, hi) in enumerate(_GOLF_BUCKETS) if lo <= a < hi)


def _golf_part(p):
    """A GC2-size pack. It has the lowest current limit and the least energy, so its price is not what most carts have to pay, and it is given by itself."""
    return bool(re.search(r"\bGC2\b", p["title"], re.I))


def _golf_link(p):
    return _pname(p) + esc(content_compare.later(p))


def _rng(vals, f):
    lo, hi = min(vals), max(vals)
    return f(lo) if abs(hi - lo) < 0.005 else f"{f(lo)} to {f(hi)}"


def _kwh_money(x):
    return f"${x:,.0f}"


def golf_ctx(rows, date_str, year):
    """Placeholders for the golf cart hub and cost page, computed from the
    exact golf rows the page's live table renders. Every key is always
    present, and every sentence is whole, also when no pack can be ordered or
    none is in the feed at all."""
    rows = sorted((p for p in rows if ah_of(p)), key=ppw)
    ctx = {"year": str(year), "golf_checked": GOLF_SPECS_CHECKED, "lead_checked": LEAD_ACID_SETS_CHECKED}
    lead_prices = [s[4] for s in LEAD_ACID_SETS]
    ctx["lead_lo"], ctx["lead_hi"] = money(min(lead_prices)), money(max(lead_prices))
    # Every price range and verdict below is for packs a reader can order. The GC2 size is left out of them and named apart.
    stock = [p for p in rows if p.get("available", True) and not _golf_part(p)]
    parts = [p for p in rows if p.get("available", True) and _golf_part(p)]
    mid = [p for p in stock if 100 <= round(ah_of(p)) <= 105]
    join = lambda bs: " and ".join(bs) if len(bs) <= 2 else ", ".join(bs[:-1]) + " and " + bs[-1]
    brands = join(sorted({p["brand"] for p in rows}))
    every = _rng([p["price"] for p in stock], money) if stock else ""
    kwh = _rng([ppw(p) * 1000 for p in stock], _kwh_money) if stock else ""
    hundred = _rng([p["price"] for p in mid], money) if mid else ""
    match = "the size that matches the usable energy of six 8V 170Ah lead-acid batteries"
    lead = (f"a set of six 8V lead-acid batteries was listed at {ctx['lead_lo']} to {ctx['lead_hi']} "
            f"at two golf cart retailers on {LEAD_ACID_SETS_CHECKED}")
    gc2 = (f" The {' and '.join(f'{a}Ah' for a in sorted({round(ah_of(p)) for p in parts}))} GC2 packs start at {money(min(p['price'] for p in parts))} each." if parts else "")
    but, apart = (" (GC2 size not counted)", " apart from the GC2 size") if parts else ("", "")
    none = f"No 48V lithium golf cart pack{apart} can be ordered from the makers' stores we track as of {date_str}."
    full = f"{every}{but} as of {date_str}, " if stock else ""
    ctx["golf_desc"] = f"{len(rows)} LiFePO4 packs at 48V from {brands}, {full}with price per kWh, " if rows else ""
    ctx["golf_lede"] = (
        f"No 48V golf cart pack is in the price feeds this site reads as of {date_str}." if not rows else
        f"The makers' own stores list <b>{len(rows)} golf cart packs at 48V</b> from {brands}. "
        + (f"A pack costs <b>{every}</b>{but}, or {kwh} per kWh, at those stores as of {date_str}. Whether one is enough depends on how much current your "
           "controller draws from the battery and the miles you want. The 100 to 105Ah size, the one "
           f"Vatrer's sizing guide calls standard daily use, {f'runs <b>{hundred}</b>' if mid else 'has no pack you can order right now'}." if stock else none) + gc2)
    ctx["golf_below"] = "every pack by price per kWh with its discharge rating and whether a charger is in the box, " if rows else ""
    ctx["golf_feeds"] = f"which today means {brands} for golf cart packs" if rows else f"and no 48V golf cart pack is in those feeds as of {date_str}"
    ctx["golf_cost_desc"] = (f"48V lithium packs {every}{but} at the makers' stores, {f'100 to 105Ah packs {hundred}, ' if mid else ''}and" if stock
                             else f"no 48V lithium golf cart pack{apart} to order at the makers' stores we track, and")
    ctx["golf_cost_lede"] = (
        none + gc2 if not stock else
        f"A 48V lithium golf cart battery costs <b>{every}</b>{but} at the makers' own stores as of {date_str}"
        + (f", and the 100 to 105Ah packs, {match}, run <b>{hundred}</b>." if mid else f". None of the 100 to 105Ah packs, {match}, can be ordered right now.") + gc2)
    ctx["golf_cost_faq"] = (
        f"For a 48V cart, a lithium pack costs {every}{but} at the makers' own stores as of {date_str}{f' ({hundred} for the 100 to 105Ah size)' if mid else ''}, and {lead}." if stock else
        f"For a 48V cart, {lead}. {none}")
    ctx["golf_faq"] = (
        f"{every} for one 48V pack{but}, at the makers' own stores as of {date_str}"
        f"{f', and {hundred} for the 100 to 105Ah size' if mid else ''}.{gc2} Some prices include a charger and some don't; "
        "the table on this page shows which. The cost page compares them with lead-acid sets.") if stock else none + gc2
    ctx["golf_cost_li_faq"] = (
        f"{every} for one 48V pack{but}, from {join(sorted({p['brand'] for p in stock}))} at the makers' stores "
        f"as of {date_str}, which is {kwh} per kWh of storage."
        + (f" The 100 to 105Ah packs, the size that matches six 8V 170Ah lead-acid batteries by usable energy, run {hundred}." if mid else "") if stock else none) + gc2
    no_table = "<p class='note'>No 48V golf cart pack is in the makers' price feeds today, so there is no table to show.</p>"

    # Per-pack table, sorted by $/kWh, with the checked specs beside each row.
    trs = []
    for p in rows:
        spec = GOLF_SPECS.get(p["url"].split("?")[0])
        cont, chg, war = spec if spec else ("not checked", "not checked", "not checked")
        power = GOLF_POWER.get(p["url"].split("?")[0], "none found" if spec else "not checked")
        oos = "" if p.get("available", True) else ' <span class="oos">check stock</span>'
        trs.append(f'<tr><td>{_golf_link(p)}{oos}</td><td>{esc(p["brand"])}</td>'
                   f'<td class="num">{ah_of(p):,.0f}Ah</td><td class="num">{p["wh"] / 1000:.2f}</td>'
                   f'<td class="num pricedata">{money(p["price"])}</td>'
                   f'<td class="num pricedata">${ppw(p) * 1000:,.0f}</td>'
                   f'<td class="num">{esc(cont)}</td><td>{esc(power)}</td><td>{esc(chg)}</td><td>{esc(war)}</td></tr>')
    ctx["golf_pack_table"] = no_table if not rows else (
        '<table><thead><tr><th>Pack</th><th>Brand</th><th>Capacity</th><th>kWh</th><th>Price</th>'
        '<th>$/kWh</th><th>Continuous discharge</th><th>Continuous output power</th><th>Charger in the box</th><th>Warranty</th></tr></thead>'
        f'<tbody>{"".join(trs)}</tbody></table>'
        f'<p class="note">Prices and $/kWh: the makers\' own stores, refreshed {esc(date_str)}. '
        f'Discharge and output power: each maker\'s product page, checked {GOLF_LIMITS_CHECKED}. Charger and warranty: checked {GOLF_SPECS_CHECKED}.</p>')

    # Price range by capacity class.
    trs = []
    for i in range(len(_GOLF_BUCKETS)):
        b = [p for p in rows if _golf_bucket(ah_of(p)) == i]
        if not b:
            continue
        bs = [p for p in b if p.get("available", True)]
        ahs = sorted({round(ah_of(p)) for p in b})
        label = " or ".join(f"{a}Ah" for a in ahs)
        kwhs = sorted({round(p["wh"] / 1000, 2) for p in b})
        listings = f"{len(b)}" + ("" if len(bs) == len(b) else f" ({len(bs)} {'in stock' if _stk(*bs) == 'in stock' else 'open for orders'})" if bs else " (none to order)")
        trs.append(f'<tr><td>{label}</td><td class="num">{" or ".join(f"{k:.2f}" for k in kwhs)}</td>'
                   f'<td class="num">{listings}</td>'
                   + (f'<td class="num pricedata">{_rng([p["price"] for p in bs], money)}</td>'
                      f'<td class="num pricedata">{_rng([ppw(p) * 1000 for p in bs], _kwh_money)}</td></tr>' if bs else
                      '<td class="num">No current price</td><td class="num">No current price</td></tr>'))
    ctx["golf_class_table"] = no_table if not rows else (
        '<table><thead><tr><th>48V pack size</th><th>kWh</th><th>Listings</th><th>Price range</th>'
        f'<th>$/kWh</th></tr></thead><tbody>{"".join(trs)}</tbody></table>'
        f'<p class="note">{f"Ranges cover only listings {_stk(*stock, *parts)}." if stock or parts else "None of these packs can be ordered right now."} Prices from the makers\' '
        f'own stores ({esc(brands)}), refreshed {esc(date_str)}.</p>')

    # Lithium vs lead-acid per usable kWh.
    trs = []
    if mid:
        lo = min(mid, key=ppw)
        hi = max(mid, key=ppw)
        for p in ([lo] if lo is hi else [lo, hi]):
            trs.append(f'<tr><td>{_golf_link(p)} (lithium, maker\'s store)</td>'
                       f'<td class="num">{p["wh"]:,.0f}</td><td class="num">{p["wh"] * LITHIUM_USABLE:,.0f}</td>'
                       f'<td class="num pricedata">{money(p["price"])}</td>'
                       f'<td class="num pricedata">${p["price"] / (p["wh"] * LITHIUM_USABLE / 1000):,.0f}</td></tr>')
    for name, n, v, ah, price, shop, url in LEAD_ACID_SETS:
        wh = n * v * ah
        trs.append(f'<tr><td><a href="{esc(url)}" rel="nofollow noopener" target="_blank">{esc(name)}</a> '
                   f'(lead-acid, {esc(shop)})</td><td class="num">{wh:,.0f}</td>'
                   f'<td class="num">{wh * LEAD_USABLE:,.0f}</td><td class="num">{money(price)}</td>'
                   f'<td class="num">${price / (wh * LEAD_USABLE / 1000):,.0f}</td></tr>')
    lead_u = [price / (n * v * ah * LEAD_USABLE / 1000) for _, n, v, ah, price, _, _ in LEAD_ACID_SETS]
    ctx["golf_vs_lead_line"] = (f"No 100 to 105Ah lithium pack can be ordered from the makers' stores we track as of {date_str}, "
                                "so the table has only the lead-acid set at two retailers.")
    ctx["golf_vs_lead_faq"] = f"There is no lithium price to compare today: no 100 to 105Ah pack can be ordered from the makers' stores we track as of {date_str}."
    if mid:
        li_u = min(p["price"] / (p["wh"] * LITHIUM_USABLE / 1000) for p in mid)
        verdict = ("yes on this count" if li_u < min(lead_u) else
                   "not on this count" if li_u > max(lead_u) else "about level on this count")
        ctx["golf_vs_lead_line"] = (
            f"Per usable kWh of purchase price, {verdict}: the lowest-cost 100 to 105Ah lithium "
            f"pack you can order works out to {f'${li_u:,.0f}'} per usable kWh as of {date_str}, against "
            f"{_rng(lead_u, _kwh_money)} for a Trojan T-875 lead-acid set at two retailers, checked {LEAD_ACID_SETS_CHECKED}. "
            f"Lithium is counted at {LITHIUM_USABLE:.0%} of its label and lead-acid at {LEAD_USABLE:.0%}.")
        ctx["golf_vs_lead_faq"] = ctx["golf_vs_lead_line"] + " It is a purchase-price comparison only; it leaves out lifespan, maintenance and installation."
    ctx["golf_vs_lead_table"] = (
        '<table><thead><tr><th>48V set</th><th>Label Wh</th><th>Usable Wh</th><th>Price</th>'
        f'<th>$ per usable kWh</th></tr></thead><tbody>{"".join(trs)}</tbody></table>'
        f'<p class="note">Usable Wh: lithium at {LITHIUM_USABLE:.0%} of label, lead-acid at '
        f'{LEAD_USABLE:.0%} (normal depth for deep-cycle lead-acid), the same assumptions as the '
        f'golf cart calculator. {f"Lithium prices refreshed {esc(date_str)}; lead" if mid else "Lead"}-acid prices are the two '
        f'retailers\' listed set prices, checked {LEAD_ACID_SETS_CHECKED}, and do not refresh.</p>')
    return ctx


VOLT_PPW_CTX = {}  # filled in build(); see the runtime calculator

# site.js hides the price cells of a page once the data is over 72 hours old. Outside the frozen 12V site this also takes every dollar figure
# out of the text, and nothing else, so that links and advice stay. In a link, a heading or a budget line a figure is a price bracket of the
# site, as in "under $1,000", and no reading. A tab that is open when the 72 hours end loads the page again, which also
# brings newer prices if there are any.
STALE_JS = """<script>(function(){var f=document.getElementById("fetched"),left=Date.parse(f.dataset.ts)+2592e5-Date.now();
if(left>0){if(left<=2592e5)setTimeout(function(){location.reload();},left+1000);return;}
var w=document.createTreeWalker(document.querySelector("main"),4),n;
while(n=w.nextNode())if(!n.parentNode.closest("#stale,nav,form,script,style,.pricedata,a,h1,h2,h3,.why"))
n.data=n.data.replace(/\\$\\s?\\d[\\d,]*(\\.\\d+)?/g,"(price hidden)");})()</script>"""

def fmt(s, ctx):
    if callable(s):  # content_compare.py: text computed from the live catalog
        return content_compare.render(s)
    try:
        return s.format(**ctx)
    except (KeyError, IndexError, ValueError):
        return s

GUIDE_GROUPS = [
    ("Calculators", r"calculator"),
    ("Compare brands and prices", r"-vs-|alternatives|^cheapest|price-per|^wholesale"),
    ("Charging, wiring and care", r"charg|voltage|series|parallel|fuse|bms|imbalance|state-of-charge|winter|install|mistakes|cutoff|different-capacity"),
    ("Sizing and runtime", r"how-long|how-many|what-size|sizing|battery-for|runtime|kwh|off-grid|whole-home|bank"),
    ("Choosing and buying", r""),
]

def guide_cards(site, extra=()):
    # "card": False keeps templated pages (the runtime matrix) off the
    # homepage list; they are reached through their hub page instead.
    gs = [g for g in list(GUIDES.get(site["domain"], [])) + list(extra) if g.get("card", True)]
    if not gs:
        return ""
    groups = {n: [] for n, _ in GUIDE_GROUPS}
    for g in gs:
        name = next(n for n, rx in GUIDE_GROUPS if re.search(rx, g["slug"]))
        groups[name].append(f'<li><a href="/{g["slug"]}/">{esc(g["h1"])}</a></li>')
    cols = "".join(f'<div><h3>{esc(n)}</h3><ul>{"".join(l)}</ul></div>' for n, l in groups.items() if l)
    return f'<h2>Guides and calculators</h2><div class="groups">{cols}</div>'

# GSC gap wave (2026-12-08): exact-match anchors from each homepage down to
# the dedicated pages GSC shows the homepage (or /about/) ranking for instead.
# Every target exists on that domain (cluster or content_guides.py slug).
HOME_ANCHORS = {
    "48vlifepo4battery.com":
        'Not sure which to get? <a href="/best-48v-lifepo4-battery/">The best 48V LiFePO4 battery</a> page has one pick per job. '
        'Shopping on price? The <a href="/cheapest-48v-lifepo4-battery/">cheapest 48V LiFePO4 battery</a> '
        'page ranks the live floor, the guide to <a href="/wholesale-48v-lifepo4-batteries/">wholesale 48V LiFePO4 batteries</a> '
        'prices bulk banks and vendor quotes against it, the <a href="/48v-lifepo4-voltage-chart/">48V LiFePO4 voltage chart</a> '
        'lists full-charge, absorption and float voltages, the '
        '<a href="/48v-battery-bank-calculator/">48V battery bank calculator</a> answers how many batteries a home needs, '
        'and cart owners can go straight to '
        '<a href="/golf-cart-batteries/">48V LiFePO4 golf cart batteries</a>.',
    "12vlifepo4battery.com":
        'Not sure which to get? <a href="/best-12v-lifepo4-battery/">The best 12V LiFePO4 battery</a> page has one pick per job. '
        'For the lowest price per watt-hour right now, see the <a href="/cheapest-12v-lifepo4-battery/">cheapest 12V LiFePO4 battery</a> '
        'ranking, and to read a pack\'s state of charge from the meter, use the '
        '<a href="/12v-lifepo4-voltage-chart/">12V LiFePO4 voltage chart</a>.',
    "24vlifepo4battery.com":
        'The live floor is ranked on the <a href="/cheapest-24v-lifepo4-battery/">cheapest 24V LiFePO4 battery</a> page, '
        'state of charge by voltage is on the <a href="/24v-lifepo4-voltage-chart/">24V LiFePO4 voltage chart</a>, '
        'and anglers can jump to <a href="/trolling-motor-batteries/">24V trolling motor batteries</a>.',
    "serverrackbatteries.com":
        'Still asking <a href="/what-is-a-server-rack-battery/">what is a server rack battery</a>? The explainer covers the '
        'format, what it powers and how to size a bank. Thinking of buying second-hand? Read the guide to '
        '<a href="/used-server-rack-batteries/">used server rack batteries</a> first, and check any module against today\'s '
        '<a href="/server-rack-battery-price-per-kwh/">server rack battery price</a> per kWh.',
}

def snapshot_passage(site, pool, date_str):
    """Phase D B1: one dated, extractable numbers passage for the homepage.
    Every figure is computed from this site's own catalog pool at build
    time; the check date is stated in the sentences themselves. The site's
    HOME_ANCHORS sentence closes the passage; sites with no passage (24V,
    rack: no flag or no 100Ah rows) get it as a standalone paragraph."""
    anchors = HOME_ANCHORS.get(site["domain"], "")
    tail = f" {anchors}" if anchors else ""
    alone = f'<div class="prose"><p>{anchors}</p></div>' if anchors else ""
    if not site.get("snapshot_passage"):
        return alone
    cheap = min(pool, key=ppw)
    ah100 = FILTERS["ah90_115"](pool)
    if not ah100:
        return alone
    c100 = min(ah100, key=lambda p: p["price"])
    if site.get("snapshot_variant") == "runtime-links":
        # 12V variant (Phase D B1 spec §5): pool size stated as products +
        # page count (read from the sitemap this build is about to rewrite,
        # so the number is the site's own, never a rival figure), the 100Ah
        # block at its real 12V energy, and links out to the capacity pages
        # plus the fridge/CPAP runtime pages (supports L1).
        pages = ""
        sm = OUT / site["domain"] / "sitemap.xml"
        if sm.exists():
            n_pages = sm.read_text().count("<loc>")
            if n_pages:
                pages = f' - {len(pool)} products across the {n_pages} pages of this site'
        return (f'<h2>The numbers in this snapshot, checked {esc(date_str)}</h2>'
                f'<div class="prose"><p>Price snapshot checked {esc(date_str)}: this tracker follows '
                f'<b>{len(pool)} {esc(site["phrase"])} models</b>{pages}. The cheapest stored '
                f'energy in the pool is <b>${ppw(cheap):.3f}/Wh</b> - {esc(cheap["title"])} '
                f'({esc(cheap["brand"])}) at {money(cheap["price"])} for {esc(cap_label(cheap))}. '
                f'The cheapest 100Ah model is '
                f'{esc(c100["title"])} ({esc(c100["brand"])}) at <b>{money(c100["price"])}</b>, '
                f'or ${ppw(c100):.3f}/Wh. Every figure in this passage comes from the catalog '
                f'snapshot checked {esc(date_str)}. Compare the full tables on the '
                f'<a href="/12v-100ah-lifepo4-battery/">100Ah</a>, '
                f'<a href="/12v-200ah-lifepo4-battery/">200Ah</a> and '
                f'<a href="/12v-314ah-lifepo4-battery/">314Ah</a> pages, and see what a 100Ah '
                f'battery actually runs in the '
                f'<a href="/12v-100ah-lifepo4-battery/#fridge-runtime">fridge runtime</a> and '
                f'<a href="/12v-battery-for-cpap/">CPAP runtime</a> guides.{tail}</p></div>')
    return (f'<h2>The numbers in this snapshot, checked {esc(date_str)}</h2>'
            f'<div class="prose"><p>Price snapshot checked {esc(date_str)}: this tracker follows '
            f'<b>{len(pool)} {esc(site["phrase"])} models</b> in its own catalog. The cheapest stored '
            f'energy in the pool is <b>${ppw(cheap):.3f}/Wh</b> - {esc(cheap["title"])} '
            f'({esc(cheap["brand"])}) at {money(cheap["price"])} for {esc(cap_label(cheap))}. '
            f'The cheapest 100Ah model, the standard 5.12kWh building block, is '
            f'{esc(c100["title"])} ({esc(c100["brand"])}) at <b>{money(c100["price"])}</b>, '
            f'or ${ppw(c100):.3f}/Wh. Every figure in this passage comes from the catalog '
            f'snapshot checked {esc(date_str)}; how the ranking number itself is worked out is '
            f'on the <a href="/price-per-watt-hour/">price per watt-hour</a> page.{tail}</p></div>')


def capacity_spread_passage(site, c, sub, date_str):
    """Phase D B3: one citable passage on the 12V 100Ah cluster page naming
    the drivers of the class's price spread - heating, Bluetooth, group
    size, warranty - with the snapshot date in the text. Every figure is
    computed from the exact rows the page's table renders; warranty is
    named as a driver only (its terms live on the makers' product pages,
    linked from every table row), never assigned an invented figure."""
    if site["domain"] != "12vlifepo4battery.com":
        return ""
    if c["slug"] != "12v-100ah-lifepo4-battery" or not sub:
        return ""
    lo = min(sub, key=ppw)
    hi = max(sub, key=ppw)
    med = statistics.median(ppw(p) for p in sub)
    heated = sum(1 for p in sub if title_has(p, "heat"))
    bt = sum(1 for p in sub if title_has(p, "bluetooth"))
    groups = {}
    for p in sub:
        m = re.search(r"group\s?(\d+)", p["title"], re.I)
        if m:
            groups[m.group(1)] = groups.get(m.group(1), 0) + 1
    group_txt = ""
    if groups:
        bits = ", ".join(f"Group {g} ×{n}" for g, n in sorted(groups.items()))
        group_txt = (f" Case size is the third driver: the titled group sizes in "
                     f"this snapshot are {bits} - the same 1,280Wh in a different "
                     f"group-size footprint is not the same product to an RV or "
                     f"boat battery box, and slim or mini cases price higher "
                     f"still.")
    return (f'<h2>Why the 100Ah spread is so wide - the snapshot, checked {esc(date_str)}</h2>'
            f'<div class="prose"><p>Every battery in the table above stores the same '
            f'1,280Wh, yet this price snapshot, checked {esc(date_str)}, runs from '
            f'<b>${ppw(lo):.3f}/Wh</b> ({esc(lo["title"])}, {money(lo["price"])}) to '
            f'<b>${ppw(hi):.3f}/Wh</b> ({esc(hi["title"])}, {money(hi["price"])}), with a '
            f'median of ${med:.3f}/Wh across the {len(sub)} models listed. Four things '
            f'buy that spread. <b>Heating</b> is the biggest single step: {heated} of the '
            f'{len(sub)} models carry self-heating or heated variants, and a heater, its '
            f'sensors and its control logic are hardware a fair-weather pack does not '
            f'carry. <b>Bluetooth</b> monitoring is the second: {bt} of the {len(sub)} '
            f'models name Bluetooth in this snapshot, and the connected BMS tiers sit '
            f'above their unmonitored equivalents from the same makers.{group_txt} '
            f'<b>Warranty</b> is the fourth driver: the years and cycle terms each maker '
            f'prints on its own product page (every row above links to it) differ across '
            f'this table, and longer cover is priced into the rows that carry it. None '
            f'of the four changes the energy stored - which is why this page ranks by '
            f'$/Wh and lets you decide which of the four you are actually paying for. '
            f'All figures are from this site\'s own catalog snapshot checked '
            f'{esc(date_str)}.</p></div>')


def _listing_use(p):
    """'truck' or 'RV' when the maker's title names one of them, else ''."""
    truck, rv = title_has(p, "truck"), bool(re.search(r"\brvs?\b", p["title"], re.I))
    return "truck" if truck and not rv else "RV" if rv and not truck else ""


def _pair_text(truck, rv):
    """How the truck and RV listings have been priced, snapshot by snapshot."""
    pt, pr = dict(price_series(truck["url"])), dict(price_series(rv["url"]))
    both = sorted(set(pt) & set(pr))
    if len(both) < 2:
        return ""
    diff = [(t, pr[t] - pt[t]) for t in both if abs(pr[t] - pt[t]) >= 0.01]
    if not diff:
        return f"The truck and RV listings had the same price in all {len(both)} snapshots."
    d0, d1 = (_parse_ts(t).strftime("%B %d, %Y") for t in (diff[0][0], diff[-1][0]))
    when = f"on {d0}" if d0 == d1 else f"between {d0} and {d1}"
    top = max((d for _, d in diff), key=abs)
    dearer = "RV" if top > 0 else "truck"
    return (f"The truck and RV listings had different prices in {len(diff)} of {len(both)} snapshots, {when}, "
            f"when the {dearer} listing cost up to {money(abs(top))} more. Open both before you order.")


def same_size_listings(site, c, sub, pool):
    """24V 230Ah page (2026-12-22): one maker sells this size under several
    near-identical titles, so say what differs between them, and price one
    pack against two 100Ah packs. Returns (html, faqs). Every figure comes
    from the page's rows and this tracker's recorded snapshots. Prices typed
    into config/manual_products.json never enter the comparison: they are not
    refreshed with the feed."""
    if (site["domain"], c["slug"]) != ("24vlifepo4battery.com", "24v-230ah-lifepo4-battery"):
        return "", []
    rows = sorted(sub, key=ppw)
    if len(rows) < 2 or len({(p["brand"], p["wh"]) for p in rows}) != 1:
        return "", []
    snaps = load_snapshots()
    if not snaps:
        return "", []
    brand, wh = rows[0]["brand"], f'{rows[0]["wh"]:,.0f}Wh'
    since = _parse_ts(snaps[0]["ts"]).strftime("%B %d, %Y")
    heated = [p for p in rows if HEATED_TEST(p)]
    plain = [p for p in rows if not HEATED_TEST(p)]
    trs = ""
    for p in rows:
        vals = [v for _, v in price_series(p["url"])]
        rec = ("Not recorded" if not vals else money(vals[0]) if min(vals) == max(vals)
               else f"{money(min(vals))} to {money(max(vals))}")
        trs += (f'<tr><td>{_pname(p)}</td><td>{"Yes" if HEATED_TEST(p) else "No"}</td>'
                f'<td class="num pricedata">{money(p["price"])}</td><td class="num">{rec}</td>'
                f'<td>{(content_compare.ships_later(p).capitalize() or "In stock") if p.get("available", True) else "Not in stock"}</td></tr>')
    notes, faqs, pairs = "", [], []
    for label, group in (("Without a heater", plain), ("Self-heating", heated)):
        t = next((p for p in group if _listing_use(p) == "truck"), None)
        r = next((p for p in group if _listing_use(p) == "RV"), None)
        txt = _pair_text(t, r) if t and r else ""
        if txt:
            notes += f"<li><b>{label}, truck or RV:</b> {txt}</li>"
            pairs.append(f"{label}: {txt[0].lower()}{txt[1:]}")
    if pairs:
        faqs.append((f"Is the {brand} 24V 230Ah truck battery different from the RV one?",
                     f"{brand} lists them separately, but both are rated at 230Ah and {wh}. "
                     + " ".join(pairs) + " We compare listings, not hardware, so check the dimensions, "
                     "terminals and BMS rating on each maker page."))
    in_stock = lambda g: [p for p in g if p.get("available", True)]
    if in_stock(heated) and in_stock(plain):
        base = min(p["price"] for p in in_stock(plain))
        hot = min(p["price"] for p in in_stock(heated))
        if hot - base >= 1:
            notes += (f'<li class="pricedata"><b>What the heater adds:</b> {money(hot - base)} today, or '
                      f'{(hot - base) / base * 100:.1f}% more, comparing the cheapest listing {_stk(*in_stock(plain), *in_stock(heated))} of each '
                      "kind. The rated energy is the same.</li>")
            faqs.append(("How much more does a self-heating 24V 230Ah battery cost?",
                         f"{money(hot - base)} more today. The cheapest {brand} listing {_stk(*in_stock(heated))} that names "
                         f"self-heating is {money(hot)}, against {money(base)} without it. Both are rated at {wh}."))
    body = ("<h2>Truck, RV or self-heating: what changes between these listings</h2>"
            f'<div class="prose"><p>Every battery in the table above is a {esc(brand)} pack rated at 230Ah and {wh}. '
            "The titles differ in the use they name and in whether they name a heater. The recorded price column "
            f"is our own record of the maker's store since {since}.</p>"
            '<table><thead><tr><th>Listing</th><th>Heater in title</th><th class="num">Price now</th>'
            f'<th class="num">Recorded price</th><th>Last stock check</th></tr></thead><tbody>{trs}</tbody></table>'
            + (f"<ul>{notes}</ul>" if notes else "")
            + "<p>We compare listings, not hardware. Check the dimensions, terminals and BMS rating on each maker "
              "page before you treat two listings as the same battery.</p></div>")
    # one pack against two 100Ah packs, feed-priced and in-stock rows only
    fed = set(snaps[-1]["prices"])
    singles = [p for p in in_stock(rows) if p["url"] in fed]
    hundreds = [p for p in in_stock(FILTERS["ah90_115_native"](pool)) if p["url"] in fed and not _multipack(p)]
    if singles and hundreds:
        a, b = min(singles, key=lambda p: p["price"]), min(hundreds, key=lambda p: p["price"])
        cost, energy = 2 * b["price"], 2 * b["wh"]
        dc, de = a["price"] - cost, a["wh"] - energy
        if dc > 0 and de > 0:
            verdict = (f"The single pack costs {money(dc)} more and stores {de:,.0f}Wh more, so the extra "
                       f"energy works out at ${dc / de:.3f}/Wh.")
        elif de > 0:
            verdict = f"The single pack stores {de:,.0f}Wh more and does not cost more."
        else:
            verdict = ""
        body += ("<h2>One 230Ah pack or two 100Ah packs: today's prices</h2>"
                 '<div class="prose"><table class="pricedata"><thead><tr><th>Option</th><th class="num">Total price</th>'
                 '<th class="num">Rated energy</th><th class="num">$/Wh</th></tr></thead><tbody>'
                 f'<tr><td>1 × {_pname(a)}</td><td class="num">{money(a["price"])}</td>'
                 f'<td class="num">{a["wh"]:,.0f}Wh</td><td class="num">${ppw(a):.3f}</td></tr>'
                 f'<tr><td>2 × {_pname(b)}</td><td class="num">{money(cost)}</td>'
                 f'<td class="num">{energy:,.0f}Wh</td><td class="num">${cost / energy:.3f}</td></tr></tbody></table>'
                 f'<p class="pricedata">{verdict} These are battery prices only.</p>'
                 '<p>The <a href="/24v-200ah-lifepo4-battery/">24V 200Ah page</a> covers what one pack and two '
                 "packs each give up, and adds the 200Ah packs to the ranking.</p></div>")
    return body, faqs


# ---------- playbook blocks (Dec 20, 2026) ----------
# Jay's 2027 affiliate playbook, rules 6, 10 and 11. Every claim below is
# computed from the rows the page already renders (price, Wh, $/Wh and the
# feature words in the maker's own listing title) or from this site's own
# recorded snapshots in data/price_history.json. No ratings, no invented
# specs; a feature is named only when the maker's title names it.
CALC_LINK = {
    "12vlifepo4battery.com": ("/battery-runtime-calculator/", "battery runtime calculator"),
    "24vlifepo4battery.com": ("/24v-trolling-motor-battery-runtime-calculator/", "24V runtime calculator"),
    "48vlifepo4battery.com": ("/48v-battery-bank-calculator/", "48V battery bank calculator"),
    "serverrackbatteries.com": ("https://48vlifepo4battery.com/48v-battery-bank-calculator/", "48V battery bank calculator"),
}
AVOID_BOTH = {
    "12vlifepo4battery.com": ("you need to start an engine with it (only a listing that names cranking amps, CCA, is made for that), "
                              "or your charger has no lithium setting", "/lifepo4-battery-charger/", "the LiFePO4 charger guide"),
    "24vlifepo4battery.com": ("you already own two matching 12V LiFePO4 batteries of the same model and age: wired in series "
                              "they make a 24V bank without a new purchase", "/series-vs-native-24v/", "series vs native 24V"),
    "48vlifepo4battery.com": ("your inverter needs closed-loop communication and the battery maker does not list your inverter model",
                              "https://serverrackbatteries.com/inverter-compatibility/", "the inverter compatibility guide"),
    "serverrackbatteries.com": ("your inverter needs closed-loop communication and the battery maker does not list your inverter model",
                                "/inverter-compatibility/", "the inverter compatibility guide"),
}
# Pages where the site-wide caution is about the wrong job (an inverter note on
# a golf cart page).
_CART = "your cart runs on 36V, or its controller can pull more amps than the battery is rated to give"
AVOID_PAGE = {("48vlifepo4battery.com", s): (_CART, "/36v-vs-48v-golf-cart-battery/", "36V vs 48V golf cart batteries")
              for s in ("golf-cart-batteries", "golf-cart-battery-cost", "golf-cart-lithium-battery-calculator",
                        "golf-cart-lithium-conversion-mistakes", "golf-cart-lithium-winter-storage")}
AVOID_PAGE[("48vlifepo4battery.com", "36v-vs-48v-golf-cart-battery")] = (
    _CART, "/golf-cart-lithium-conversion-mistakes/", "the golf cart conversion mistakes guide")
FEAT_WHY = {"heat": "you charge below freezing - its listing names a built-in heater",
            "bt": "you want to read charge and health on your phone - its listing names Bluetooth"}
FEAT_NOUN = {"heat": "a heater", "bt": "Bluetooth"}

_MULTI = re.compile(r'\b[2-9]\s*x\s|\bx\s*[2-9]\b(?!\.)|\b[2-9]\s*-?\s*(?:pack|packs|pcs|units)\b|\b(?:two|four)[- ]pack|\bset of [2-9]', re.I)

def _multipack(p):
    """A bundle of several batteries sold as one listing (e.g. '4 X 12V')."""
    return bool(_MULTI.search(p.get("title") or ""))

def _pref(p):
    """Where a product's name, or a price we quote for it, leads: its own page when it has one,
    else the maker's listing that the price was read from (our partner link to it, if we have
    one). Never a search page: go_url() may give one, and its buttons say so."""
    return PROD_URL.get((segment(p), p["url"])) or affiliate_url(p["url"])

def _plink(p, inner):
    """inner, linked by the rule above, and marked as a shop link when it leaves our sites."""
    href = _pref(p)
    ours = href.startswith("/") or href.split("/")[2] in content_compare.SITE_SEGS
    return f'<a href="{esc(href)}"{"" if ours else ' rel="nofollow sponsored noopener"'}>{inner}</a>'

def _pname(p, link=True):
    n = esc(short_name(p["title"], p["brand"]))
    return _plink(p, n) if link else n

def _stk(*ps):
    """How a page may speak of this one, or of these: not "in stock" when a maker says it ships
    later, and only "listed" when none of them can be ordered at all."""
    if ps and not content_compare.frozen() and not any(p.get("available", True) for p in ps):
        return "listed"
    return content_compare.to_order(*ps)

def _note(p):
    """What to put behind the name of a battery that a page calls the cheapest."""
    if not p.get("available", True) and not content_compare.frozen():
        return " (not in stock at our last check)"
    return content_compare.later(p)

def pick_row(why, p, detail=""):
    label = buy_button_label(p, "View deal", True)
    return (f'<li><span class="why">{why}</span>'
            f'<span class="nm">{_plink(p, name_html(p))}{esc(_note(p))}</span>'
            f'<span class="fig pricedata"><b>${ppw(p):.3f}/Wh</b><span>{money(p["price"])} for {p["wh"]:,.0f}Wh</span></span>'
            f'<span class="go"><a class="buy" href="{esc(go_url(p))}" rel="nofollow sponsored noopener" target="_blank">{esc(label)}</a></span></li>')

def home_best(rows):
    """The homepage hero pick: cheapest $/Wh among in-stock rows."""
    return min([p for p in rows if p.get("available", True)] or rows, key=ppw)

def verdict_html(site, rows, home=False, slug=None, min_ah=0):
    """Decision rows (playbook rule 11): one line per kind of buyer, each a
    distinct in-stock product chosen by the numbers or by a feature its
    maker names. On the homepage the overall cheapest is in the hero, so
    the list starts with the next question."""
    # A GC2-size pack has a current limit that many carts pass, so it is no general answer to which battery to buy. The 12V site is frozen.
    live = sorted((p for p in rows if p.get("available", True) and p.get("wh") and (ah_of(p) or 0) >= min_ah
                   and (content_compare.frozen() or not _golf_part(p))), key=ppw)
    if len(live) < 3:
        return ""
    a = live[0]
    used, out_ = {a["url"]}, []
    def add(why, p):
        used.add(p["url"])
        out_.append(pick_row(why, p))
    if not home:
        add(f"You want the cheapest stored energy {_stk(a)}", a)
    for f, why in (("heat", "You charge below freezing (its listing names a built-in heater)"),
                   ("bt", "You want charge and health on your phone (its listing names Bluetooth)")):
        cand = [p for p in live if f in _row_feats(p) and p["url"] not in used]
        cand = [p for p in cand if not _multipack(p)] or cand
        if cand and f not in _row_feats(a):
            add(why, cand[0])
            break
    if home:
        under = [p for p in live if p["price"] <= 1000 and p["url"] not in used]
        if under:
            add("Your budget stops at $1,000", under[0])
    rest = [p for p in live if p["url"] not in used]
    small = min(live, key=lambda p: p["price"])
    if small["url"] not in used and small["price"] < a["price"]:
        add("You want the smallest bill", small)
    big = sorted((p for p in rest if not _multipack(p) and p["url"] not in used), key=lambda p: (-p["wh"], ppw(p)))
    if big and (home or len(out_) < 3) and big[0]["wh"] > 1.05 * a["wh"] and big[0]["wh"] >= max(p["wh"] for p in live if not _multipack(p)):
        add("You need the most energy in one battery", big[0])
    if not out_:
        return ""
    avoid, a_url, a_lab = AVOID_PAGE.get((site["domain"], slug)) or AVOID_BOTH[site["domain"]]
    skipped = [p for p in rows if not p.get("available", True) and p.get("wh") and ppw(p) < ppw(a)]
    oos = "Anything marked Check stock is left out, even when its price is lower. " if skipped else ""
    size = f"On this page the picks start at {min_ah}Ah, because smaller ones can't cover an 80 lb motor's full draw. " if min_ah else ""
    return (f'<section class="verdict"><h2>{"Other picks, by what you need" if home else "Which one to buy"}</h2>'
            f'<ul class="picks">{"".join(out_)}</ul>'
            f'<p class="skipif"><b>Skip all of these if</b> {avoid}. Start with <a href="{esc(a_url)}">{esc(a_lab)}</a>.</p>'
            '<p class="muted">Picked from the numbers in the table below and the features each maker names in its own listing. '
            f'{size}{oos}'
            'Prices move several times a day, so the names here can change.</p></section>')

def product_verdict_html(site, p, cc, cap_slug, by_slug_all):
    """Buy it if / Skip it if / look at instead, for a product page."""
    rows = [q for q in cc["rows"] if q.get("available", True)]
    label = cc["label"]
    fp = set(_row_feats(p))
    cheap = min(rows, key=ppw) if rows else p
    lis = []
    if not p.get("available", True):
        lis.append("<li><b>Skip it for now:</b> the maker does not list it as available. The class table below "
                   "shows what is in stock.</li>")
    elif cheap["url"] == p["url"]:
        lis.append(f'<li><b>Buy it if</b> you want the cheapest stored energy in the {esc(label)} class right now '
                   f'(${ppw(p):.3f}/Wh).</li>')
        for f in ("heat", "bt"):
            if f in fp:
                continue
            alt = sorted((q for q in rows if f in _row_feats(q) and q["url"] != p["url"]), key=ppw)
            if alt:
                lis.append(f'<li><b>Skip it if</b> {FEAT_WHY[f].split(" - ")[0]}: this listing does not name '
                           f'{FEAT_NOUN[f]}. The cheapest one in the class that does is {_pname(alt[0])} at '
                           f'${ppw(alt[0]):.3f}/Wh.</li>')
                break
    else:
        extra = [f for f in ("heat", "bt") if f in fp and f not in _row_feats(cheap)]
        if extra:
            lis.append(f'<li><b>Buy it if</b> {FEAT_WHY[extra[0]]}, which the cheapest model in its class does not name.</li>')
        else:
            lis.append(f'<li><b>Buy it if</b> you want {esc(p["brand"])} specifically, or this exact model and what comes with it.</li>')
        lis.append(f'<li><b>Skip it if</b> cost per stored energy is what matters: {_pname(cheap)} is '
                   f'${ppw(cheap):.3f}/Wh against ${ppw(p):.3f}/Wh here.</li>')
    if cap_slug and cap_slug in by_slug_all:
        o = by_slug_all[cap_slug]
        lis.append(f'<li><b>Not sure?</b> Compare the whole class in the <a href="/{cap_slug}/">'
                   f'{esc(re.sub(r"<[^>]+>", "", o["h1"]))}</a> table.</li>')
    return f'<section class="verdict"><h2>Buy it or skip it</h2><ul class="plain">{"".join(lis)}</ul></section>'

def not_found_html(site):
    """What a dead address shows: the ways back in, instead of Vercel's bare 404."""
    calc_url, calc_lab = CALC_LINK[site["domain"]]
    lis = "".join(f'<li><a href="/{c["slug"]}/">{esc(c["h1"])}</a><p>{esc(c["blurb"])}</p></li>' for c in site["clusters"][:6])
    return (f'<h1>That page isn\'t here</h1><p class="lede">It may have been folded into another page, or the battery left the catalog.</p>'
            f'<div class="prose"><p>Start with <a href="/">every {esc(site["phrase"])} price we track</a>, the '
            f'<a href="{esc(calc_url)}">{esc(calc_lab)}</a>, or <a href="/{SITE_INDEX_SLUG}/">the full list of guides</a>.</p></div>'
            f'<h2>Popular price tables</h2><ul class="links">{lis}</ul>')


def next_step_html(site, money_path, money_label, self_path=""):
    """Rule 10: every page ends with one logical next step."""
    calc_url, calc_lab = CALC_LINK[site["domain"]]
    bits = []
    if money_path and money_path != self_path:
        bits.append(f'Ready to compare? The <a href="{esc(money_path)}">{esc(money_label)}</a> ranks every '
                    f'tracked model by price per watt-hour, refreshed several times a day.')
    if calc_url.rstrip("/") != self_path.rstrip("/"):
        bits.append(f'Not sure what size you need? The <a href="{esc(calc_url)}">{esc(calc_lab)}</a> '
                    f'works it out from your loads and hours.')
    if not bits:
        return ""
    return f'<div class="nextstep"><h2>Your next step</h2><p>{" ".join(bits)}</p></div>'

def guide_money_page(site, g):
    """The money page a guide should hand its reader to: a cluster whose
    capacity token appears in the guide slug, else the first cluster the
    guide already relates to, else the homepage table."""
    slug = g["slug"]
    for c in site["clusters"]:
        m = re.search(r"(\d+ah)", c["slug"])
        if m and m.group(1) in slug and c["slug"] != slug:
            return f'/{c["slug"]}/', f'{c["h1"]} table'
    # The inverter page answers a wiring question, not "which one do I buy".
    cl = {c["slug"]: c for c in site["clusters"] if c["slug"] != "inverter-compatibility"}
    for r in g.get("related", []):
        if r in cl and r != slug and not re.search(r"how many|calculator|mistake|building", cl[r]["h1"], re.I):
            return f'/{r}/', f'{cl[r]["h1"]} table'
    return "/", f'full {site["phrase"]} price table'

def price_record_html(rows, date_str):
    """Rule 6, information gain: this tracker's own recorded price history
    for the exact models in the table (nothing interpolated)."""
    snaps = load_snapshots()
    live = {p["url"]: p for p in rows if p.get("wh")}
    if len(snaps) < 2 or len(live) < 3:
        return ""
    best = None
    for s in snaps:
        for u, pr in s["prices"].items():
            if u in live and pr:
                v = pr / live[u]["wh"]
                if best is None or v < best[0]:
                    best = (v, s["ts"], live[u], pr)
    first = snaps[0]
    days = {}
    for x in snaps:
        days[x["ts"][:10]] = x
    daily = [days[k] for k in sorted(days)]
    # only models priced on every recorded day, so the median compares like with like
    common = [u for u in live if first["prices"].get(u) and all(x["prices"].get(u) for x in daily)]
    if not best or len(common) < 3:
        return ""
    med0 = statistics.median(first["prices"][u] / live[u]["wh"] for u in common)
    med1 = statistics.median(ppw(live[u]) for u in common)
    d0 = _parse_ts(first["ts"]).strftime("%B %d, %Y")
    db = _parse_ts(best[1]).strftime("%B %d, %Y")
    now_low = min(ppw(p) for p in live.values())
    chg = (med1 - med0) / med0 * 100 if med0 else 0
    move = ("unchanged" if abs(chg) < 0.5 else f'{"down" if chg < 0 else "up"} {abs(chg):.1f}%')
    chart = linechart_html([(x["ts"], statistics.median(x["prices"][u] / live[u]["wh"] for u in common)) for x in daily],
                           lambda v: f"${v:.3f}", f"Median price per watt-hour of {len(common)} models since {d0}")
    if chart:
        chart = f'<p class="muted">Median $/Wh of the {len(common)} models priced on every day since {d0}</p>{chart}'
    return (f'<h2>Our price record for these models</h2>{chart}<div class="prose"><p>This tracker has recorded '
            f'{len(snaps)} price snapshots since {d0}. For the {len(common)} models in this table that were tracked '
            f'the whole time, the median price per watt-hour was ${med0:.3f}/Wh on {d0} and is ${med1:.3f}/Wh '
            f'today ({move}). The lowest price per watt-hour we have recorded for any model here is '
            f'<b>${best[0]:.3f}/Wh</b> ({_pname(best[2], link=False)} at {money(best[3])}, {db}); today\'s lowest is '
            f'${now_low:.3f}/Wh. If today is well above that record, a price alert is the patient option.</p></div>')


def hero_card(p, site):
    return (f'<div class="buybox"><p class="k">Cheapest {_stk(p)} right now</p>'
            f'<p class="big pricedata">${ppw(p):.3f}<small>/Wh</small></p>'
            f'<p class="nm">{_plink(p, name_html(p))}{esc(_note(p))}</p>'
            f'<p class="sub"><span class="pricedata">{money(p["price"])} for </span>{esc(cap_label(p))}</p>'
            f'<p class="ctas"><a class="buy" href="{esc(go_url(p))}" rel="nofollow sponsored noopener" target="_blank">'
            f'{esc(buy_button_label(p, "View deal", True))}</a></p></div>')


def prices_csv(pool, fetched=""):
    """The homepage table as a plain file for analysts and AI tools. The first
    ten columns are unchanged since launch; later ones are appended so old
    readers keep working. last_updated is the feed refresh time, or the date a
    hand-read price was last checked (price_source says which)."""
    import csv, io
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["rank", "brand", "model", "capacity_ah", "energy_wh", "price_usd", "usd_per_wh", "usd_per_kwh", "in_stock", "page",
                "nominal_volts", "compare_at_usd", "price_source", "last_updated"] + content_data.COLD_CSV_HEAD)
    for i, p in enumerate(pool, 1):
        a = p.get("display_ah") or ah_of(p)
        v = volts(p)
        w.writerow([i, p["brand"], short_name(p["title"], p["brand"]), f"{a:g}" if a else "", f'{p["wh"]:g}', p["price"],
                    f"{ppw(p):.3f}", f"{ppw(p) * 1000:.0f}", "yes" if p.get("available", True) else "check",
                    PROD_URL.get((segment(p), p["url"]), ""),
                    f"{v:g}" if v else "", p["compare_at"] if p.get("compare_at") and p["compare_at"] > p["price"] else "",
                    "read by hand on the maker's page" if p.get("checked") else "maker store feed",
                    p.get("checked") or fetched] + content_data.cold_csv(p))
    return buf.getvalue()


def home_ld(site, pool, fetched):
    dom = f'https://{site["domain"]}'
    org = {"@type": "Organization", "name": "Quiet Coyote"}
    snaps = load_snapshots()
    data = {"@context": "https://schema.org", "@type": "Dataset", "name": f'{site["display"]} prices per watt-hour',
            "description": (f'Current maker-store prices, rated capacity and price per watt-hour for {len(pool)} '
                            f'{site["phrase"]} models, refreshed several times a day.'),
            "url": f"{dom}/", "creator": org, "dateModified": fetched, "isAccessibleForFree": True,
            "measurementTechnique": f"{dom}/about/",
            "variableMeasured": ["Price (USD)", "Rated energy (Wh)", "Price per watt-hour (USD/Wh)"],
            "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{dom}/prices.csv"}]}
    if snaps:
        data["temporalCoverage"] = f'{snaps[0]["ts"][:10]}/{fetched[:10]}'
    web = {"@context": "https://schema.org", "@type": "WebSite", "name": site["name"], "url": f"{dom}/", "publisher": org}
    return "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in (web, data))


# ---------- content: FAQs (factual, no invented claims) ----------
FAQ_48V = [
    ("What is the cheapest 48V LiFePO4 battery per watt-hour?",
     "It changes as maker prices move - the table above is refreshed several times a day and sorted by $/Wh, so the top row is always the current answer. As a rule, large 100Ah (5.12kWh) rack and floor batteries from value brands cluster near the bottom of the $/Wh range, while small marine/golf batteries cost more per watt-hour."),
    ("Is a 48V LiFePO4 battery really 51.2V?",
     "Yes. A '48V' LiFePO4 battery is built from 16 cells in series at 3.2V nominal each, giving 51.2V nominal and a full-charge voltage of about 58.4V. It is the direct lithium replacement class for 48V lead-acid systems and pairs with 48V inverters."),
    ("Can I put 48V LiFePO4 batteries in parallel?",
     "Most 48V LiFePO4 batteries support parallel connection (commonly up to 4–16 units, depending on the model) to add capacity. Series connection is usually NOT supported on 48V packs. Always match brand, model and age, and check the product page for the exact limit before wiring."),
    ("What charger does a 48V LiFePO4 battery need?",
     "A LiFePO4-profile charger or inverter-charger set to a 58.4V absorption voltage for a 51.2V pack, with no equalization stage. Many solar inverter-chargers have a lithium profile built in."),
    ("48V server rack vs regular 48V battery - what's the difference?",
     "Server rack batteries are 48V (51.2V) packs in a standard 19-inch rack-mount case (usually 3U–4U) with built-in communications (CAN/RS485) for inverter pairing. Electrically they do the same job as a floor or wall 48V battery; the rack format just stacks neatly and scales. We track them on our sister site, <a href=\"https://serverrackbatteries.com/\">serverrackbatteries.com</a>."),
]
FAQ_12V = [
    ("What is the cheapest 12V LiFePO4 battery per watt-hour?",
     "The table above is refreshed several times a day and ranked by $/Wh, so the top row is the live answer. In general the big 280–314Ah batteries deliver the lowest $/Wh, while compact 50–100Ah batteries cost more per watt-hour but weigh far less."),
    ("Is a 12V LiFePO4 battery really 12.8V?",
     "Yes. Four 3.2V LiFePO4 cells in series give 12.8V nominal and about 14.6V fully charged - a drop-in match for 12V lead-acid systems in RVs, boats and solar setups."),
    ("Can I connect 12V LiFePO4 batteries in series and parallel?",
     "Most models support up to 4 in series (for 24V/48V systems) and multiple in parallel, but limits vary by brand and model - some budget packs are parallel-only. Match brand, model and purchase date, and confirm the limit on the product page before wiring."),
    ("Will my existing lead-acid charger work?",
     "Often yes for a basic charge, but a LiFePO4-profile charger (14.2–14.6V absorption, no equalization or desulfation) gets a fuller charge and longer life. Avoid chargers that run automatic equalization."),
    ("How long will a 12V 100Ah LiFePO4 battery run my gear?",
     "A 100Ah pack stores 1,280Wh. Divide by your load: a 100W fridge draw runs roughly 10–12 hours accounting for inverter losses, a 50W fan about a day. LiFePO4 can safely use 80–100% of its rated capacity, unlike lead-acid's ~50%."),
]
FAQ_24V = [
    ("What is the cheapest 24V LiFePO4 battery per watt-hour?",
     "The table above is refreshed several times a day and ranked by $/Wh, so the top row is the live answer. In this category the 100Ah class (2,560Wh) usually holds the best $/Wh, while compact 50–60Ah trolling-motor packs cost more per watt-hour for their smaller, lighter cases."),
    ("Is a 24V LiFePO4 battery really 25.6V?",
     "Yes. Eight 3.2V LiFePO4 cells in series give 25.6V nominal and about 29.2V fully charged - the direct lithium replacement class for 24V lead-acid systems in boats, trucks, RVs and small solar setups."),
    ("24V native battery or two 12V batteries in series - which is better?",
     "A native 24V battery is one case, one BMS and one warranty, and it can never drift out of balance with a twin. Two 12V batteries in series give you two BMS units that must stay balanced (a battery balancer helps) but let you reuse packs you already own and split the weight. Our <a href=\"/series-vs-native-24v/\">series vs native 24V guide</a> walks through the trade-offs."),
    ("What charger does a 24V LiFePO4 battery need?",
     "A LiFePO4-profile charger set to about 29.2V absorption for a 25.6V pack, with no equalization stage. A 12V charger cannot charge a 24V battery; if you run two 12V packs in series, charge the bank with a 24V charger or charge each battery separately."),
    ("How long will a 24V 100Ah battery run a trolling motor?",
     "A 24V 100Ah pack stores 2,560Wh. A 70–80 lb-thrust 24V trolling motor draws roughly 40–55A at full throttle, so expect around 2 hours flat-out and much longer at cruising speeds - most anglers get a full day. LiFePO4 holds voltage flat through the discharge, so thrust does not fade the way it does on lead-acid."),
]
FAQ_RACK = [
    ("What is a server rack battery?",
     "A server rack battery is a LiFePO4 battery built into a standard 19-inch rack-mount case (typically 3U or 4U tall), almost always 48V/51.2V and 100Ah (5.12kWh) per module. Modules stack in a rack cabinet and connect in parallel to build banks from 5kWh to 100kWh+, with CAN/RS485 communication to hybrid inverters."),
    ("How much does a server rack battery cost per kWh?",
     "The live table above tracks it: divide any row's price by its kWh, or use the $/kWh column. Value-brand 100Ah modules have recently clustered around $170–$230 per kWh, while premium brands with longer warranties run higher."),
    ("How many server rack batteries do I need for 10kWh?",
     "Two standard 5.12kWh (48V 100Ah) modules in parallel give 10.24kWh. For a typical home backup target of 20kWh, plan on four modules. Check the model's parallel limit (commonly 16–64 units) and your inverter's supported battery list before buying."),
    ("Do server rack batteries work with my inverter?",
     "Most speak CAN and RS485 and publish compatibility lists covering Growatt, Deye, Sol-Ark, Victron, Luxpower, Schneider and others. Closed-loop communication (battery talks to inverter) needs a matched protocol; without it, the inverter can still run on voltage-based settings. Confirm your exact inverter model on the product page."),
    ("Server rack vs wall-mounted battery - which is better?",
     "Electrically they are the same 51.2V LiFePO4 storage. Rack modules are usually cheaper per kWh and scale one 5.12kWh step at a time; wall-mounted units look cleaner and save floor space but cost more per kWh. We track wall and floor 48V batteries on our sister site, <a href=\"https://48vlifepo4battery.com/\">48vlifepo4battery.com</a>."),
]

ABOUT_BODY = """
<h1>{h1}</h1>
<div class="prose">
{coverage}
<p>Batteries are sold by amp-hours and sticker price, and neither tells you what the stored energy costs. {example}</p>
<h2>Method</h2>
<ul>
<li>Prices come from the makers' own online stores. Most are collected automatically, several times a day. The ones marked by hand in the table are read on the maker's page, and the date of the last read is printed under every price table.</li>
<li>Capacity comes from each product's rated voltage × amp-hours (or the maker's stated watt-hours). Where a feed is ambiguous, the listing is excluded rather than guessed.</li>
<li>$/Wh = price ÷ watt-hours. $/kWh is the same number × 1,000.</li>
<li>We do not hands-on test batteries, and we never publish invented ratings, invented discounts or fake "was" prices. A struck-through price appears only when the maker's own store lists one.</li>
<li>If the automatic feed is more than 72 hours old, this site hides the numbers rather than show you stale prices.</li>
</ul>
<h2>Affiliate disclosure</h2>
<p>Some outbound links are affiliate links: if you buy through them, the site may earn a commission at no extra cost to you. That is how the tracker pays for itself. Rankings are computed from price data only - no brand can pay for placement, and the sort order is the same math for everyone. As an Amazon Associate I earn from qualifying purchases.</p>
<h2>Corrections</h2>
<p>Spot a wrong capacity or a dead link? The data refreshes several times a day, so most errors fix themselves on the next pass. Persistent errors usually trace back to the maker's own product feed.</p>
</div>
"""


# ---------- cluster definitions ----------
def about_html(site, pool, date_str):
    """The method page. The four sites share one method, so what differs is
    what each one covers: makers, sizes, and which prices are read by hand."""
    n, v = len(pool), site["phrase"].replace("batteries", "battery")
    makers = {}
    for p in pool:
        makers.setdefault(p["brand"], []).append(p)
    body = "".join(
        f"<tr><td>{esc(b)}</td><td class='num'>{len(ps)}</td><td>{_rng([p['wh'] for p in ps], lambda w: f'{w:,.0f}Wh')}</td>"
        f"<td>{'By hand, from the maker page' if any(p.get('checked') for p in ps) else 'Automatic, several times a day'}</td></tr>"
        for b, ps in sorted(makers.items(), key=lambda kv: -len(kv[1])))
    cov = (f"<h2>What this site covers</h2><p>{ABOUT_SCOPE[site['domain']]} We track {n} listings from {len(makers)} makers.</p>"
           f"<table><thead><tr><th>Maker</th><th>Listings</th><th>Sizes</th><th>How the price is read</th></tr></thead><tbody>{body}</tbody></table>"
           "<h2>Why price per watt-hour</h2>")
    live = [p for p in (in_stock(pool) if content_compare.frozen() else [p for p in pool if p.get("available", True)]) if not _multipack(p)]
    if live:
        small, best = min(live, key=lambda p: p["price"]), min(live, key=ppw)
    if not live:
        ex = f"In our {esc(date_str)} snapshot no single battery was open for orders, so there is no price to use as an example."
    elif content_compare.frozen():
        ex = (f"Today the lowest sticker here is {money(small['price'])}, for the {esc(content_compare.label(small))}, which works out to ${ppw(small):.3f} per watt-hour. "
              + (f"The {esc(content_compare.label(best))} costs {money(best['price'])} but only ${ppw(best):.3f} per watt-hour, so its energy is cheaper."
                 if best["url"] != small["url"] else "It's also the cheapest per watt-hour."))
    else:  # This page has no notice of old data, so its example is dated, and a price that was read by hand carries the day of that reading.
        paid = lambda p: money(p["price"]) + (f" (read on {esc(_long_date(p["checked"]))})" if p.get("checked") else "")
        ex = (f"In our {esc(date_str)} snapshot, the lowest price of a battery open for orders was {paid(small)}, for the {esc(content_compare.label(small))}. That works out to ${ppw(small):.3f} per watt-hour. "
              + (f"The {esc(content_compare.label(best))} cost {paid(best)} but only ${ppw(best):.3f} per watt-hour, so its energy was cheaper."
                 if best["url"] != small["url"] else "It was also the cheapest per watt-hour."))
    return ABOUT_BODY.replace("{example}", ex).replace("{h1}", f"How this site tracks {esc(v)} prices").replace("{coverage}", cov)


ABOUT_SCOPE = {
    "12vlifepo4battery.com": "Only 12V LiFePO4 batteries (12.8V rated), from small fish finder packs to 5.9kWh truck and RV batteries. No lead-acid, no power stations.",
    "24vlifepo4battery.com": "Only batteries sold as 24V LiFePO4 (25.6V rated), mostly for trolling motors, trucks, RVs and small solar. Two 12V batteries wired in series aren't counted.",
    "48vlifepo4battery.com": "48V LiFePO4 batteries (51.2V rated, a few at 48.0V) for golf carts, home backup and off-grid solar, plus rack models. Battery and inverter bundles stay out of the rankings.",
    "serverrackbatteries.com": "Only 48V LiFePO4 modules built for a 19-inch rack. EG4 isn't in the tables, because we have no live price source for it.",
}


CLUSTER_NOUN = {  # what the price alert calls the battery, where the page's name isn't one
    "solar-storage-batteries": "48V solar battery", "rv-batteries": "RV battery", "solar-batteries": "24V solar battery",
    "trolling-motor-batteries": "24V trolling motor battery", "marine-trolling-motor-batteries": "12V marine battery",
    "home-energy-storage": "server rack battery", "10kwh-battery-bank": "server rack battery", "how-to-choose": "battery",
}


def C(slug, nav, h1, blurb, filt, intro, title=None, seo_title=None, noun=None):
    return {"slug": slug, "nav": nav, "h1": h1, "blurb": blurb, "filter": filt, "noun": noun or CLUSTER_NOUN.get(slug),
            "intro": intro, "title": title or h1, "seo_title": seo_title}

FILTERS = {
    "all": lambda rows: rows,
    "ah5_60": lambda rows: [p for p in rows if ah_of(p) and 5 <= ah_of(p) <= 60],
    "ah40_60": lambda rows: [p for p in rows if ah_of(p) and 40 <= ah_of(p) <= 60],
    "ah90_330": lambda rows: [p for p in rows if ah_of(p) and 90 <= ah_of(p) <= 330],
    "ah90_115": lambda rows: [p for p in rows if ah_of(p) and 90 <= ah_of(p) <= 115],
    # Native single batteries only: excludes multi-pack / upgrade-kit listings
    # whose parsed Ah matches the class but which are not one native battery
    # (e.g. LiTime's 2x12V trolling upgrade kit in the 24V 100Ah class).
    "ah90_115_native": lambda rows: [p for p in rows if ah_of(p) and 90 <= ah_of(p) <= 115 and not title_has(p, "kit")],
    "ah180_230": lambda rows: [p for p in rows if ah_of(p) and 180 <= (p.get("display_ah") or ah_of(p)) <= 235],
    "ah220_240": lambda rows: [p for p in rows if ah_of(p) and 220 <= ah_of(p) <= 240],
    "ah280_330": lambda rows: [p for p in rows if ah_of(p) and 280 <= ah_of(p) <= 330],
    "ah380_470": lambda rows: [p for p in rows if ah_of(p) and 380 <= ah_of(p) <= 470],
    # listings whose own title names BCI Group 24, 27 or 31 (with or without the space)
    "group24_31": lambda rows: [p for p in rows if re.search(r"group\s?(24|27|31)\b", p["title"], re.I)],
    "wh4800_5600": lambda rows: [p for p in rows if 4800 <= p["wh"] <= 5600],
    "golf": lambda rows: [p for p in rows if title_has(p, "golf")],
    "rack": lambda rows: [p for p in rows if p["type"] == "rack-battery"],
    # the three cheapest per Wh of each type of 48V battery
    "formats48": lambda rows: content_compare.formats_mix(rows),
    "solar_kw": lambda rows: [p for p in rows if title_has(p, "solar", "off-grid", "off grid", "home energy", "energy storage")],
    "rv": lambda rows: [p for p in rows if title_has(p, "rv", "caravan", "camper", "motorhome")],
    # home batteries only: no cart, boat or small packs
    "homebank": lambda rows: [p for p in rows if p["wh"] >= 4500 and not title_has(p, "golf", "marine")],
    "marine": lambda rows: [p for p in rows if title_has(p, "marine", "trolling", "boat", "kayak", "fish")],
    "top15": lambda rows: rows[:15],
    # listings whose own title names self-heating (same words as the heated hub)
    "heated": lambda rows: [p for p in rows if title_has(p, "heated", "self-heating", "self heating", "liheat")],
    # listings whose own title names a UL standard (UL1973 / UL9540 / UL9540A)
    "ul": lambda rows: [p for p in rows if re.search(r"\bul ?(1973|9540)", p["title"], re.I)],
}

SITES = [
    {
        "domain": "48vlifepo4battery.com", "name": "48V LiFePO4 Battery",
        "phrase": "48V LiFePO4 battery", "display": "48V LiFePO4 Battery", "pool": ["48v", "rack"], "faqs": FAQ_48V,
        "snapshot_passage": True,
        "lede": "Every {phrase} from the major makers' own stores, ranked by the only number that makes batteries comparable: <b>price per watt-hour</b>. Right now {n} models are tracked - the cheapest stored energy costs <b>${minppw}/Wh</b> and the median is ${medppw}/Wh. Prices refreshed {date}.",
        "clusters": [
            C("48v-100ah-lifepo4-battery", "100Ah", "48V 100Ah LiFePO4 Batteries",
              "The standard 5.12kWh building block - every 100Ah model compared by $/Wh.",
              "ah90_115",
              ["The 48V 100Ah (5.12kWh) battery is the standard brick of home solar storage: one module runs a meaningful slice of a house, and modules parallel upward from there. Because every model stores the same 5,120Wh, this is the purest price fight in the category - the table above is the whole story, sorted by $/Wh.",
               "Watch the fine print when comparing: some 100Ah models are rack-mount with inverter communications, others are simple floor batteries for golf carts and off-grid cabins. Same energy, different jobs. Because every model here stores the same energy, the $/Wh gap between the top and bottom of this table is pure price - how that unit is worked out, with live examples, is on the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page."]),
            C("golf-cart-batteries", "Golf cart", "48V LiFePO4 Golf Cart Batteries",
              "Drop-in 48V lithium conversions for golf carts, ranked by $/Wh.",
              "golf",
              ["A 48V golf cart lithium conversion replaces six or eight lead-acid batteries with one pack that weighs a third as much and charges in a few hours. The models above are the 48V LiFePO4 packs marketed for golf carts, ranked by price per watt-hour.",
               "Check your cart's controller and charger before ordering: most conversions need a LiFePO4-profile 58.4V charger, and the pack's continuous discharge rating must cover the most your controller can draw from the battery, hills included. Most failed conversions repeat the same handful of avoidable errors - the <a href=\"/golf-cart-lithium-conversion-mistakes/\">golf cart lithium conversion mistakes</a> guide covers them before you order. Not sure how many amp-hours replace your old set? The <a href=\"/golf-cart-lithium-battery-calculator/\">golf cart lithium battery calculator</a> turns your lead-acid batteries, battery current and daily miles into the Ah, range and discharge rating to look for. Parking the cart for the season? The <a href=\"/golf-cart-lithium-winter-storage/\">lithium golf cart winter storage</a> guide sets out what each maker says about charge level, leaving the charger on and disconnecting."]),
            C("solar-storage-batteries", "Solar storage", "48V LiFePO4 Batteries for Solar Storage",
              "48V batteries sold for solar, with the panels and charge controller each size needs.",
              "solar_kw",
              ["For home solar, 48V is the working voltage: it pairs with the mainstream hybrid inverters and keeps cable runs thin. The price table lists the 48V models whose makers name solar or off-grid use. The panel table compares every 48V battery we track.",
               "Sizing rule of thumb: one 5.12kWh module covers lights, fridge, internet and a few outlets overnight. Most homes land between 10kWh (2 modules) and 20kWh (4 modules) for real backup. To size from your own daily kWh, the <a href=\"/48v-battery-bank-calculator/\">48V battery bank calculator</a> answers how many 48V batteries you need. Still weighing the system voltage itself? The <a href=\"/48v-vs-12v-for-solar/\">48V vs 12V for solar</a> comparison works through the current, cable and inverter math behind the choice."]),
            C("server-rack-batteries", "Battery types", "48V Battery Types Compared: Rack, Wall Mount, Golf Cart and 16kWh",
              "What each type of 48V battery costs today, and which one fits your job.",
              "formats48",
              ["Inside, nearly all of these are the same: 16 LiFePO4 cells in a row, which makes 51.2V. What you're choosing is the case around them, and that decides where it can go, how you add more, and whether your inverter can talk to it. The price table lists the three cheapest of each type per watt-hour."],
              noun="48V battery"),
            C("home-battery-backup", "Home backup", "48V Home Backup Batteries: Cost and Hours of Runtime",
              "What home backup banks from 5 to 32kWh cost today, and how many hours each one runs.",
              "homebank",
              ["Home backup is one or more 48V batteries plus an inverter that switches over when the power goes out. Batteries bought this way have cost far less per kWh than an all-in-one power station, but you do the wiring or pay someone who can.",
               "Start with what you can't do without, like the fridge, lights and internet. Add up the watts, multiply by the hours you want, and match that to a row in the runtime table."],
              noun="home backup battery"),
            C("how-to-choose", "How to choose", "How to Choose a 48V LiFePO4 Battery",
              "The five checks that matter: $/Wh, BMS, comms, parallel limits, warranty.",
              "top15",
              ["<b>1. Compare $/Wh, not sticker price.</b> Capacity differs wildly between models; price per watt-hour is the honest unit. <b>2. Match the form factor to the job</b> - rack modules for inverter systems, sealed packs for carts and marine use. <b>3. Check inverter communications</b> (CAN/RS485) if you want closed-loop charging. <b>4. Confirm parallel limits</b> before planning a big bank. <b>5. Read the warranty in years and cycles</b>, and prefer brands with a US support presence.",
               "The 15 cheapest-by-$/Wh 48V batteries right now are in the table - for most buyers the right answer is on this list. Check 1 is the one that decides this list's order: the <a href=\"/price-per-watt-hour/\">price per watt-hour</a> page shows the calculation worked end to end on live listings."]),
        ],
    },
    {
        "domain": "12vlifepo4battery.com", "name": "12V LiFePO4 Battery",
        "phrase": "12V LiFePO4 battery", "display": "12V LiFePO4 Battery", "pool": ["12v"], "faqs": FAQ_12V,
        "snapshot_passage": True, "snapshot_variant": "runtime-links",
        "lede": "Every {phrase} from the major makers' own stores, ranked by <b>price per watt-hour</b> - the fair way to compare a 100Ah pack against a 314Ah one. {n} models tracked; cheapest stored energy is <b>${minppw}/Wh</b>, median ${medppw}/Wh. Prices refreshed {date}.",
        "clusters": [
            C("12v-100ah-lifepo4-battery", "100Ah", "12V 100Ah LiFePO4 Batteries",
              "Compare tracked 12V batteries around 100Ah by price per watt-hour.",
              "ah90_115",
              ["A 100Ah battery rated at 12.8V has 1,280Wh of nominal energy. This table also includes nearby capacities, so compare the Wh column for energy and the $/Wh column for cost per unit of nominal energy. For examples of how long a 100Ah battery can run common loads, see <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge runtime</a>, <a href=\"/12v-battery-for-cpap/\">CPAP nights per charge</a>, and the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide's</a> cold-weather day math. And what the pair of lead-acids it replaces costs over a decade is the <a href=\"/lifepo4-vs-lead-acid-cost/\">lead-acid cost comparison</a>.",
               "Differences that matter beyond price: low-temperature charge protection (essential for winter camping), Bluetooth monitoring, and whether the BMS allows series wiring for 24V/48V systems. Wiring two or more together follows the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a>; panel pairings are sized on the <a href=\"/12v-lifepo4-battery-for-solar/\">solar page</a>, charge profiles are in the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a>, the full pre-buy checklist is the <a href=\"/how-to-choose/\">buying guide</a>, and the class's two value brands meet head to head in <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime</a>."]),
            C("12v-200ah-lifepo4-battery", "200Ah", "12V 200Ah LiFePO4 Batteries",
              "Double-capacity 200Ah-class packs - usually cheaper per Wh than 100Ah.",
              "ah180_230",
              ["A 200Ah-class 12V battery stores about 2.56–2.94kWh in one case - fewer cables and BMS units than two 100Ah packs, and usually a lower $/Wh. This class (200Ah, 230Ah) is the sweet spot for vans, larger RVs and cabin solar. Runtime at this size: the <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge guide's</a> hours roughly double, the <a href=\"/12v-battery-for-cpap/\">CPAP guide's</a> 200Ah column runs 10-16 therapy-only nights, panel pairings are sized on the <a href=\"/12v-lifepo4-battery-for-solar/\">solar page</a>, and van builds start from the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a>.",
               "Mind the weight and the BMS discharge rating: a single 200Ah pack's continuous output may be lower than two paralleled 100Ah packs, which matters for big inverters. Two 100Ah packs in parallel are the alternative shape - the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a> covers when that wins. The cycle-life math behind the class is priced in the <a href=\"/lifepo4-vs-lead-acid-cost/\">lead-acid cost comparison</a>, and cold-season fish-house banks follow the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide's</a> charge-warm rule."]),
            C("12v-314ah-lifepo4-battery", "314Ah", "12V 314Ah LiFePO4 Batteries",
              "The $/Wh leaders: 314Ah packs storing 4kWh in a single case.",
              "ah280_230" if False else "ah280_330",
              ["The 314Ah class is where 12V stored energy gets cheapest: roughly 4,019Wh in one battery, routinely the lowest $/Wh in the entire 12V catalog. If your space fits the larger case, this is the value play for off-grid and big RV banks. Wiring smaller packs to the same energy instead follows the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a>; panel ranges for a 4kWh bank are on the <a href=\"/12v-lifepo4-battery-for-solar/\">solar page</a>, and charge profiles for a bank this size are in the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a>.",
               "One caution: a single 314Ah battery is a single point of failure and a heavy lift (around 60–70 lb). For mission-critical setups, two smaller packs in parallel add redundancy. This is also the class where Eco-Worthy's value line bottoms out - <a href=\"/eco-worthy-vs-litime-12v/\">Eco-Worthy vs LiTime</a> prices that fight."]),
            C("rv-batteries", "RV", "12V LiFePO4 Batteries for RVs",
              "Batteries marketed for RV and camper use, ranked by $/Wh.",
              "rv",
              ["For RV house power, LiFePO4 wins on usable capacity (nearly 100% vs ~50% for lead-acid), weight, and charge speed from solar or a converter. The packs in the price table are the ones makers sell specifically for RV use.",
               "Before you buy: confirm your converter/charger has a lithium profile (or budget for one), and get low-temperature protection if you camp below freezing - charging a frozen LiFePO4 battery damages it. What the BMS cutoff does in a parked rig, and how to store the batteries over winter, is in the <a href=\"/lifepo4-cold-weather-charging/\">cold-weather charging guide</a>. The three RV runtime questions are worked separately: <a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge hours</a>, <a href=\"/12v-battery-for-cpap/\">CPAP nights</a>, and the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a> for van conversions. Converter settings live in the <a href=\"/12v-lifepo4-charging-guide/\">charging guide</a>, and the swap economics are priced in the <a href=\"/lifepo4-vs-lead-acid-cost/\">lead-acid cost comparison</a>."]),
            C("marine-trolling-motor-batteries", "Marine", "12V LiFePO4 Trolling Motor & Marine Batteries",
              "Lightweight 12V packs for trolling motors and boats, by $/Wh.",
              "marine",
              ["On the water, weight is range. A 12V 100Ah LiFePO4 weighs about 24 lb against 60+ lb for lead-acid, and holds voltage flat through the discharge - your trolling motor pulls the same at 20% charge as at 90%. The price table ranks the packs sold for boats.",
               "Look for an IP-rated case and a BMS whose continuous rating covers your motor's max draw (a 55 lb-thrust motor pulls roughly 50A at full throttle). The winter version of this page is the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a> - same small packs, colder rules. Wiring two packs for a 24V motor follows the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a>, and the weight saving's other half is priced in the <a href=\"/lifepo4-vs-lead-acid-cost/\">lead-acid cost comparison</a>."]),
            C("how-to-choose", "How to choose", "How to Choose a 12V LiFePO4 Battery",
              "Size, BMS, low-temp protection and $/Wh - the checks that matter.",
              "top15",
              ["<b>1. Start with $/Wh.</b> Sticker prices mislead because capacities differ; cost per watt-hour is the comparison. <b>2. Size from your loads:</b> watt-hours = watts × hours; a 100Ah pack holds 1,280Wh. The <a href=\"/battery-runtime-calculator/\">battery runtime calculator</a> does that arithmetic for you and names the capacity class.<b>3. Low-temp protection</b> is non-negotiable if the battery will ever charge below freezing. <b>4. Check series/parallel limits</b> if you may expand later. <b>5. Bluetooth monitoring</b> is genuinely useful - state-of-charge guessing is the top complaint with cheap packs. Two of those checks have their own pages: series and parallel limits are worked in the <a href=\"/12v-lifepo4-series-parallel-guide/\">series-parallel guide</a>, and the cost of the chemistry decision is priced in the <a href=\"/lifepo4-vs-lead-acid-cost/\">lead-acid cost comparison</a>. Cold-season buyers should also read the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide's</a> charge-warm rules and the <a href=\"/12v-lifepo4-charging-guide/\">charging guide's</a> profile table; van conversions start from the <a href=\"/van-life-battery-sizing/\">van-life sizing worksheet</a>, and a CPAP load is sized in the <a href=\"/12v-battery-for-cpap/\">CPAP guide</a>.",
               "The table on this page lists the 15 cheapest 12V batteries by price per watt-hour right now."]),
        ],
    },
    {
        "domain": "24vlifepo4battery.com", "name": "24V LiFePO4 Battery",
        "phrase": "24V LiFePO4 battery", "display": "24V LiFePO4 Battery", "pool": ["24v"], "faqs": FAQ_24V,
        "lede": "Every {phrase} from the major makers' own stores, ranked by <b>price per watt-hour</b> - the honest way to compare a compact 50Ah trolling pack against a 230Ah bank battery. {n} models tracked; cheapest stored energy is <b>${minppw}/Wh</b>, median ${medppw}/Wh. Prices refreshed {date}.",
        "clusters": [
            C("24v-100ah-lifepo4-battery", "100Ah", "24V 100Ah LiFePO4 Batteries",
              "The workhorse size: 2,560Wh for trolling motors, RVs and small solar - every 100Ah model by $/Wh.",
              "ah90_115",
              ["The 24V 100Ah battery (25.6V × 100Ah = 2,560Wh) is where 24V systems get serious: enough energy for a full day on a 24V trolling motor, a weekend of RV house loads, or a small off-grid solar bank - in one case with one BMS. Every model above stores the same 2,560Wh, so the $/Wh column is a pure price fight.",
               "What separates the rows beyond price: Bluetooth monitoring, self-heating for cold mornings on the water, low-temperature charge cut-off, and case format - the Group 31 drop-ins fit standard marine trays, the plain cases do not always. Multi-packs appear in this table at their bundle price; compare their $/Wh against the single units before assuming the bundle wins. Comparing the two brands that dominate this class head to head? Our <a href=\"/litime-vs-eco-worthy-24v/\">LiTime vs Eco-Worthy 24V 100Ah comparison</a> puts their matched 100Ah models side by side on maker specs and live $/Wh."]),
            C("24v-230ah-lifepo4-battery", "230Ah", "24V 230Ah LiFePO4 Batteries",
              "5,888Wh in one Group 8D case - the big-bank option, compared by $/Wh.",
              "ah220_240",
              ["A 24V 230Ah battery stores 5,888Wh in one case, 15% more than a 48V 100Ah rack module (5,120Wh). It is the one-box answer for trucks, larger RVs and off-grid cabins that would otherwise wire two 100Ah packs in parallel, and one BMS means nothing to balance.",
               "The trade-offs are honest ones: an 8D lithium pack is still a heavy two-hand lift, and a single battery is a single point of failure where paralleled 100Ah units degrade gracefully. The heated variants in the table add self-heating for winter use; check each row's availability before you plan around one."]),
            C("trolling-motor-batteries", "Trolling motor", "24V LiFePO4 Trolling Motor Batteries",
              "24V packs for 70 and 80 lb trolling motors: run time, amp ratings and live prices.",
              "marine",
              ["A 24V trolling motor is the classic reason a 24V battery exists. Lithium changes the day on the water twice over: a 24V 100Ah LiFePO4 weighs roughly a third of the two lead-acids it replaces, and it holds voltage flat to empty, so the thrust you get at 90% charge is the thrust you get at 20%. The price table lists the ones makers sell for trolling and marine use.",
               "Fish in early-season cold? Look for low-temperature protection, so the battery won't take a charge while it's frozen. For hours on the water with your own motor, battery size and pace, use the <a href=\"/24v-trolling-motor-battery-runtime-calculator/\">24V trolling motor runtime calculator</a>."]),
            C("rv-batteries", "RV", "24V LiFePO4 Batteries for RVs & Trucks",
              "24V batteries sold for RVs and trucks, by price per watt-hour, and when 24V is worth it over 12V.",
              "rv",
              ["Sizing: a 24V 100Ah pack stores 2,560Wh (about a day of lights, fridge, furnace fan and device charging); the <a href=\"/24v-230ah-lifepo4-battery/\">24V 230Ah class</a> stores 5,888Wh for multi-day boondocking."]),
            C("solar-batteries", "Solar", "24V LiFePO4 Batteries for Solar & Off-Grid",
              "24V batteries sold for solar, with the panels and charge controller each size needs.",
              "solar_kw",
              ["Solar is the daily-cycling job: the bank charges from the panels by day and carries the loads at night, so cycle life and cost per watt-hour matter more than peak specs. The price table lists the 24V models whose makers name solar or off-grid use. The panel table compares every 24V battery we track.",
               "When is 24V the right solar bus voltage? In the middle: a 24V bank pairs with the 1–3kW inverter class that runs cabins, workshops, larger RVs and small off-grid homes - at 2,000W a 24V system draws about half the current of a 12V one (~78A vs ~156A), so cables and losses stay sane, while the bank stays one or two batteries instead of a rack. Below that class, 12V is simpler; above it, 48V takes over. Building the bank from two 12V packs in series instead of a native 24V battery is the other real option - our <a href=\"/series-vs-native-24v/\">series vs native 24V guide</a> walks through the trade-offs, and the <a href=\"/how-to-choose-24v-lifepo4-battery/\">24V buying guide</a> covers sizing from your daily loads.",
               "Want the most energy in one battery? LiTime sells its 5,888Wh size under several near-identical titles, and the <a href=\"/24v-230ah-lifepo4-battery/\">24V 230Ah comparison</a> shows what changes between the truck, RV and self-heating listings. If the system is going in a vehicle, the <a href=\"/rv-batteries/\">24V RV and truck table</a> lists the packs sold for that."]),
        ],
    },
    {
        "domain": "serverrackbatteries.com", "name": "Server Rack Batteries",
        "phrase": "server rack batteries", "display": "Server Rack Batteries", "pool": ["rack"], "faqs": FAQ_RACK,
        "lede": "Every {phrase} module we can source from the makers' own stores, ranked by <b>price per watt-hour</b>. Rack modules are usually the cheapest way to buy lithium storage - currently <b>${minppw}/Wh</b> at the low end across {n} tracked modules. Prices refreshed {date}.",
        "clusters": [
            C("48v-100ah-server-rack-battery", "100Ah rack", "48V 100Ah Server Rack Batteries",
              "Every 5.12kWh rack battery side by side: heater, Bluetooth, WiFi, UL listing and price.",
              "all",
              ["The 48V 100Ah rack module (5.12kWh, 3U or 4U) is the atom of modern home storage: every major brand sells one, they all store identical energy, and they parallel into banks of 10–100kWh+. That makes $/Wh a pure price fight - the table above is the fight, live.",
               "Beyond price, compare cycle-life ratings, the inverter compatibility list, and whether the BMS supports closed-loop communication with your inverter brand."]),
            C("home-energy-storage", "Home storage", "Server Rack Batteries for Home Energy Storage",
              "What 10, 20 and 31kWh of home storage costs from each rack battery maker.",
              "all",
              ["Rack modules are how solar installers build home storage without the all-in-one markup: a cabinet, an inverter, and as many 5.12kWh modules as the house needs. The $/kWh column in the table is your storage cost before inverter and install - compare it against any packaged home battery quote.",
               "A common path: start with 2 modules (10.24kWh) for essentials backup, add modules yearly. Because modules parallel, the bank grows without replacing anything."]),
            C("10kwh-battery-bank", "10kWh bank", "Building a 10kWh Battery Bank from Server Rack Modules",
              "What two rack batteries cost from each brand, with and without heaters.",
              "all",
              ["Ten kWh is the most common home backup target, and with rack modules it is a two-module build: 2 × 5.12kWh = 10.24kWh. At the prices in the table, the batteries alone land near the $/kWh figure shown - typically well under a packaged 10kWh wall battery.",
               "Budget beyond the modules: a rack cabinet or wall bracket, a compatible hybrid inverter, and heavy-gauge interconnect cables. The modules' parallel limit (often 16+) leaves room to grow to 20kWh later.",
               "Starting smaller? The first step of the ladder is a single 5.12kWh module - our 48V sister site prices the <a href=\"https://48vlifepo4battery.com/5kwh-battery/\">5kWh battery class</a> and the full 5 → 10 → 20kWh ladder from the same live data."]),
            C("inverter-compatibility", "Inverter pairing", "Server Rack Battery Inverter Compatibility",
              "Why closed-loop comms fail, what EG4 and Growatt error codes mean, and which inverters each rack brand names.",
              "all",
              ["Nearly every rack module ships with CAN and RS485 ports and a published inverter compatibility list - Growatt, Deye, Sol-Ark, Luxpower, Victron, Schneider, SMA and Voltronic-based brands recur across brands. Closed-loop mode lets the battery's BMS set charge parameters directly; it is worth having, but every module also runs fine on voltage-based settings with any 48V inverter-charger.",
               "Before ordering, find your exact inverter model on the module maker's compatibility list (linked from each product page) and confirm the communication cable is included or available."]),
            C("how-many-server-rack-batteries", "Sizing guide", "How Many Server Rack Batteries Do You Need?",
              "Sizing a rack bank: loads, hours and module counts, with today's costs.",
              "all",
              ["Work backwards from loads. List what must stay on (fridge ~150W, lights ~100W, internet ~20W, furnace blower ~400W), multiply total watts by the hours of backup you want, and divide by 5,120Wh per module. Example: 670W × 10 hours ≈ 6.7kWh → 2 modules with headroom.",
               "Then sanity-check against daily solar production if you have panels: a bank much larger than a day's surplus rarely fills. The table below prices your module options at today's $/Wh."]),
        ],
    },
]

# "12V lithium battery" and "24V lithium battery" are searched more than the
# LiFePO4 versions, and neither homepage title had the word. The 48V title
# stays as it is: it earns nearly every click the four sites get.
LITHIUM_TITLE = {"12vlifepo4battery.com", "24vlifepo4battery.com"}

# ---------- ranking + internal-link pass (2026-12-17) ----------
# Search-facing <title> overrides for cluster pages whose h1 stays as is.
# Picked from Serpstat US volumes, Dec 17: "lithium golf cart batteries"
# 18,100/mo (KD 13), "48v golf cart lithium battery" 2,900 (KD 28),
# "marine lithium battery" 6,600 (KD 9), "trolling motor lithium battery"
# 4,400 (KD 10). Research: project files research-2026-12-17/.
CLUSTER_SEO_TITLES = {
    ("48vlifepo4battery.com", "golf-cart-batteries"):
        "48V Golf Cart Lithium Batteries: LiFePO4 Packs Ranked by $/Wh",
    ("12vlifepo4battery.com", "marine-trolling-motor-batteries"):
        "Marine Lithium Batteries: 12V LiFePO4 Trolling Motor Batteries by $/Wh",
}
for _s in SITES:
    for _c in _s["clusters"]:
        _t = CLUSTER_SEO_TITLES.get((_s["domain"], _c["slug"]))
        if _t:
            _c["seo_title"] = _t

# Extra same-site "Keep comparing" links, so newer guides get links from the
# older pages that cover the same question. Unknown slugs are skipped at build.
EXTRA_RELATED = {
    "12vlifepo4battery.com": {
        "12v-100ah-lifepo4-battery": ["best-12v-lifepo4-battery", "litime-vs-redodo", "is-battle-born-worth-it", "group-24-27-31-lithium-battery", "lifepo4-price-index"],
        "12v-200ah-lifepo4-battery": ["12v-400ah-lifepo4-battery", "group-24-27-31-lithium-battery", "best-12v-lifepo4-battery", "cheapest-way-to-buy-kwh"],
        "12v-314ah-lifepo4-battery": ["12v-400ah-lifepo4-battery", "cheapest-way-to-buy-kwh"],
        "marine-trolling-motor-batteries": ["kayak-fish-finder-battery", "group-24-27-31-lithium-battery", "ice-fishing-battery-guide"],
        "ice-fishing-battery-guide": ["kayak-fish-finder-battery"],
        "12v-50ah-lifepo4-battery": ["kayak-fish-finder-battery"],
        "litime-vs-renogy-12v-100ah": ["litime-vs-redodo"],
        "eco-worthy-vs-litime-12v": ["litime-vs-redodo"],
        "battle-born-alternatives": ["is-battle-born-worth-it"],
        "rv-batteries": ["best-12v-lifepo4-battery", "group-24-27-31-lithium-battery", "lifepo4-storage-voltage", "starlink-mini-12v-battery"],
        "12v-lifepo4-charging-guide": ["lifepo4-storage-voltage"],
        "12v-lifepo4-voltage-chart": ["lifepo4-storage-voltage"],
        "lifepo4-battery-charger": ["lifepo4-storage-voltage", "lifepo4-vs-lithium-ion"],
        "lifepo4-cold-weather-charging": ["lifepo4-storage-voltage", "ice-fishing-battery-guide"],
        "lifepo4-battery-wont-charge-bms": ["lifepo4-storage-voltage", "lifepo4-battery-warranty"],
        # warranty guide (2026-12-19): brand alternatives pages and the buyer-risk pages
        "litime-alternatives": ["lifepo4-battery-warranty"],
        "renogy-alternatives": ["lifepo4-battery-warranty"],
        "redodo-alternatives": ["lifepo4-battery-warranty"],
        "eco-worthy-alternatives": ["lifepo4-battery-warranty"],
        "sungoldpower-alternatives": ["lifepo4-battery-warranty"],
        "bluetti-alternatives": ["lifepo4-battery-warranty"],
        "cheapest-12v-lifepo4-battery": ["best-12v-lifepo4-battery", "litime-vs-redodo", "lifepo4-battery-warranty", "lifepo4-price-index", "cheapest-way-to-buy-kwh"],
        "battery-runtime-calculator": ["12v-400ah-lifepo4-battery", "starlink-mini-12v-battery"],
        "van-life-battery-sizing": ["12v-400ah-lifepo4-battery", "starlink-mini-12v-battery"],
        "how-to-choose": ["lifepo4-vs-lithium-ion", "best-12v-lifepo4-battery", "lifepo4-battery-warranty"],
        "best-12v-lifepo4-battery": ["lifepo4-vs-lithium-ion", "lifepo4-price-index"],
        "are-cheap-lifepo4-batteries-safe": ["lifepo4-vs-lithium-ion"],
    },
    "24vlifepo4battery.com": {
        "how-to-choose-24v-lifepo4-battery": ["12v-vs-24v-vs-48v-solar-system"],
        "series-vs-native-24v": ["12v-vs-24v-vs-48v-solar-system"],
        "what-size-inverter-for-24v-lifepo4-battery": ["12v-vs-24v-vs-48v-solar-system"],
        "solar-batteries": ["12v-vs-24v-vs-48v-solar-system", "what-size-inverter-for-24v-lifepo4-battery"],
        "24v-100ah-lifepo4-battery": ["12v-vs-24v-vs-48v-solar-system", "price-per-watt-hour"],
        "trolling-motor-batteries": ["24v-battery-for-80-lb-trolling-motor", "24v-vs-36v-trolling-motor-battery"],
        "24v-trolling-motor-battery-runtime-calculator": ["24v-vs-36v-trolling-motor-battery"],
        "rv-batteries": ["what-size-inverter-for-24v-lifepo4-battery", "12v-vs-24v-vs-48v-solar-system"],
        "24v-230ah-lifepo4-battery": ["what-size-inverter-for-24v-lifepo4-battery", "price-per-watt-hour"],
        "cheapest-24v-lifepo4-battery": ["price-per-watt-hour"],
        "24v-battery-for-80-lb-trolling-motor": ["24v-vs-36v-trolling-motor-battery"],
        "litime-vs-eco-worthy-24v": ["price-per-watt-hour"],
    },
    "48vlifepo4battery.com": {
        "golf-cart-batteries": ["36v-vs-48v-golf-cart-battery"],
        "golf-cart-battery-cost": ["36v-vs-48v-golf-cart-battery"],
        "golf-cart-lithium-battery-calculator": ["36v-vs-48v-golf-cart-battery"],
        "cheapest-48v-lifepo4-battery": ["best-48v-lifepo4-battery", "wholesale-48v-lifepo4-batteries"],
        "48v-100ah-lifepo4-battery": ["best-48v-lifepo4-battery"],
        "home-battery-backup": ["best-48v-lifepo4-battery", "what-size-inverter-for-48v-battery-bank"],
        "how-to-charge-48v-lifepo4-battery": ["best-48v-lifepo4-battery", "48v-lifepo4-voltage-chart"],
        "server-rack-batteries": ["best-48v-lifepo4-battery"],
        "solar-storage-batteries": ["what-size-inverter-for-48v-battery-bank", "off-grid-48v-battery-bank"],
        "off-grid-48v-battery-bank": ["what-size-inverter-for-48v-battery-bank", "wholesale-48v-lifepo4-batteries"],
        "48v-314ah-lifepo4-battery": ["wholesale-48v-lifepo4-batteries"],
        "whole-home-battery-backup": ["what-size-inverter-for-48v-battery-bank"],
    },
    "serverrackbatteries.com": {
        "cheapest-server-rack-battery": ["vatrer-vs-eco-worthy-server-rack-battery", "eg4-vs-sok-vs-ruixu-vs-eco-worthy", "server-rack-vs-wall-mount-battery", "used-server-rack-batteries"],
        "inverter-compatibility": ["vatrer-vs-eco-worthy-server-rack-battery", "eg4-vs-sok-vs-ruixu-vs-eco-worthy"],
        "what-is-a-server-rack-battery": ["server-rack-vs-wall-mount-battery", "eg4-vs-sok-vs-ruixu-vs-eco-worthy"],
        "where-to-install-server-rack-battery": ["server-rack-vs-wall-mount-battery"],
        "how-many-server-rack-batteries": ["server-rack-vs-wall-mount-battery"],
        "server-rack-battery-vs-powerwall-cost": ["server-rack-vs-wall-mount-battery"],
        "rack-battery-winter-heating-guide": ["vatrer-vs-eco-worthy-server-rack-battery", "server-rack-battery-for-off-grid-solar"],
        "48v-100ah-server-rack-battery": ["what-is-a-server-rack-battery", "used-server-rack-batteries"],
        "home-energy-storage": ["server-rack-battery-for-off-grid-solar", "what-is-a-server-rack-battery"],
        "10kwh-battery-bank": ["server-rack-battery-for-off-grid-solar"],
        "server-rack-battery-price-per-kwh": ["used-server-rack-batteries"],
        "server-rack-vs-wall-mount-battery": ["what-is-a-server-rack-battery"],
    },
}

# The same guide on the sister sites. Rendered as a short "same guide for
# other systems" list on each member page; a slug that isn't a guide on that
# site is skipped at build, so a missing page never makes a dead link.
CROSS_SITE_GROUPS = [
    {"12vlifepo4battery.com": "12v-lifepo4-voltage-chart", "24vlifepo4battery.com": "24v-lifepo4-voltage-chart",
     "48vlifepo4battery.com": "48v-lifepo4-voltage-chart"},
    {"12vlifepo4battery.com": "what-size-inverter-for-12v-lifepo4-battery",
     "24vlifepo4battery.com": "what-size-inverter-for-24v-lifepo4-battery",
     "48vlifepo4battery.com": "what-size-inverter-for-48v-battery-bank",
     "serverrackbatteries.com": "inverter-compatibility"},
    {"12vlifepo4battery.com": "12v-lifepo4-charging-guide", "24vlifepo4battery.com": "charging-24v-lifepo4-battery",
     "48vlifepo4battery.com": "how-to-charge-48v-lifepo4-battery"},
    {"12vlifepo4battery.com": "cheapest-12v-lifepo4-battery", "24vlifepo4battery.com": "cheapest-24v-lifepo4-battery",
     "48vlifepo4battery.com": "cheapest-48v-lifepo4-battery", "serverrackbatteries.com": "cheapest-server-rack-battery"},
    {"12vlifepo4battery.com": "12v-battery-for-cpap", "24vlifepo4battery.com": "24v-battery-for-cpap"},
    {"12vlifepo4battery.com": "12v-lifepo4-series-parallel-guide", "24vlifepo4battery.com": "series-vs-native-24v",
     "48vlifepo4battery.com": "48v-lifepo4-series-parallel-guide"},
    {"12vlifepo4battery.com": "12v-lifepo4-battery-for-solar", "24vlifepo4battery.com": "12v-vs-24v-vs-48v-solar-system",
     "48vlifepo4battery.com": "48v-vs-12v-for-solar"},
    {"48vlifepo4battery.com": "price-per-watt-hour", "24vlifepo4battery.com": "price-per-watt-hour",
     "serverrackbatteries.com": "server-rack-battery-price-per-kwh"},
    {"48vlifepo4battery.com": "48v-battery-bank-calculator", "serverrackbatteries.com": "how-many-server-rack-batteries"},
    {"12vlifepo4battery.com": "lifepo4-cold-weather-charging", "serverrackbatteries.com": "rack-battery-winter-heating-guide",
     "48vlifepo4battery.com": "golf-cart-lithium-winter-storage"},
]
_SITE_LABEL = {"12vlifepo4battery.com": "12V", "24vlifepo4battery.com": "24V",
               "48vlifepo4battery.com": "48V", "serverrackbatteries.com": "Server rack"}

def cross_site_html(domain, slug):
    """'Same guide for other systems' list for a guide page, or '' if none."""
    items = []
    for grp in CROSS_SITE_GROUPS:
        if grp.get(domain) != slug:
            continue
        for d, other in grp.items():
            if d == domain:
                continue
            g = next((x for x in GUIDES.get(d, []) if x["slug"] == other), None)
            if not g:
                continue
            items.append(f'<li><a href="https://{d}/{other}/">{esc(g["h1"])}</a>'
                         f'<p>{_SITE_LABEL[d]} version, on our sister tracker {d}.</p></li>')
    if not items:
        return ""
    return f'<h2>The same guide for other systems</h2><ul class="links">{"".join(items)}</ul>'



# ---------- phase 2: product pages, facet hubs, deals ----------
# Spec: research/product-pages-spec-2026-11-21.md (verdicts binding).
HISTORY_PATH = ROOT / "data" / "price_history.json"
PROD_URL = {}   # (segment, catalog url) -> absolute product-page url.
SLUG_OF = {}    # (segment, catalog url) -> slug on its home site.
# Keyed by segment as well as URL: maker feeds emit variant rows that share
# one listing URL across voltage classes (e.g. one LiTime listing selling
# 12V and 24V variants), and each variant's canonical page lives on its own
# home site.
HOME_DOMAIN = {"rack": "serverrackbatteries.com",
               "48v": "48vlifepo4battery.com",
               "12v": "12vlifepo4battery.com",
               "24v": "24vlifepo4battery.com"}
DOMAIN_SEG = {v: k for k, v in HOME_DOMAIN.items()}
# Wave rollout: sites whose product pages / facet hubs / deals render.
PHASE2_SITES = {"serverrackbatteries.com", "12vlifepo4battery.com",
                "48vlifepo4battery.com", "24vlifepo4battery.com"}

def _has(t, *ws):
    return any(w in t for w in ws)

# Slug tokens, applied in this whitelist order (spec section 1).
TOKEN_RULES = [
    ("heated", lambda p, t: _has(t, "heated", "self-heating", "self heating", "liheat")),
    ("bluetooth", lambda p, t: "bluetooth" in t),
    ("wifi", lambda p, t: _has(t, "wifi", "wi-fi")),
    ("wall", lambda p, t: _has(t, "wall-mounted", "wall mounted", "wall-mount")),
    ("rack", lambda p, t: p["type"] == "rack-battery" or "rack" in t),
    ("trolling", lambda p, t: "trolling" in t),
    ("rv", lambda p, t: re.search(r"\brv\b", t) is not None),
    ("golf", lambda p, t: "golf" in t),
    ("marine", lambda p, t: "marine" in t),
    ("low-temp", lambda p, t: _has(t, "low-temp", "low temp")),
    ("smart", lambda p, t: "smart" in t),
    ("8d", lambda p, t: re.search(r"\b8d\b", t) is not None),
]

def class_int(p):
    v = volts(p)
    if v is None:
        return None
    for nominal, ci in ((12.8, 12), (25.6, 24), (38.4, 36), (51.2, 48)):
        if abs(v - nominal) < 1.5:
            return ci
    return int(round(v))

def brand_slug(b):
    return re.sub(r"[^a-z0-9]+", "-", b.lower()).strip("-")

def descriptive_slug(p):
    a = ah_of(p)
    ci = class_int(p)
    if a is None or ci is None:
        return None
    head = [brand_slug(p["brand"]), f"{ci}v", f"{int(round(a))}ah"]
    t = p["title"].lower()
    toks = [name for name, fn in TOKEN_RULES if fn(p, t)][:3]
    while toks and len("-".join(head + toks)) > 63:
        toks.pop()
    return "-".join(head + toks)

def assign_slugs(home_pool):
    """{catalog url: slug} for one URL-deduped home pool. Colliding
    descriptive slugs get a -<sha1(url)[:6]> suffix on every member."""
    # Split capacity-variant rows (url carries "?variant=", added by the
    # fetcher 2026-11-24) are slugged AFTER every plain-listing row, so a
    # new variant can never push a collision suffix onto - and so rename -
    # an existing, already-indexed product page.
    legacy = [p for p in home_pool if "?variant=" not in p["url"]]
    late = [p for p in home_pool if "?variant=" in p["url"]]
    groups = {}
    for p in legacy:
        s = descriptive_slug(p)
        if s:
            groups.setdefault(s, []).append(p)
    out = {}
    for s, rows in groups.items():
        if len(rows) == 1:
            out[rows[0]["url"]] = s
        else:
            for p in rows:
                h = hashlib.sha1(p["url"].encode()).hexdigest()[:6]
                out[p["url"]] = f"{s}-{h}"
    taken = set(out.values())
    for p in late:
        s = descriptive_slug(p)
        if not s:
            continue
        if s in taken:
            s = f"{s}-{hashlib.sha1(p['url'].encode()).hexdigest()[:6]}"
        out[p["url"]] = s
        taken.add(s)
    return out

# Price-position classes (spec section 1): home pool x Ah band.
AH_BANDS = [("60Ah and under", lambda a: a <= 60),
            ("90-115Ah", lambda a: 90 <= a <= 115),
            ("180-235Ah", lambda a: 180 <= a <= 235),
            ("280-330Ah", lambda a: 280 <= a <= 330)]

def class_context(p, home_pool):
    a = ah_of(p)
    rows, label = None, "all tracked models on this site"
    if a is not None:
        for lab, fn in AH_BANDS:
            if fn(a):
                rows = [q for q in home_pool
                        if ah_of(q) is not None and fn(ah_of(q))]
                label = lab
                break
    if not rows:
        rows = list(home_pool)
    rows = sorted(rows, key=ppw)
    rank = next(i for i, q in enumerate(rows) if q["url"] == p["url"]) + 1
    med = statistics.median(ppw(q) for q in rows)
    return {"rows": rows, "rank": rank, "n": len(rows), "label": label,
            "median": med, "cheap": rows[0]}

WH_METHOD_NOTES = {
    "v-times-ah": "Capacity computed from the maker's rated volts x amp-hours.",
    "variant-ah-x-title-v": "Capacity computed from the maker's rated volts x amp-hours for this variant.",
    "explicit-wh": "Capacity as stated in watt-hours in the maker's own listing.",
    "stated-kwh": "Capacity as stated in kilowatt-hours in the maker's own listing.",
    "body-wh-before-capacity-label": "Capacity as stated in watt-hours in the maker's own listing.",
    "explicit-wh-variant-bundle-sum": "Capacity is the sum of the bundled components' stated watt-hours in the maker's listing.",
    "body-mode-wh": "Capacity taken from the watt-hour figure the maker's listing states most consistently.",
    "override-curated": "Capacity verified against the maker's published specification for this model.",
}

PROD_TITLE = {}  # (segment, url) -> short page title, unique within a site


def product_titles(seg, hp):
    """Short product page titles. Makers' own titles run to 160 characters, so
    a search result cut them before the price. Two listings of one battery get
    the words that tell them apart."""
    groups = {}
    for p in hp:
        n = _PACKS.match(p["title"]) or re.search(r"\b([2-9]) ?[-]?packs?\b", p["title"], re.I)
        if not content_compare.ah(p):
            groups.setdefault(short_name(p["title"], p["brand"])[:55], []).append(p)
            continue
        base = content_compare.label(p)
        if n:
            base = re.sub(r"\b48V\b", "12V" if seg == "12v" else "24V" if seg == "24v" else "48V", base) + f", {n.group(1)}-pack"
        groups.setdefault(base, []).append(p)
    taken = set()
    for base, ps in groups.items():
        for p in ps:
            t = base
            if len(ps) > 1:
                use = [w for w, rx in (("Truck", r"\btruck"), ("RV", r"\brvs?\b"), ("Marine", r"marine"), ("Golf", r"golf"), ("WiFi", r"wi.?fi"),
                                       ("Mini", r"\bmini\b"), ("LiHeat", r"liheat"), ("Off-Grid", r"off.?grid"), ("Smart BMS", r"smart"), ("RS485", r"rs485|\bcom\b")) if re.search(rx, p["title"], re.I) and w.lower() not in base.lower()]
                if use:
                    t += f" ({'/'.join(use[:2])})"
            k = 2
            while t in taken:
                t, k = f"{t.split(', listing ')[0]}, listing {k}", k + 1
            taken.add(t)
            PROD_TITLE[(seg, p["url"])] = t


_PACKS = re.compile(r"\s*([2-9]) ?[x×]\s", re.I)


def product_ld(p, site, slug):
    a = p.get("display_ah") or ah_of(p)
    ah_val = None
    if a is not None:
        ah_val = int(a) if float(a).is_integer() else round(a, 1)
    props = [{"@type": "PropertyValue", "name": "Capacity",
              "value": p["wh"], "unitText": "Wh"}]
    if ah_val is not None:
        props.append({"@type": "PropertyValue", "name": "Amp-hours",
                      "value": ah_val, "unitText": "Ah"})
    if volts(p) is not None:
        props.append({"@type": "PropertyValue", "name": "Nominal voltage",
                      "value": volts(p), "unitText": "V"})
    props.append({"@type": "PropertyValue", "name": "Price per watt-hour",
                  "value": ppw(p), "unitText": "USD/Wh"})
    # Nothing at all while nobody knows whether it ships now (content_compare.CHECK).
    state = ("OutOfStock" if not p.get("available", True) else
             {"": "InStock", "preorder": "PreOrder", "backordered": "BackOrder"}.get(content_compare.ships_later(p)))
    ld = {"@context": "https://schema.org", "@type": "Product",
          "name": p["title"],
          "brand": {"@type": "Brand", "name": p["brand"]},
          "url": f"https://{site['domain']}/product/{slug}/",
          "additionalProperty": props,
          "offers": {"@type": "Offer", "url": p["url"],
                     "priceCurrency": "USD", "price": p["price"],
                     **({"availability": "https://schema.org/" + state} if state else {}),
                     "seller": {"@type": "Organization",
                                "name": f"{p['brand']} (maker's store)"}}}
    return f'<script type="application/ld+json">{json.dumps(ld)}</script>'

def mini_table(rows, self_p, start=0):
    top = max(map(ppw, rows))
    trs = []
    for i, q in enumerate(rows, start):
        me = q["url"] == self_p["url"]
        link = PROD_URL.get((segment(q), q["url"]))
        name = f'<a href="{esc(link)}">{name_html(q)}</a>' if link else name_html(q)
        trs.append(f'<tr data-i="{i}" data-p="{money(q["price"])}"{" class=me" if me else ""}><td>{name}{" (this battery)" if me else ""}</td>'
                   f'<td class="num pricedata">{money(q["price"])}</td>'
                   f'<td class="num pw pricedata">{ppw_bar(q, top)}</td></tr>')
    return ('<div class="tw"><table><thead><tr><th scope="col">Battery</th>'
            '<th scope="col" class="num">Price</th><th scope="col" class="num">$/Wh</th></tr></thead>'
            f'<tbody>{"".join(trs)}</tbody></table></div>')

def spec_table(p, rank, cc, avail_txt, note, store_host):
    v, a = volts(p), p.get("display_ah") or ah_of(p)
    feats = [n for k, n in (("heat", "Self-heating"), ("bt", "Bluetooth")) if k in _row_feats(p)]
    rows = [("Brand", esc(p["brand"])),
            ("Rated energy", f'{p["wh"]:,.0f}Wh ({p["wh"] / 1000:.2f}kWh). {esc(note)}'),
            ("Capacity", f"{a:g}Ah" if a else ""), ("Nominal voltage", f"{v}V" if v else ""),
            ("Price", f'<span class="pricedata">{money(p["price"])}</span>'),
            ("Price per watt-hour", f'<span class="pricedata">${ppw(p):.3f}/Wh (${ppw(p) * 1000:,.0f}/kWh)</span>'),
            ("Rank in class", f'#{rank} of {cc["n"]}, {esc(cc["label"])}'),
            ("Named in the listing", ", ".join(feats)),
            ("Availability", avail_txt), ("Price source", f'{esc(p["brand"])}\'s own store ({esc(store_host)})')]
    return ('<div class="tw specs"><table><tbody>'
            + "".join(f'<tr><th scope="row">{k}</th><td>{d}</td></tr>' for k, d in rows if d) + '</tbody></table></div>')

def capacity_link(site, pool, p, by_slug):
    """Most specific existing cluster/guide page (slug contains 'ah') whose
    table contains this product - the product's capacity-class parent."""
    cands = []
    pages = [(c["slug"], FILTERS[c["filter"]](pool)) for c in site["clusters"]]
    pages += [(g["slug"], resolve_rows(g.get("filter"), pool))
              for g in GUIDES.get(site["domain"], [])]
    for slug, rows in pages:
        if "ah" not in slug or not rows:
            continue
        if any(q["url"] == p["url"] for q in rows):
            cands.append((len(rows), slug))
    if not cands:
        return None
    cands.sort()
    return cands[0][1]

# Facet hubs (spec section 3 verdicts). Facets render only at >=3 rows;
# brand hubs render at >=2 (entity pages - see facet_hubs).
PRICE_BANDS = {
    "12vlifepo4battery.com": [(0, 500, "Under $500", "under-500"),
                              (500, 1000, "$500 to $1,000", "500-to-1000"),
                              (1000, None, "$1,000 and up", "over-1000")],
    "48vlifepo4battery.com": [(0, 1000, "Under $1,000", "under-1000"),
                              (1000, 2000, "$1,000 to $2,000", "1000-to-2000"),
                              (2000, None, "$2,000 and up", "over-2000")],
    "serverrackbatteries.com": [(500, 1000, "$500 to $1,000", "500-to-1000"),
                                (1000, 2000, "$1,000 to $2,000", "1000-to-2000"),
                                (2000, None, "$2,000 and up", "over-2000")],
    # 24V pool prices run $350-$2,088 (19 SKUs, 2026-11-21 pull): bands
    # split 5 / 6 / 8 rows.
    "24vlifepo4battery.com": [(0, 500, "Under $500", "under-500"),
                              (500, 1000, "$500 to $1,000", "500-to-1000"),
                              (1000, None, "$1,000 and up", "over-1000")],
}
HEATED_TEST = lambda p: title_has(p, "heated", "self-heating", "self heating", "liheat")

def plural_display(site):
    d = site["display"]
    return d[:-1] + "ies" if d.endswith("Battery") else d

def facet_hubs(site, pool):
    hubs = []
    pd = plural_display(site)
    counts = {}
    for p in pool:
        counts[p["brand"]] = counts.get(p["brand"], 0) + 1
    for b in sorted(counts):
        # Brand hubs are entity pages, not facets: they render at >=2
        # models so a brand that holds homepage top-pick slots always has
        # a hub (Eco-Worthy on 24V: exactly 2 models, both pool leaders at
        # $0.156/Wh, previously hub-less while 3+ model brands had hubs -
        # Phase A completion spec 1, 2026-11-22). Other facets stay >=3.
        if counts[b] >= 2:
            hubs.append({"slug": f"brand/{brand_slug(b)}", "kind": "brand", "key": b,
                         "h1": f"{b} {pd}",
                         "blurb": f"Every {b} model in this tracker, ranked by $/Wh.",
                         "rows": sorted([p for p in pool if p["brand"] == b], key=ppw)})
    for lo, hi, label, slug in PRICE_BANDS[site["domain"]]:
        rows = sorted([p for p in pool
                       if p["price"] >= lo and (hi is None or p["price"] < hi)], key=ppw)
        if len(rows) >= 3:
            hubs.append({"slug": slug, "kind": "price", "key": label,
                         "h1": f"{pd} - {label}",
                         "blurb": f"Tracked models priced {label.lower()}, ranked by $/Wh.",
                         "rows": rows})
    rows = sorted(FILTERS["ah5_60"](pool), key=ppw)
    if len(rows) >= 3:
        hubs.append({"slug": "compact-batteries", "kind": "capacity", "key": "5-60Ah",
                     "h1": f"Compact {pd} (5-60Ah)",
                     "blurb": "Small 5-60Ah packs for portable and space-tight jobs, ranked by $/Wh.",
                     "rows": rows})
    rows = sorted([p for p in pool if HEATED_TEST(p)], key=ppw)
    if len(rows) >= 3:
        hubs.append({"slug": "heated-batteries", "kind": "heated", "key": "heated",
                     "h1": f"Heated {pd}",
                     "blurb": "Models whose maker listing names self-heating, ranked by $/Wh.",
                     "rows": rows})
    rows = sorted([p for p in pool if title_has(p, "bluetooth")], key=ppw)
    if len(rows) >= 3:
        hubs.append({"slug": "bluetooth-batteries", "kind": "bluetooth", "key": "bluetooth",
                     "h1": f"{pd} with Bluetooth",
                     "blurb": "Models whose maker listing names Bluetooth monitoring, ranked by $/Wh.",
                     "rows": rows})
    if site["domain"] == "12vlifepo4battery.com":
        rows = sorted([p for p in pool if title_has(p, "group")], key=ppw)
        if len(rows) >= 4:
            hubs.append({"slug": "group-size-batteries", "kind": "group", "key": "group",
                         "h1": "12V LiFePO4 Batteries by Group Size",
                         "blurb": "Drop-in group-size cases (Group 24, 27, 31, 8D and similar), ranked by $/Wh.",
                         "rows": rows})
    for h in hubs:
        h.update(content_compare.HUB_META.get((site["domain"], h["slug"]), {}))
    return hubs

def hub_prose(site, hub):
    rows = hub["rows"]
    n = len(rows)
    cheap = (in_stock(rows) or rows)[0]
    ppws = [ppw(p) for p in rows]
    med = statistics.median(ppws)
    if hub["kind"] == "brand":
        return (f"<p>{esc(hub['key'])} lists {n} models in this tracker's {esc(site['phrase'])} pool, "
                f"from {money(min(p['price'] for p in rows))} to {money(max(p['price'] for p in rows))}. "
                f"The cheapest {esc(hub['key'])} stored energy {_stk(cheap)} is the {esc(short_name(cheap['title'], cheap['brand']))}{esc(_note(cheap))} "
                f"at ${ppw(cheap):.3f}/Wh; the brand's median is ${med:.3f}/Wh. "
                f"Nobody pays for a spot here.</p>")
    if hub["kind"] == "price":
        medwh = statistics.median(p["wh"] for p in rows)
        return (f"<p>{n} tracked models are priced {esc(hub['key'].lower())} right now. In this band the "
                f"median battery stores {medwh:,.0f}Wh and the cheapest stored energy is "
                f"${ppw(cheap):.3f}/Wh ({esc(cheap['brand'])}); the band median is ${med:.3f}/Wh. "
                f"A lower sticker in this band is not automatically better value - the $/Wh column "
                f"is the comparison that matters.</p>")
    if hub["kind"] == "capacity":
        jobs = {"12vlifepo4battery.com": "fish finders, small trolling motors, portable power and tight battery boxes",
                "24vlifepo4battery.com": "trolling motors and tight battery boxes"}.get(site["domain"], "mowers, light carts and small off-grid systems")
        return (f"<p>Compact 5-60Ah packs trade a higher $/Wh for portability: {jobs}. {n} models are tracked here; the "
                f"cheapest {_stk(cheap)} is ${ppw(cheap):.3f}/Wh ({esc(cheap['brand'])}), the median "
                f"${med:.3f}/Wh. If your space allows a bigger case, the 100Ah class on the main table "
                f"usually stores energy for less." + (f" The winter job most of these packs are bought for is ice fishing - pack sizes by sonar load are in the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a>." if site["domain"] == "12vlifepo4battery.com" else "") + "</p>")
    if hub["kind"] == "heated":
        return (f"<p>These are the {n} listings with a built-in heater named in the title. Low-temperature protection isn't a heater: "
                f"it only stops the battery charging below freezing, so batteries with just that aren't here." + (f" The cold-season job these models are bought for is worked load by load in the <a href=\"/ice-fishing-battery-guide/\">ice fishing guide</a>." if site["domain"] == "12vlifepo4battery.com" else "") + (f" For a golf cart that sits in a cold shed, the <a href=\"/golf-cart-lithium-winter-storage/\">winter storage guide</a> covers when a heater is worth it and how to store a pack without one." if site["domain"] == "48vlifepo4battery.com" else "") + "</p>")
    if hub["kind"] == "bluetooth":
        return (f"<p>These are the {n} listings that name Bluetooth in the title. We haven't tried the apps, "
                f"so check the maker's page for what each one shows.</p>")
    if hub["kind"] == "group":
        return (f"<p>Group-size cases are built to drop into an existing lead-acid battery tray or box "
                f"(Group 24, 27, 31, 8D and similar). This hub is built from listing titles - the "
                f"{n} models whose maker listing names a group size - ranked by $/Wh. Measure your "
                f"tray before ordering; group sizes are close but not identical across brands.</p>")
    return ""

def facet_cards(hubs):
    if not hubs:
        return ""
    lis = "".join(f'<li><a href="/{h["slug"]}/">{esc(h["h1"])}</a></li>' for h in hubs)
    return f'<h2>Browse by brand, size and price</h2><ul class="pills">{lis}</ul>'

# Deals (spec section 4): launch gate >=DEALS_MIN_SNAPSHOTS snapshots spanning >=7 days.
def _parse_ts(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))

def _shared_urls():
    """Store URLs listed at more than one voltage. The history keeps one price
    per URL, so for these it can belong to the other battery: never show it."""
    segs = {}
    for p in json.loads(DATA.read_text())["products"]:
        segs.setdefault(p["url"], set()).add(segment(p))
    return {u for u, s in segs.items() if len(s) > 1}


def load_snapshots():
    try:
        h = json.loads(HISTORY_PATH.read_text())
        shared = _shared_urls()
        snaps = [{**s, "prices": {u: v for u, v in s["prices"].items() if u not in shared}}
                 for s in h.get("snapshots", []) if s.get("ts") and s.get("prices")]
        return sorted(snaps, key=lambda s: s["ts"])
    except Exception:
        return []

# ---------- price-trend sparklines (redesign pass 2026-11-22) ----------
# Rendered ONLY from real recorded snapshots in data/price_history.json:
# a product page gets a trend card when >=2 snapshots carry its URL, and
# the copy states the actual first/last snapshot dates. No points, no
# card - nothing is interpolated or projected.
_SNAP_CACHE = None

def price_series(url):
    global _SNAP_CACHE
    if _SNAP_CACHE is None:
        _SNAP_CACHE = load_snapshots()
    return [(s["ts"], s["prices"][url]) for s in _SNAP_CACHE
            if url in s.get("prices", {})]

def trend_html(p, site):
    pts = price_series(p["url"])
    if len(pts) < 2:
        return ""
    (t0, v0), (t1, v1) = pts[0], pts[-1]
    d0 = _parse_ts(t0).strftime("%B %d, %Y")
    d1 = _parse_ts(t1).strftime("%B %d, %Y")
    svg = linechart_html(pts, money, f"Recorded maker price since {d0}")
    lo_, hi_ = min(v for _, v in pts), max(v for _, v in pts)
    if v1 == v0 and lo_ != hi_:
        txt = (f'Back at {money(v1)}, the same as when tracking began {d0}, after moving between '
               f'{money(lo_)} and {money(hi_)} across {len(pts)} recorded snapshots.')
    elif v1 == v0:
        txt = (f'Held steady at {money(v1)} across all {len(pts)} recorded snapshots '
               f'since tracking began {d0}.')
    else:
        pct = (v1 - v0) / v0 * 100
        cls = "tdown" if pct < 0 else "tup"
        word = "Down" if pct < 0 else "Up"
        txt = (f'<span class="{cls}">{word} {abs(pct):.1f}%</span> since tracking began {d0}: '
               f'{money(v0)} then, {money(v1)} as of {d1} - {len(pts)} recorded snapshots.')
    return f'<h2>Price history</h2>{svg}<p>{txt}</p>' + price_history_table(p, pts)


def price_history_table(p, pts):
    """First, lowest, highest and latest recorded price, each with its date
    (Tier 3 item 11, Dec 29, 2026). Every row is a recorded snapshot."""
    day = lambda ts: f"{_parse_ts(ts):%B} {_parse_ts(ts).day}, {_parse_ts(ts).year}"
    lo = min(pts, key=lambda x: (x[1], x[0]))
    hi = min(pts, key=lambda x: (-x[1], x[0]))
    changes = sum(1 for a, b in zip(pts, pts[1:]) if a[1] != b[1])
    seen = lambda v: " (first seen)" if sum(1 for _, x in pts if x == v) > 1 else ""
    rows = [("Earliest price on record", pts[0]), (f"Lowest recorded{seen(lo[1])}", lo),
            (f"Highest recorded{seen(hi[1])}", hi), ("Latest recorded", pts[-1])]
    trs = "".join(f'<tr><td>{k}</td><td class="num pricedata">{money(v)}</td>'
                  f'<td class="num pricedata">${v / p["wh"]:.3f}</td><td>{day(t)}</td></tr>' for k, (t, v) in rows)
    return (f'<div class="tw"><table><thead><tr><th>Recorded price</th><th class="num">Price</th><th class="num">$/Wh</th>'
            f'<th>Date</th></tr></thead><tbody>{trs}</tbody></table></div>'
            f'<p class="muted">{changes} price change{"" if changes == 1 else "s"} across {len(pts)} snapshots. '
            'Our price record keeps the last 365 days, so "earliest" means the earliest still on record, not the day the battery launched. '
            'Prices are the maker\'s own store price as read by each refresh.</p>')

# Deals gate. The 7-day span is the real requirement (a 6-day-old
# baseline must exist). The snapshot minimum is only a density check: it
# was 24 assuming four refreshes a day, but GitHub drops many scheduled
# runs (~2/day observed 2026-11-21..24), so 12 keeps the same guarantee
# of real week-long history without stalling the first edition.
DEALS_MIN_SNAPSHOTS = 12
DEALS_MIN_SPAN_DAYS = 7

def deals_info(pool):
    """(gate_open, baseline_snapshot, drops, snapshots). Baseline = oldest
    snapshot at least 6 days older than the newest one."""
    snaps = load_snapshots()
    if not snaps:
        return False, None, [], snaps
    from datetime import timedelta
    latest = _parse_ts(snaps[-1]["ts"])
    span_days = (latest - _parse_ts(snaps[0]["ts"])).total_seconds() / 86400
    if len(snaps) < DEALS_MIN_SNAPSHOTS or span_days < DEALS_MIN_SPAN_DAYS:
        return False, None, [], snaps
    cutoff = latest - timedelta(days=6)
    eligible = [s for s in snaps if _parse_ts(s["ts"]) <= cutoff]
    if not eligible:
        return False, None, [], snaps
    base = eligible[0]
    drops = []
    for p in pool:
        old = base["prices"].get(p["url"])
        if old and p.get("available", True):
            drop = old - p["price"]
            if drop >= 25 and drop >= 0.05 * old:
                drops.append({"p": p, "old": old, "drop": drop,
                              "pct": drop / old * 100,
                              "old_ppw": old / p["wh"]})
    drops.sort(key=lambda d: -d["pct"])
    return True, base, drops, snaps

# ---------- wave 2 (2026-12-09): price-alert capture + generated alternatives ----------

# FormSubmit alias for hello@quietcoyotemn.com (Quiet Coyote mailbox, Jay-owned;
# activation email received 2026-12-09). Every signup posts here and lands as
# an email in that inbox carrying alert_site / floor_now / alert_below fields.
FORMSUBMIT_ID = "0270cb1cdc337496d5d39176fe07ea9b"

def alert_floor_threshold(pool):
    """(live floor $/Wh, alert threshold $/Wh). The threshold is the next whole
    cent below the floor, so 'below $X' always means a real drop from today."""
    floor = min(ppw(p) for p in pool)
    cents = math.ceil(floor * 100 - 1e-9) - 1
    return floor, cents / 100

_ALERT_SCRIPT = """<script>(function(){var b=document.getElementById("price-alert");if(!b)return;
var done="<p class=\\"done\\">"+b.dataset.done+"</p>";var f=b.querySelector("form");
if(location.search.indexOf("alert=thanks")>-1){f.outerHTML=done;return;}
f.addEventListener("submit",function(e){e.preventDefault();var d={};
f.querySelectorAll("input").forEach(function(i){if(i.name&&i.name!=="_next"&&i.name!=="_honey"&&i.name!=="_captcha")d[i.name]=i.value;});
var btn=f.querySelector("button");btn.disabled=true;btn.textContent="Adding you\\u2026";
fetch("https://formsubmit.co/ajax/__FID__",{method:"POST",headers:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(d)})
.then(function(r){if(!r.ok)throw 0;f.outerHTML=done;})
.catch(function(){btn.disabled=false;btn.textContent="Try again";});});})();</script>"""

def _alert_form(dom, path, fields, button):
    hidden = "".join(f'<input type="hidden" name="{k}" value="{esc(v)}">' for k, v in fields)
    return (f'<form class="alertform" method="POST" action="https://formsubmit.co/{FORMSUBMIT_ID}">'
            f'<input type="email" name="email" required placeholder="you@example.com" aria-label="Email address">'
            f'<input type="hidden" name="_template" value="table">'
            f'<input type="hidden" name="_captcha" value="false">'
            f'<input type="hidden" name="_next" value="https://{dom}{path}?alert=thanks">'
            + hidden +
            f'<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off" aria-hidden="true">'
            f'<button type="submit">{esc(button)}</button></form>')

def alert_capture_html(site, pool, path, scope=None):
    """Floor alert. scope=(label, rows) narrows it to a hub or cluster page:
    the floor is then the cheapest $/Wh among that page's own rows."""
    rows = scope[1] if scope else pool
    rows = in_stock(rows) or rows
    floor, thr = alert_floor_threshold(rows)
    phrase, dom = site["phrase"], site["domain"]
    label = scope[0] if scope else phrase
    thr_s = f"${thr:.2f}"
    done = f"You're on the list. We'll email you if the price falls below {thr_s}/Wh."
    fields = [("_subject", f"Price alert signup - {dom}"), ("alert_site", dom)]
    if scope:
        fields.append(("alert_scope", f"{label} ({path})"))
    fields += [("floor_now_per_wh", f"${floor:.3f}"), ("alert_below_per_wh", thr_s)]
    where = "we track" if not scope else "in this page's price table"
    # Hidden with the other prices, and no claim about today when nothing can be ordered (the frozen 12V site stays as it is).
    old = content_compare.frozen()
    now = "right now" if old or any(p.get("available", True) for p in rows) else "as last recorded"
    return (
        f'<div class="alertbox{"" if old else " pricedata"}" id="price-alert" data-done="{esc(done)}"><h2>Get an email when prices drop</h2>'
        f'<p>The lowest price {where} is <b>${floor:.3f}/Wh</b> {now}. We\'ll send one short email if it falls below <b>{thr_s}/Wh</b>. No newsletter.</p>'
        + _alert_form(dom, path, fields, f"Alert me below {thr_s}/Wh")
        + '<p class="fine">Reply to any alert to stop them.</p></div>'
        + _ALERT_SCRIPT.replace("__FID__", FORMSUBMIT_ID))

def product_alert_html(site, p, path):
    """Per-model drop alert. The trigger matches the deals page rule: a cut of
    at least $25 and at least 5% from today's maker price."""
    dom = site["domain"]
    price = p["price"]
    below = math.floor(min(price - 25, price * 0.95))
    if below <= 0:
        return ""
    name = short_name(p["title"], p["brand"])
    done = f"You are on the list - we will email you if {name} drops below {money(below)}."
    fields = [("_subject", f"Price alert signup - {dom} - {name}"), ("alert_site", dom),
              ("alert_product", p["title"]), ("alert_page", f"https://{dom}{path}"),
              ("price_now", money(price)), ("alert_below", money(below))]
    return (
        f'<div class="alertbox slim pricedata" id="price-alert" data-done="{esc(done)}"><h2>Get emailed if this price drops</h2>'
        f'<p>{esc(name)} is <b class="pricedata">{money(price)}</b> at the maker\'s store today. '
        f'We will send one short email if it falls below <b>{money(below)}</b>.</p>'
        + _alert_form(dom, path, fields, f"Alert me below {money(below)}")
        + f'<p class="fine">One email per drop, sent when this tracker\'s own refresh '
        f'spots it. No list rental, no spam - reply to any alert to be removed.</p></div>'
        + _ALERT_SCRIPT.replace("__FID__", FORMSUBMIT_ID))

# Brands that get a generated alternatives guide per site (wave 2). A brand is
# skipped automatically when it has no tracked models or fewer than 3 rivals.
# 24V LiTime is hand-written (litime-24v-alternatives) and listed in ALT_MANUAL.
ALT_BRANDS = {
    "48vlifepo4battery.com": ["Eco-Worthy", "LiTime", "Renogy", "SunGoldPower",
                              "Vatrer", "Redodo", "BLUETTI"],
    "12vlifepo4battery.com": ["LiTime", "Eco-Worthy", "Redodo", "Renogy",
                              "SunGoldPower", "BLUETTI"],
    "24vlifepo4battery.com": ["Redodo", "SunGoldPower", "Eco-Worthy"],
    "serverrackbatteries.com": ["Vatrer", "Eco-Worthy", "SunGoldPower", "LiTime"],
}
ALT_MANUAL = {("24vlifepo4battery.com", "LiTime"): "litime-24v-alternatives"}
CHEAPEST_SLUG = {
    "48vlifepo4battery.com": "cheapest-48v-lifepo4-battery",
    "12vlifepo4battery.com": "cheapest-12v-lifepo4-battery",
    "24vlifepo4battery.com": "cheapest-24v-lifepo4-battery",
    "serverrackbatteries.com": "cheapest-server-rack-battery",
}

# Evergreen guides offered under every product page (indexing fix,
# 2026-12-18): only slugs that exist on the site at build time are linked.
PRODUCT_GUIDES = {
    "12vlifepo4battery.com": ["12v-lifepo4-charging-guide", "12v-lifepo4-voltage-chart",
                              "battery-runtime-calculator", "12v-lifepo4-series-parallel-guide"],
    "24vlifepo4battery.com": ["charging-24v-lifepo4-battery", "24v-lifepo4-voltage-chart",
                              "how-to-choose-24v-lifepo4-battery", "what-size-inverter-for-24v-lifepo4-battery"],
    "48vlifepo4battery.com": ["how-to-charge-48v-lifepo4-battery", "48v-lifepo4-voltage-chart",
                              "48v-battery-bank-calculator", "price-per-watt-hour"],
    "serverrackbatteries.com": ["server-rack-battery-setup-guide", "inverter-compatibility",
                                "how-many-server-rack-batteries", "server-rack-battery-price-per-kwh"],
}

try:
    import content_runtime_matrix as RTM
except ImportError:
    RTM = None

RT_USABLE = 0.85  # same usable fraction as content_runtime_matrix.py


def _rt_short(h, per=None, unit=None):
    if per and unit:
        return f"{h / per:.1f} {unit}"
    if h >= 48:
        return f"{h / 24:.1f} days"
    return f"{h:.1f} hrs"


def runtime_model_table(rt, rows):
    """Runtime-matrix pages: the page's load worked on every tracked model in
    its class, from each model's own rated Wh. Real catalog capacities and
    the page's own stated method; no new figures."""
    trs = []
    for q in sorted(rows, key=lambda q: -q["wh"]):
        hrs = q["wh"] * RT_USABLE * rt["eff"] / rt["w"]
        plink = PROD_URL.get((segment(q), q["url"]))
        name = (f'<a href="{esc(plink)}">{esc(short_name(q["title"], q["brand"]))}</a>' if plink else esc(short_name(q["title"], q["brand"])))
        trs.append(f'<tr><td>{name}</td><td class="num">{q["wh"]:,.0f}Wh</td>'
                   f'<td class="num">{_rt_short(hrs, rt["per"], rt["unit"])}</td>'
                   f'<td class="num pricedata">{money(q["price"])}</td></tr>')
    unit_note = (f' {rt["unit"].capitalize()} assume {rt["per"]} hours each.' if rt["per"] else "")
    return (f'<h2>Runtime on each tracked 12V {rt["ah"]}Ah battery</h2>'
            f'<p>Rated capacity varies a little inside a class, so here is the same case '
            f'({esc(rt["label"])}, {rt["w"]}W average, {esc(rt["path"])}) worked on every '
            f'tracked model from its own listed watt-hours, multi-battery bundles included. '
            f'Largest capacity first.{unit_note}</p>'
            '<div class="tw"><table><thead><tr><th>Battery</th><th class="num">Rated energy</th>'
            f'<th class="num">Runtime</th><th class="num">Price</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>')


def _rt_cap(site, c):
    if RTM is None or site["domain"] != "12vlifepo4battery.com":
        return None
    return next((ah for ah, cs, _f in RTM.CAPS if cs == c["slug"]), None)

def capacity_runtime_html(site, c):
    """Dec 22, 2026: the folded runtime pages' tables (and, on 100Ah, the
    hand-written fridge guide) render on the 12V capacity pages."""
    ah = _rt_cap(site, c)
    if ah is None:
        return ""
    out_html = RTM.capacity_section(ah)
    if ah == 100:
        import content_guides as _CG
        fr = getattr(_CG, "FRIDGE_FOLDED", None)
        if fr:
            out_html += '<h2 id="fridge-runtime">How long a 12V 100Ah battery runs a fridge, by fridge type</h2><div class="prose">'
            for head, blocks in fr["sections"]:
                out_html += f'<h3>{esc(head)}</h3>' + "".join(blocks)
            out_html += '</div>'
    return out_html

def capacity_runtime_faqs(site, c):
    ah = _rt_cap(site, c)
    if ah is None:
        return []
    faqs = RTM.capacity_faqs(ah)
    if ah == 100:
        import content_guides as _CG
        fr = getattr(_CG, "FRIDGE_FOLDED", None)
        if fr:
            faqs += fr["faqs"][:2]
    return faqs

def product_runtime_html(p):
    """12V product pages: this model's rated Wh on the eight common loads of
    the runtime matrix (first, typical scenario of each)."""
    if RTM is None or segment(p) != "12v" or not p.get("wh"):
        return ""
    a = ah_of(p) or 0
    cap = None
    for ah, _cs, filt in RTM.CAPS:
        m = re.match(r"ah(\d+)_(\d+)", filt)
        if m and int(m.group(1)) <= a <= int(m.group(2)):
            cap = ah
    trs = []
    longest = max(p["wh"] * RT_USABLE * RTM.EFF[l["scen"][0][2]] / l["scen"][0][1] for l in RTM.LOADS)
    for load in RTM.LOADS:
        label, w, path = load["scen"][0]
        hrs = p["wh"] * RT_USABLE * RTM.EFF[path] / w
        href = RTM.cap_anchor(cap)
        trs.append(f'<tr><td>{RTM.load_cell(load["key"], f'<a href="{href}">{esc(label)}</a>', hrs / longest)}</td><td class="num">{w}W</td>'
                   f'<td class="num">{_rt_short(hrs, load["per"], load["unit"])}</td></tr>')
    return ('<h2>How long it runs common loads</h2>'
            f'<p>Worked from this model\'s rated {p["wh"]:,.0f}Wh on the site\'s one method: 85% usable, '
            'less about 10% through a DC converter or 15% through an inverter, divided by a typical '
            'average draw. Check your own equipment\'s label; each row links to the runtime table for its class.</p>'
            f'<div class="tw rt"><table><thead><tr><th>Load (typical){RTM.BAR_KEY}</th><th class="num">Average draw</th>'
            f'<th class="num">Runtime</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>')


_HEAT_WORDS = ("heated", "self-heating", "self heating", "liheat")

def _feat_n(rows, words):
    return sum(1 for p in rows if title_has(p, *words))

def gen_alt_guides(site, pool, date_str, brand_hubs):
    """One alternatives guide per ALT_BRANDS brand, written from the live pool:
    the brand's own floor/median against the site's, feature gaps counted from
    listing titles, every rival brand priced from its cheapest tracked model,
    and an honest who-should-stick list. Real catalog numbers only."""
    dom = site["domain"]
    if dom not in ALT_BRANDS:
        return []
    phrase = site["phrase"]
    ppws = [ppw(p) for p in pool]
    pool_floor, pool_med = min(ppws), statistics.median(ppws)
    heated_all = _feat_n(pool, _HEAT_WORDS)
    bt_all = _feat_n(pool, ("bluetooth",))
    counts = {b: len([p for p in pool if p["brand"] == b])
              for b in {p["brand"] for p in pool}}
    core = site["display"].replace(" Battery", "").replace(
        "Server Rack Batteries", "Rack Batteries")
    cheapest_slug = CHEAPEST_SLUG[dom]
    sib_slugs = [f"{brand_slug(b)}-alternatives" for b in ALT_BRANDS[dom]]
    out = []
    for brand in ALT_BRANDS[dom]:
        brows = sorted([p for p in pool if p["brand"] == brand], key=ppw)
        alt = sorted([p for p in pool if p["brand"] != brand], key=ppw)
        if not brows or len(alt) < 3:
            continue
        bppws = [ppw(p) for p in brows]
        bfloor, bmed = min(bppws), statistics.median(bppws)
        bcheap, acheap = brows[0], alt[0]
        heated_b, bt_b = _feat_n(brows, _HEAT_WORDS), _feat_n(brows, ("bluetooth",))
        heated_alt = _feat_n(alt, _HEAT_WORDS)
        bt_alt = _feat_n(alt, ("bluetooth",))
        # The selected row is the lowest price per Wh. A maker's explicit
        # "4 X" listing prefix identifies a bundle, so label its full price.
        bundle = re.match(r"^([2-9]|[1-9][0-9]+)\s*[x×]\s+", bcheap["title"], re.IGNORECASE)
        why = []
        if bmed > pool_med * 1.02:
            why.append(
                f"<p><b>Price.</b> {esc(brand)}'s median in this tracker is "
                f"<b>${bmed:.3f}/Wh</b> across {len(brows)} tracked models, "
                f"{(bmed / pool_med - 1) * 100:.0f}% above the {esc(phrase)} median of "
                f"${pool_med:.3f}/Wh. "
                + (
                    f"Its lowest tracked cost per watt-hour comes from a "
                    f"{bundle[1]}-battery bundle ({esc(bcheap['title'])}) at "
                    f"${bfloor:.3f}/Wh and {money(bcheap['price'])} for the full bundle"
                    if bundle else
                    f"Its cheapest model, the {esc(bcheap['title'])}, is "
                    f"${bfloor:.3f}/Wh at {money(bcheap['price'])}"
                )
                + (" (not listed as available at the last check)" if bcheap.get("available") is False else "")
                + f"; the floor everywhere else is ${ppw(acheap):.3f}/Wh.</p>")
        elif bfloor > pool_floor * 1.02:
            why.append(
                f"<p><b>Price at the bottom end.</b> {esc(brand)}'s typical model is fairly "
                f"priced (median ${bmed:.3f}/Wh against a site median of ${pool_med:.3f}/Wh), "
                + (
                    f"but its lowest tracked cost per watt-hour comes from a "
                    f"{bundle[1]}-battery bundle ({esc(bcheap['title'])}) at ${bfloor:.3f}/Wh"
                    if bundle else f"but its cheapest model is ${bfloor:.3f}/Wh"
                )
                + f" while the site floor is ${pool_floor:.3f}/Wh - "
                + f"a {(bfloor / pool_floor - 1) * 100:.0f}% premium for the same stored energy"
                + (".</p>" if bundle else " if the cheapest model is all you need.</p>"))
        if heated_b == 0 and heated_all:
            why.append(
                f"<p><b>Cold-weather charging.</b> No self-heating model appears in "
                f"{esc(brand)}'s tracked range here, and LiFePO4 cells should not be charged "
                f"below freezing unprotected. {heated_all} heated alternatives are tracked "
                f"in the table below for unheated garages and winter cabins.</p>")
        if bt_b == 0 and bt_all:
            why.append(
                f"<p><b>App monitoring.</b> None of {esc(brand)}'s {len(brows)} tracked "
                f"models lists Bluetooth monitoring; {bt_all} alternatives in the table do, "
                f"which matters when the battery lives somewhere you cannot watch a gauge.</p>")
        if len(brows) <= 2:
            why.append(
                f"<p><b>A thin range.</b> Only {len(brows)} {esc(brand)} model"
                f"{'s are' if len(brows) != 1 else ' is'} tracked in makers' own stores "
                f"right now, against {len(pool)} models overall - capacities and "
                f"formats are limited if your build needs something specific.</p>")
        if not why:
            why.append(
                f"<p>On the numbers this tracker keeps, {esc(brand)} is hard to fault: its "
                f"floor is ${bfloor:.3f}/Wh and its median ${bmed:.3f}/Wh against a site "
                f"median of ${pool_med:.3f}/Wh. The honest reasons to read this page are fit, "
                f"not price - a specific case size, a heating or monitoring feature, or "
                f"a format {esc(brand)} does not sell in this class.</p>")
        bb = []
        for ob in sorted({p["brand"] for p in alt},
                         key=lambda b: min(ppw(p) for p in alt if p["brand"] == b)):
            orows = sorted([p for p in alt if p["brand"] == ob], key=ppw)
            oc = orows[0]
            feats = []
            if _feat_n(orows, _HEAT_WORDS):
                feats.append(f"{_feat_n(orows, _HEAT_WORDS)} self-heating")
            if _feat_n(orows, ("bluetooth",)):
                feats.append(f"{_feat_n(orows, ('bluetooth',))} with Bluetooth")
            feat_txt = (" - " + ", ".join(feats)) if feats else ""
            bb.append(
                f"<p><b>{esc(ob)}</b> - {len(orows)} model"
                f"{'s' if len(orows) != 1 else ''} from <b>${ppw(oc):.3f}/Wh</b> "
                f"({esc(oc['title'])}, {money(oc['price'])}){feat_txt}.</p>")
        stick = []
        if bfloor <= pool_floor + 0.0005:
            stick.append(f"{esc(brand)} currently sets this tracker's floor at "
                         f"${bfloor:.3f}/Wh - on price per watt-hour there is "
                         f"nothing cheaper to switch to today.")
        if counts.get(brand, 0) == max(counts.values()):
            stick.append(f"It fields the widest range in the tracker ({len(brows)} "
                         f"models), so odd capacities and formats are likelier to "
                         f"exist in-brand.")
        if bmed <= pool_med:
            stick.append(f"Its median of ${bmed:.3f}/Wh sits at or below the site median "
                         f"of ${pool_med:.3f}/Wh - the typical {esc(brand)} model "
                         f"is not the expensive option here.")
        if heated_b:
            stick.append(f"You need cold-weather charging and already run its "
                         f"self-heating line ({heated_b} tracked here).")
        if bt_b:
            stick.append(f"Your monitoring is built around its app "
                         f"({bt_b} tracked model{'s list' if bt_b != 1 else ' lists'} "
                         f"Bluetooth).")
        stick.append("You value its warranty and support channel - the one thing "
                     "listing data cannot price. Check the maker's own page before "
                     "switching brands over a few cents per watt-hour.")
        stick_html = "<ul>" + "".join(f"<li>{s}</li>" for s in stick) + "</ul>"
        if bmed > pool_med * 1.02:
            value_a = (f"On price alone, no: its median of ${bmed:.3f}/Wh runs "
                       f"{(bmed / pool_med - 1) * 100:.0f}% above the site median of "
                       f"${pool_med:.3f}/Wh. The table above is ranked so the cheapest "
                       f"stored energy is at the top.")
        else:
            value_a = (f"Yes, on the numbers this tracker keeps: a median of "
                       f"${bmed:.3f}/Wh against a site median of ${pool_med:.3f}/Wh, "
                       f"and a floor of ${bfloor:.3f}/Wh. Switching only pays if a "
                       f"specific model above beats the {esc(brand)} model you were "
                       f"about to buy.")
        faqs = [
            (f"Which alternative to {brand} costs the least per watt-hour?",
             f"The {esc(acheap['title'])} from {esc(acheap['brand'])}, at "
             f"{money(acheap['price'])} - ${ppw(acheap):.3f}/Wh, the lowest $/Wh "
             f"in this tracker outside {esc(brand)}. Prices refresh several times a day."),
            (f"Is {brand} good value?", value_a),
            (f"How often do {brand} alternatives mention self-heating or Bluetooth?",
             f"Among the tracked alternatives, {heated_alt} mention self-heating and "
             f"{bt_alt} mention Bluetooth in their product titles. Among {esc(brand)}'s "
             f"own listings here, {heated_b} mention self-heating and {bt_b} mention "
             f"Bluetooth in their titles. A title can omit features a model offers."),
        ]
        slug = f"{brand_slug(brand)}-alternatives"
        brand_link = (
            f", and {esc(brand)}'s own range is on its "
            f'<a href="/brand/{brand_slug(brand)}/">{esc(brand)} brand page</a>'
            if brand in brand_hubs else ""
        )
        out.append({
            "slug": slug, "_brand": brand,
            "title": f"{brand} Alternatives: {core} From ${ppw(acheap):.3f}/Wh (2026)",
            "desc": (f"{brand} alternatives ranked live by $/Wh: {len(alt)} other "
                     f"{phrase} models from ${ppw(acheap):.3f}/Wh, with the price and "
                     f"feature gaps that push shoppers to switch - and who should "
                     f"stay. Refreshed {date_str}."),
            "h1": f"{brand} Alternatives, Ranked by $/Wh",
            "blurb": (f"Every tracked alternative to {brand} in this class, ranked by "
                      f"$/Wh from ${ppw(acheap):.3f}."),
            "lede": (f"{esc(brand)} sells {len(brows)} {esc(phrase)} models in this "
                     f"tracker, from ${bfloor:.3f}/Wh (median ${bmed:.3f}/Wh). This page "
                     f"ranks the other {len(alt)} models by the same measure - site "
                     f"floor ${pool_floor:.3f}/Wh, median ${pool_med:.3f}/Wh - so "
                     f"the real cost of staying, or switching, is one table."),
            "filter": f"altbrand:{brand}",
            "table_heading": f"Alternatives to {brand}, ranked by $/Wh",
            "sections": [
                (f"Why shoppers look beyond {brand}", why),
                ("The alternatives, brand by brand", bb),
                (f"Who should stick with {brand}", [stick_html]),
                ("The short answer",
                 [f"<p>The tracked alternative with the lowest cost per watt-hour is the "
                  f"{esc(acheap['title'])} at {money(acheap['price'])} - "
                  f"<b>${ppw(acheap):.3f}/Wh</b>. The full floor ranking lives on the "
                  f"<a href=\"/{cheapest_slug}/\">cheapest {esc(phrase)} page</a>"
                  f"{brand_link}.</p>"]),
            ],
            "faqs": faqs,
            "related": [cheapest_slug] + [s for s in sib_slugs if s != slug][:2],
            "updated": "2026-12-09",
        })
    return out


def deals_body(site, pool, fetched, date_str):
    gate, base, drops, snaps = deals_info(pool)
    if not gate:
        if snaps:
            from datetime import timedelta as _td
            first = _parse_ts(snaps[0]["ts"])
            last = _parse_ts(snaps[-1]["ts"])
            span = (last - first).total_seconds() / 86400
            status = (f"Price tracking began {first.strftime('%B %d, %Y')}. So far "
                      f"{len(snaps)} snapshot{'s' if len(snaps) != 1 else ''} "
                      f"span {span:.1f} days.")
            eta = (first + _td(days=7)).strftime("%B %d, %Y")
        else:
            status = "Price tracking has just been switched on; no snapshots exist yet."
            eta = "about a week after tracking starts"
        body = (f'<h1>{esc(site["display"])} Price Drops - Tracker warming up</h1>'
                f'<p class="lede">This page will rank the biggest price drops in the makers\' own '
                f'stores over a rolling ~7-day window, by percentage and by $/Wh. It publishes its '
                f'first edition once at least {DEALS_MIN_SPAN_DAYS} days and {DEALS_MIN_SNAPSHOTS} snapshots of price history exist - '
                f'we would rather show no drops than invent them.</p>'
                + disclosure([], fetched, date_str)
                + f'<div class="prose"><p>{esc(status)}</p>'
                f'<h2>How drops will be measured</h2>'
                f'<p>Each refresh of this tracker stores a price snapshot. A model qualifies for '
                f'this page when the same listing is available now and its price has fallen at least '
                f'5% and at least $25 against the oldest snapshot at least 6 days old. Rankings are '
                f'by percentage drop; the table will show the old and new prices and the $/Wh then '
                f'and now, with the snapshot dates. A few hand-tracked models (for example Vatrer) '
                f'have no snapshot history and will never appear here.</p>'
                f'<p>Until the first edition lands (expected around {esc(eta)} plus a few days), the '
                f'<a href="/">live price table</a> is the current picture.</p></div>')
        return body + alert_capture_html(site, pool, "/deals/"), False
    base_date = _parse_ts(base["ts"]).strftime("%B %d, %Y")
    if drops:
        trs = []
        for d in drops:
            p = d["p"]
            link = PROD_URL.get((segment(p), p["url"]))
            name = (f'<a href="{esc(link)}">{esc(short_name(p["title"], p["brand"]))}</a>' if link else esc(short_name(p["title"], p["brand"])))
            trs.append(f'<tr><td data-l="Product">{name}</td>'
                       f'<td class="num pricedata" data-l="Price then">{money(d["old"])}</td>'
                       f'<td class="num pricedata" data-l="Price now">{money(p["price"])}</td>'
                       f'<td class="num pricedata" data-l="$/Wh then">${d["old_ppw"]:.3f}</td>'
                       f'<td class="num pricedata" data-l="$/Wh now"><span class="ppw">${ppw(p):.3f}</span></td>'
                       f'<td class="num pricedata" data-l="Drop">-{d["pct"]:.0f}%</td></tr>')
        table = ('<div class="tw"><table><thead><tr><th>Product</th>'
                 '<th class="num">Price then</th><th class="num">Price now</th>'
                 '<th class="num">$/Wh then</th><th class="num">$/Wh now</th>'
                 '<th class="num">Drop</th></tr></thead>'
                 f'<tbody>{"".join(trs)}</tbody></table></div>')
    else:
        table = ('<p>No tracked model currently qualifies - no listing in this pool has fallen '
                 '5% and $25 or more against the baseline snapshot. That is a result too: '
                 'prices in this category are holding.</p>')
    content_compare.at(f'{site["domain"]}/deals/')
    body = (f'<h1>{esc(site["display"])} Price Drops - Biggest Falls in $/Wh</h1>'
            f'<p class="lede">The biggest price drops in the makers\' own stores since '
            f'{esc(base_date)}, ranked by percentage. A model qualifies at a drop of at least 5% '
            f'and $25, still listed as available. Prices refreshed {esc(date_str)}.</p>'
            + disclosure(pool, fetched, date_str)
            + '<h2>Biggest recorded drops</h2>' + table
            + content_compare.render(lambda: content_compare.on_sale(*content_compare.DEALS_SEG[site["domain"]]))
            + '<div class="prose"><h2>Method</h2>'
              '<p>Drops are measured against the oldest price snapshot at least 6 days old - the '
              'maker\'s own store price then versus now. A struck-through "was" price elsewhere on '
              'this site is the maker\'s list price, a different thing; this page only reports '
              'actual price movement we recorded. A few hand-tracked models (for example Vatrer) '
              'have no snapshot history and never appear among the recorded drops.</p></div>')
    return body + alert_capture_html(site, pool, "/deals/"), True


# ---------- build ----------
def pending_changes(new, fetched, path=None, hours=36):
    """{domain: {url: when it changed}} for this build plus recent ones."""
    try:
        old = json.loads((path or ROOT / "indexnow-changed.json").read_text()).get("changed_at", {})
    except Exception:
        old = {}
    now = _parse_ts(fetched)
    out_ = {}
    for d, urls in new.items():
        m = {u: t for u, t in old.get(d, {}).items() if 0 <= (now - _parse_ts(t)).total_seconds() < hours * 3600}
        m.update({u: fetched for u in urls})
        out_[d] = dict(sorted(m.items()))
    return out_


def build():
    data = json.loads(DATA.read_text())
    fetched = data["fetched_at"]
    dt = datetime.fromisoformat(fetched.replace("Z", "+00:00")).astimezone(timezone.utc)
    date_str = dt.strftime("%B %d, %Y")
    prods = [p for p in data["products"] if p.get("available", True) or True]
    # Merge browser-collected products from stores the fetcher cannot reach
    # (config/manual_products.json), deduped by URL, feed data wins.
    manual_path = ROOT / "config" / "manual_products.json"
    if manual_path.exists():
        seen = {p["url"] for p in prods}
        for mp in json.loads(manual_path.read_text()).get("products", []):
            if mp["url"] not in seen:
                prods.append(mp)
                seen.add(mp["url"])
    pools = {"48v": [], "12v": [], "rack": [], "24v": []}
    for p in prods:
        s = segment(p)
        if s in pools:
            pools[s].append(p)
    for k in pools:
        pools[k].sort(key=ppw)

    # Phase 2: home pools, URL-deduped with the same dict semantics as the
    # site pools below (so a product page shows the same row its tables do),
    # plus slug assignment for the enabled waves.
    home_pools = {}
    for seg, dom in HOME_DOMAIN.items():
        hp = sorted({p["url"]: p for p in pools[seg]}.values(), key=ppw)
        home_pools[seg] = hp
        if dom in PHASE2_SITES:
            for url, slug in assign_slugs(hp).items():
                SLUG_OF[(seg, url)] = slug
                PROD_URL[(seg, url)] = f"https://{dom}/product/{slug}/"

    # Display-title corrections (TITLE_FIXES): applied only now that every
    # slug is assigned, so corrected titles render everywhere (tables,
    # cards, FAQs, JSON-LD) but can never change a product page URL.
    for p in prods:
        p["title"] = fix_display_title(p["title"])

    # Some feeds give watt-hours that we divide by a round 12, 24 or 48V, which
    # turns a 230Ah battery into 245Ah. Show the size the maker prints when it
    # agrees with the watt-hours. Slugs and class filters keep the old figure.
    for p in prods:
        said = {int(x) for x in re.findall(r"\b(\d{2,3}) ?Ah\b", p["title"], re.I)}
        if len(said) == 1 and p.get("wh") and ah_of(p) and not _multipack(p):
            a = said.pop()
            if any(abs(a * v / p["wh"] - 1) <= .05 for v in (12.8, 25.6, 38.4, 51.2)):
                p["display_ah"] = a

    # Live $/Wh per voltage for the general runtime calculator, which sizes
    # 12V, 24V and 48V banks on one page. Same 100Ah-314Ah range as the
    # calculators' own tables; the 48V battery-and-inverter package is not a
    # battery-only price, so it stays out (as on the 48V site's pool).
    VOLT_PPW_CTX.clear()
    for seg in ("12v", "24v", "48v"):
        vrows = [p for p in FILTERS["ah90_330"](home_pools[seg])
                 if p.get("variant_id") != 50366824382684]
        vals = [ppw(p) for p in vrows]
        VOLT_PPW_CTX[f"ppw_{seg}_min"] = f"{min(vals):.3f}" if vals else ""
        VOLT_PPW_CTX[f"ppw_{seg}_med"] = f"{statistics.median(vals):.3f}" if vals else ""
        VOLT_PPW_CTX[f"ppw_{seg}_n"] = str(len(vals))

    cmp_pools = dict(home_pools)
    cmp_pools["36v"] = [p for p in prods if p["type"] == "bare-battery" and volts(p) and 36 <= volts(p) <= 40]
    cmp_pools["all"] = prods
    content_compare.setup(globals(), cmp_pools)

    summary = {}
    indexnow_changes = {}
    global LASTMOD_ALL
    LASTMOD_ALL = load_lastmods()
    for site in SITES:
        content_compare.at(site["domain"])
        pool = []
        for key in site["pool"]:
            pool.extend(pools[key])
        pool = sorted({p["url"]: p for p in pool}.values(), key=ppw)
        package = None
        if site["domain"] == "48vlifepo4battery.com":
            # The maker lists 314Ah for this single-pack PowerMega variant.
            # Preserve the URL and maker-listed 16kWh used for pricing.
            for p in pool:
                if p.get("variant_id") == 47059697664249 and p["brand"] == "Eco-Worthy":
                    p["display_ah"] = 314
            # Preserve the detail URL, but keep this battery-and-inverter SKU
            # out of battery-only ranks and purchase links.
            package = next((p for p in pool if p.get("variant_id") == 50366824382684), None)
            if package is not None:
                pool.remove(package)
        p2 = site["domain"] in PHASE2_SITES
        hubs = facet_hubs(site, pool) if p2 else []
        brand_hubs = {hub["key"] for hub in hubs if hub["kind"] == "brand"}
        content_compare.BRAND_PAGES[site["domain"]] = brand_hubs
        alt_guides = gen_alt_guides(site, pool, date_str, brand_hubs) if p2 else []
        dgate = deals_info(pool)[0] if p2 else False
        root = OUT / site["domain"]
        root.mkdir(parents=True, exist_ok=True)
        pre_hashes = _hash_tree(root)
        urls = ["/"]
        lastmods = {}
        ppws = [ppw(p) for p in pool]
        lede = site["lede"].format(phrase=site["phrase"].replace("batteries", "battery"), n=len(pool),
                                   minppw=f"{min(ppws):.3f}", medppw=f"{statistics.median(ppws):.3f}",
                                   date=date_str)
        best_home = home_best(pool)
        calc_url, calc_lab = CALC_LINK[site["domain"]]
        hero = (f'<div class="hero"><div class="hgrid"><div>'
                f'<h1>{esc(site["display"].replace("Batteries", "Battery"))} Prices per <span class="nb">Watt-Hour</span>, Compared Live</h1>'
                f'<p class="lede">{lede}</p>'
                f'<p class="hacts"><a class="jump" href="#all">See all {len(pool)} ranked</a>'
                f'<a href="{esc(calc_url)}">{esc(calc_lab[0].upper() + calc_lab[1:])}</a></p></div>'
                f'{hero_card(best_home, site)}</div>{spread_html(pool, sizes=True)}</div>')
        show_buy_destination = site["domain"] in {
            "12vlifepo4battery.com", "24vlifepo4battery.com", "48vlifepo4battery.com",
            "serverrackbatteries.com",
        }
        destination_note = ('<p class="muted">Amazon buttons open search results. The prices on this page are from the makers’ stores.</p>'
                            if show_buy_destination else "")
        body = (hero
                + none_to_order(pool, date_str)
                + disclosure([], fetched, date_str)
                + pool_buys(pool)
                + verdict_html(site, pool, home=True)
                + f'<h2 id="all">All {len(pool)} {esc(site["phrase"].replace("batteries", "battery"))} prices, ranked by $/Wh</h2>'
                + destination_note
                + table_html(pool, show_brand_filter=True, show_buy_destination=show_buy_destination, specs=True)
                + f'<p class="cite">Quoting these numbers? Credit {esc(site["name"])} with a link to https://{site["domain"]}/ '
                  f'and the date, {date_str}. <a href="/prices.csv" download>Download all {len(pool)} models (CSV)</a>: price, $/Wh, capacity, brand, stock, '
                  f'cold and BMS figures and the update time. Free to use with attribution to {esc(site["name"])}.</p>'
                + DATA_LINKS.get(site["domain"], "")
                + content_compare.home_links(site["domain"])
                + alert_capture_html(site, pool, "/")
                + snapshot_passage(site, pool, date_str)
                + price_record_html(pool, date_str)
                + movers_html(pool)
                + next_step_html(site, "", "", "/")
                + cluster_cards(site)
                + guide_cards(site, alt_guides)
                + facet_cards(hubs)
                + ('<p><a href="/deals/">Biggest price drops this week</a>: models down at least 5% and $25 on the baseline snapshot.</p>'
                   if dgate else "")
                + faq_html(site["faqs"]))
        (root / "index.html").write_text(page(
            site, "/", (f'{site["display"]} Prices: {len(pool)} Lithium Batteries Ranked ({dt.year})'
                        if site["domain"] in LITHIUM_TITLE else
                        f'{site["display"].replace("Batteries", "Battery")} Prices - Live from ${min(ppws):.3f}/Wh ({dt.year})'),
            f'Compare {len(pool)} {site["phrase"] if site["phrase"].endswith("s") else site["phrase"] + " models"} by price per watt-hour. Prices from the makers\' own stores, refreshed {date_str}.',
            body, extra_head=itemlist_ld(pool, site) + home_ld(site, pool, fetched)))
        (root / "prices.csv").write_text(prices_csv(pool, fetched))
        # cluster pages
        guide_owned = {g["slug"] for g in GUIDES.get(site["domain"], [])}
        for c in site["clusters"]:
            # A full guide with the same slug replaces the short cluster page
            # (2026-12-16, /inverter-compatibility/); the cluster entry stays
            # for homepage cards and sibling links.
            if c["slug"] in guide_owned:
                continue
            content_compare.at(f'{site["domain"]}/{c["slug"]}/')
            sub = FILTERS[c["filter"]](pool)
            sub = sorted(sub, key=ppw)[:30]
            if not sub:
                sub = pool[:10]
            urls.append(f'/{c["slug"]}/')
            paras = "".join(f'<p>{t}</p>' for t in c["intro"])
            sib = [o for o in site["clusters"] if o["slug"] != c["slug"]][:3]
            sib_html = "".join(f'<li><a href="/{o["slug"]}/">{esc(o["h1"])}</a><p>{esc(o["blurb"])}</p></li>' for o in sib)
            for _x in EXTRA_RELATED.get(site["domain"], {}).get(c["slug"], []):
                _g = next((x for x in GUIDES.get(site["domain"], []) if x["slug"] == _x), None)
                if _g:
                    sib_html += f'<li><a href="/{_x}/">{esc(_g["h1"])}</a><p>{esc(_g["blurb"])}</p></li>'
            same_html, same_faqs = same_size_listings(site, c, sub, pool)
            cbody = (f'<h1>{esc(c["h1"])}</h1>{none_to_order(sub, date_str)}'
                     f'<p class="lede">{esc(c["blurb"])}</p>'
                     + disclosure(sub, fetched, date_str)
                     + stats_html(sub)
                     + spread_html(sub)
                     + pool_buys(sub)
                     + verdict_html(site, sub, slug=c["slug"])
                     + f'<h2>Prices, ranked by $/Wh</h2>' + table_html(sub, show_buy_destination=show_buy_destination)
                     + content_compare.extra(site["domain"], c["slug"])
                     + capacity_spread_passage(site, c, sub, date_str)
                     + same_html
                     + price_record_html(sub, date_str)
                     + movers_html(sub, 3)
                     + f'<div class="prose">{paras}</div>'
                     + capacity_runtime_html(site, c)
                     + alert_capture_html(site, pool, f'/{c["slug"]}/', scope=(c.get("noun") or c["h1"], sub))
                     + next_step_html(site, "", "", f'/{c["slug"]}/')
                     + f'<h2>Keep comparing</h2><ul class="links"><li><a href="/">All {esc(site["phrase"])} prices</a><p>The full live table, every model ranked by $/Wh.</p></li>{sib_html}</ul>'
                     + faq_html(cluster_faqs(c, sub, site, date_str) + same_faqs + capacity_runtime_faqs(site, c)))
            d = root / c["slug"]; d.mkdir(exist_ok=True)
            (d / "index.html").write_text(page(
                site, f'/{c["slug"]}/', content_compare.CLUSTER_META.get((site["domain"], c["slug"])) or c.get("seo_title") or f'{c["h1"]} - Prices by $/Wh',
                f'{c["blurb"]} Prices from the makers\' own stores, refreshed {date_str}.', cbody))
        # guide / comparison / blog pages (content_guides.py + wave-2 generated)
        guides = list(GUIDES.get(site["domain"], [])) + alt_guides
        by_slug = {c["slug"]: c for c in site["clusters"]}
        for g in guides:
            by_slug[g["slug"]] = g
        for g in guides:
            content_compare.at(f'{site["domain"]}/{g["slug"]}/')
            rows = resolve_rows(g.get("filter"), pool)[:40]
            ctx = guide_ctx(resolve_rows(g.get("ctx_filter") or g.get("filter"), pool), pool, date_str)
            ctx.update(VOLT_PPW_CTX)
            if g.get("golf_ctx"):
                ctx.update(golf_ctx(resolve_rows("golf", pool), date_str, dt.year))
            editorial_only = g.get("editorial_only", False)
            parts = [f'<h1>{esc(g["h1"])}</h1>',
                     '' if editorial_only else none_to_order(resolve_rows(g.get("ctx_filter") or g.get("filter"), pool) or pool, date_str),
                     f'<p class="lede">{fmt(g["lede"], ctx)}</p>']
            if not editorial_only:
                parts.append(disclosure(rows, fetched, date_str))
            updated_iso = g.get("updated", "2026-11-21")
            reviewed = "" if editorial_only else (" The advice is reviewed when it changes; the prices and rankings "
                                                     "on this page refresh several times a day.")
            parts.append(f'<p class="updated">Guide last updated {_long_date(updated_iso)}.{reviewed}</p>')
            if rows and g.get("stats", True):
                parts.append(stats_html(rows))
            parts.append('<div class="prose">')
            for head, blocks in g.get("sections", []):
                parts.append(f'<h2>{esc(head)}</h2>')
                for b in blocks:
                    if g["slug"].endswith("-voltage-chart") and isinstance(b, str) and "<th>State of charge</th>" in b:
                        parts.append(voltage_curve(b))
                    parts.append(fmt(b, ctx))
            parts.append('</div>')
            if g.get("runtime") and rows:
                parts.append(runtime_model_table(g["runtime"], rows))
            if rows:
                if not editorial_only:
                    if g.get("picks", True):
                        parts.append(verdict_html(site, rows, slug=g["slug"], min_ah=g.get("pick_min_ah", 0)))
                parts.append(f'<h2>{esc(g.get("table_heading") or "Prices, ranked by $/Wh")}</h2>')
                if site["domain"] == "24vlifepo4battery.com" and g["slug"] == "eco-worthy-alternatives":
                    parts.append(SHOPPING_DISCLOSURE)
                parts.append(table_html(rows, show_buy_destination=show_buy_destination))
                parts.append(content_compare.extra(site["domain"], g["slug"]))
            if g["slug"].startswith("cheapest-") or g["slug"].endswith("-alternatives") \
                    or g["slug"] == "wholesale-48v-lifepo4-batteries":
                parts.append(alert_capture_html(site, pool, f'/{g["slug"]}/'))
            rel = [f'<li><a href="/">All {esc(site["phrase"])} prices</a><p>The full live table, every model ranked by $/Wh.</p></li>']
            _extra = EXTRA_RELATED.get(site["domain"], {}).get(g["slug"], [])
            _rel_slugs = list(dict.fromkeys(g.get("related", [])[:6] + [x for x in _extra if x != g["slug"]]))
            for slug in _rel_slugs:
                o = by_slug.get(slug)
                if o:
                    rel.append(f'<li><a href="/{slug}/">{esc(o["h1"])}</a><p>{esc(o["blurb"])}</p></li>')
            if g["slug"].startswith("cheapest-") and g.get("filter"):
                alt_links = ", ".join(
                    (f'<a href="/{o["slug"]}/">{esc(o["_brand"])} alternatives</a>'
                     if o.get("_brand") else
                     f'<a href="/{o["slug"]}/">{esc(o["h1"])}</a>')
                    for o in guides
                    if "alternatives" in o["slug"] and o["slug"] != g["slug"])
                if alt_links:
                    parts.append(f'<div class="prose"><h2>Brand-by-brand alternatives</h2>'
                                 f'<p>Already set on a brand? See what switching costs or '
                                 f'saves, brand by brand: {alt_links}.</p></div>')
            _mp, _ml = guide_money_page(site, g)
            parts.append(next_step_html(site, _mp, _ml, f'/{g["slug"]}/'))
            if not editorial_only:
                parts.append(f'<h2>Keep comparing</h2><ul class="links">{"".join(rel)}</ul>')
            parts.append(cross_site_html(site["domain"], g["slug"]))
            gfaqs = g.get("faqs") or site["faqs"][:3]
            # A question whose answer needs a price that nobody has today is left out (not on the frozen 12V site).
            parts.append(faq_html([(q, a) for q, a in ((q, fmt(a, ctx)) for q, a in gfaqs) if a or content_compare.frozen()]))
            urls.append(f'/{g["slug"]}/')
            lastmods[f'/{g["slug"]}/'] = updated_iso
            art_ld = {"@context": "https://schema.org", "@type": "Article",
                      "headline": re.sub("<[^>]+>", "", fmt(g["h1"], ctx)),
                      "dateModified": updated_iso,
                      "mainEntityOfPage": f'https://{site["domain"]}/{g["slug"]}/',
                      "image": f'https://{site["domain"]}/og.jpg',
                      "author": {"@type": "Organization", "name": "Quiet Coyote"},
                      "publisher": {"@type": "Organization", "name": "Quiet Coyote"}}
            extra = (itemlist_ld(rows, site) if rows else "") + \
                f'<script type="application/ld+json">{json.dumps(art_ld)}</script>'
            gd = root / g["slug"]; gd.mkdir(exist_ok=True)
            (gd / "index.html").write_text(page(
                site, f'/{g["slug"]}/', fmt(g["title"], {**ctx, **ctx["meta"]}), fmt(g["desc"], {**ctx, **ctx["meta"]}),
                "".join(parts), extra_head=extra, toc=True))
        # phase 2: clear the dynamic page trees so products/hubs that left
        # the catalog lose their pages on this build (spec section 2).
        if p2:
            shutil.rmtree(root / "product", ignore_errors=True)
            shutil.rmtree(root / "brand", ignore_errors=True)
        # phase 2: facet hubs
        for h in hubs:
            content_compare.at(f'{site["domain"]}/{h["slug"]}/')
            urls.append(f'/{h["slug"]}/')
            rows = h["rows"]
            ppws_h = [ppw(p) for p in rows]
            lede_h = (f'{esc(h["blurb"])} {len(rows)} models tracked - cheapest stored energy '
                      f'<b>${min(ppw(p) for p in in_stock(rows) or rows):.3f}/Wh</b>, median ${statistics.median(ppws_h):.3f}/Wh. '
                      f'Prices refreshed {date_str}.')
            sib = [o for o in hubs if o["slug"] != h["slug"]][:4]
            sib_html = "".join(f'<li><a href="/{o["slug"]}/">{esc(o["h1"])}</a><p>{esc(o["blurb"])}</p></li>' for o in sib)
            # Brand hubs link out to any vs/comparison guide whose table
            # filter names this brand (e.g. a LiTime vs Eco-Worthy page) -
            # rendered only when that guide exists, so the link can never
            # point at an unbuilt page (Phase A spec 1 link rule, 2026-11-22).
            if h["kind"] == "brand":
                for g in guides:
                    gf = g.get("filter") or ""
                    if gf.startswith("brand:"):
                        gbrands = {x.strip() for x in gf[len("brand:"):].split("@")[0].split("+")}
                        if h["key"] in gbrands and len(gbrands) >= 2:
                            sib_html += (f'<li><a href="/{g["slug"]}/">{esc(g["h1"])}</a>'
                                         f'<p>{esc(g["blurb"])}</p></li>')
                # wave 2: brand hubs link to their alternatives guide (generated
                # in-pipeline or the hand-written 24V LiTime page).
                alt_slug = next((g["slug"] for g in guides
                                 if g.get("_brand") == h["key"]), None) \
                    or ALT_MANUAL.get((site["domain"], h["key"]))
                if alt_slug and any(g["slug"] == alt_slug for g in guides):
                    ao = next(g for g in guides if g["slug"] == alt_slug)
                    sib_html += (f'<li><a href="/{alt_slug}/">{esc(ao["h1"])}</a>'
                                 f'<p>{esc(ao["blurb"])}</p></li>')
            hbody = (f'<h1>{esc(h["h1"])}</h1>{none_to_order(rows, date_str)}'
                     f'<p class="lede">{lede_h}</p>'
                     + disclosure(rows, fetched, date_str)
                     + stats_html(rows)
                     + spread_html(rows)
                     + content_compare.extra(site["domain"], h["slug"], lead=True)
                     + pool_buys(rows)
                     + verdict_html(site, rows)
                     + f'<h2>Prices, ranked by $/Wh</h2>' + table_html(rows, show_buy_destination=show_buy_destination)
                     + content_compare.extra(site["domain"], h["slug"])
                     + price_record_html(rows, date_str)
                     + f'<div class="prose">{hub_prose(site, h)}</div>'
                     + alert_capture_html(site, pool, f'/{h["slug"]}/', scope=(h.get("noun") or h["h1"], rows))
                     + next_step_html(site, "/", f'full {site["phrase"]} price table', f'/{h["slug"]}/')
                     + f'<h2>Keep comparing</h2><ul class="links"><li><a href="/">All {esc(site["phrase"])} prices</a><p>The full live table, every model ranked by $/Wh.</p></li>{sib_html}</ul>'
                     + faq_html(hub_faqs(h, rows, site, date_str)))
            hd = root
            for part in h["slug"].split("/"):
                hd = hd / part
            hd.mkdir(parents=True, exist_ok=True)
            (hd / "index.html").write_text(page(
                site, f'/{h["slug"]}/', h.get("title") or f'{h["h1"]} - Prices by $/Wh',
                f'{h["blurb"]} Prices from the makers\' own stores, refreshed {date_str}.',
                hbody, extra_head=itemlist_ld(rows, site)))
        # phase 2: product pages (home site only - one canonical page each)
        if p2:
            hp = home_pools[DOMAIN_SEG[site["domain"]]]
            comparable_hp = [p for p in hp if p is not package] if package is not None else hp
            product_titles(DOMAIN_SEG[site["domain"]], hp)
            by_slug_all = {c["slug"]: c for c in site["clusters"]}
            for g in GUIDES.get(site["domain"], []):
                by_slug_all[g["slug"]] = g
            for p in hp:
                slug = SLUG_OF.get((DOMAIN_SEG[site["domain"]], p["url"]))
                if not slug:
                    continue
                product_path = f"/product/{slug}/"
                urls.append(product_path)
                if p is package:
                    bundle_name = "LiTime 51.2V 100Ah ComFlex battery and inverter charger package"
                    description = ("This package includes a 5,120Wh battery and a 5kW inverter charger. "
                                   "The 48V 100Ah comparison ranks standalone battery offers.")
                    body = (f'<h1>{bundle_name}</h1><p class="lede">{description}</p>'
                            '<p>For a battery-only price, compare the individual units in the '
                            '<a href="/48v-100ah-lifepo4-battery/">48V 100Ah battery table</a>.</p>')
                    pd = root / "product" / slug
                    pd.mkdir(parents=True, exist_ok=True)
                    (pd / "index.html").write_text(page(site, product_path, bundle_name, description, body))
                    continue
                cc = class_context(p, comparable_hp)
                rows_c, rank, med = cc["rows"], cc["rank"], cc["median"]
                myppw = ppw(p)
                if rank == 1:
                    pos = (f"It ranks #1 of {cc['n']} in the {cc['label']} class by price per "
                           f"watt-hour - the cheapest stored energy in its class right now.")
                elif myppw <= med:
                    pos = (f"It ranks #{rank} of {cc['n']} in the {cc['label']} class by $/Wh, "
                           f"below the class median of ${med:.3f}/Wh.")
                else:
                    pos = (f"It ranks #{rank} of {cc['n']} in the {cc['label']} class by $/Wh; "
                           f"the class median is ${med:.3f}/Wh, so on price per watt-hour this "
                           f"is a premium pick in its class.")
                lede_p = (f"This {esc(cap_label(p))} LiFePO4 battery from {esc(p['brand'])} is "
                          f"listed at {money(p['price'])} in the maker's own store - "
                          f"${myppw:.3f}/Wh (${myppw*1000:,.0f}/kWh). {pos} "
                          f"Prices refreshed {date_str}.")
                pct = (myppw - med) / med * 100 if med else 0
                if rank == 1:
                    rankline = (f"<p>Cheapest in its class: this model itself. The class median is "
                                f"${med:.3f}/Wh - {abs(pct):.0f}% above this model's $/Wh.</p>")
                else:
                    cheap = cc["cheap"]
                    rankline = (f"<p>Cheapest in class: <a href=\"{esc(PROD_URL.get((segment(cheap), cheap['url']), go_url(cheap)))}\">"
                                f"{esc(short_name(cheap['title'], cheap['brand']))}</a> at ${ppw(cheap):.3f}/Wh ({money(cheap['price'])}). "
                                f"This model sits {abs(pct):.0f}% {'below' if pct < 0 else 'above'} "
                                f"the class median of ${med:.3f}/Wh.</p>")
                lo = max(0, rank - 4)
                hi = min(len(rows_c), rank + 3)
                rel = [f'<li><a href="/">All {esc(site["phrase"])} prices</a><p>The full live table, every model ranked by $/Wh.</p></li>']
                cap_slug = capacity_link(site, pool, p, by_slug_all)
                if cap_slug and cap_slug in by_slug_all:
                    o = by_slug_all[cap_slug]
                    rel.append(f'<li><a href="/{cap_slug}/">{esc(o["h1"])}</a><p>{esc(o["blurb"])}</p></li>')
                for h in hubs:
                    if any(q["url"] == p["url"] for q in h["rows"]):
                        rel.append(f'<li><a href="/{h["slug"]}/">{esc(h["h1"])}</a><p>{esc(h["blurb"])}</p></li>')
                avail_txt = ("Listed as available at the maker's store." if p.get("available", True)
                             else "Not currently listed as available at the maker's store - check the maker's page for stock.")
                note = WH_METHOD_NOTES.get(p.get("wh_method"),
                                           "Capacity from the maker's own listing.")
                store_host = re.sub(r"^https?://", "", p.get("source_store", "")).rstrip("/")
                raw_out = out(p)
                amz_href = amazon_url(p)
                on_amazon = bool(amz_href) and raw_out == amz_href
                out_href = go_url(p)
                buy_label = ("View on Amazon" if on_amazon
                             else f"View at {p['brand']}'s store")
                buy_note = ("The buy link above goes to Amazon; the price shown "
                            "is the maker's own store price." if on_amazon
                            else "The buy link above goes to the maker's product page.")
                amazon_label = "Search Amazon" if show_buy_destination else "Check price on Amazon"
                if show_buy_destination and on_amazon:
                    buy_label = amazon_label
                    buy_note = ("This link opens Amazon search results. The displayed price comes "
                                "from the maker’s store.")
                elif show_buy_destination and amz_href:
                    buy_note += " The Amazon link opens search results."
                # Related guides (3-5): the brand's alternatives guide, the
                # cheapest-in-voltage ranking, then the site's evergreen guides.
                prod_guides = []
                alt_g = next((g for g in guides if g.get("_brand") == p["brand"]), None)
                if alt_g is None and ALT_MANUAL.get((site["domain"], p["brand"])):
                    alt_g = by_slug.get(ALT_MANUAL[(site["domain"], p["brand"])])
                cands = ([alt_g["slug"]] if alt_g else []) + [CHEAPEST_SLUG.get(site["domain"])] \
                    + PRODUCT_GUIDES.get(site["domain"], [])
                for gs in cands:
                    o = by_slug.get(gs)
                    if o and gs != cap_slug and all(gs != x[0].strip("/") for x in prod_guides):
                        prod_guides.append((f"/{gs}/", re.sub(r"<[^>]+>", "", o["h1"]), o.get("blurb", "")))
                prod_guides = prod_guides[:5]
                _sale = p.get("compare_at") and p["compare_at"] > p["price"]
                content_compare.at(f'{site["domain"]}: {short_name(p["title"], p["brand"])}')
                pbody = (f'<h1>{esc(short_name(p["title"], p["brand"]))}</h1>'
                         f'<p class="lede">{lede_p}</p>'
                         + '<!--side--><div class="buybox">'
                         + f'<p class="k">Price at {esc(p["brand"])}\'s own store</p>'
                         + f'<p class="big pricedata">{money(p["price"])}</p>'
                         + f'<p class="sub"><span class="pricedata"><b>${myppw:.3f}/Wh</b>, </span>{esc(cap_label(p))}</p>'
                         + (f'<p class="sub pricedata">Maker\'s list price <span class="was">{money(p["compare_at"])}</span></p>' if _sale else "")
                         + ('' if p.get("available", True) else '<p class="sub"><span class="oos">Not listed in stock at last check</span></p>')
                         + f'<p class="ctas"><a class="buy" href="{esc(out_href)}" rel="nofollow sponsored noopener" target="_blank">{esc(buy_label)}</a>'
                         + (f' <a class="buy alt" href="{esc(go_url(p, amazon=True))}" rel="nofollow sponsored noopener" target="_blank">{amazon_label}</a>' if amz_href and not on_amazon else '')
                         + f'</p><p class="fine">{esc(buy_note)} We may earn a commission.</p></div><!--/side-->'
                         + disclosure([], fetched, date_str)
                         + product_verdict_html(site, p, cc, cap_slug, by_slug_all)
                         + content_compare.render(lambda: content_compare.same_battery_listings(site["domain"], p))
                         + '<h2>Specs and price</h2>' + spec_table(p, rank, cc, avail_txt, note, store_host)
                         + trend_html(p, site)
                         + f'<h2>Where it ranks in its class</h2>{rankline}'
                         + spread_html(rows_c, me=p, note=f'<b>The dark dot is this battery</b>, among all {cc["n"]} in the {esc(cc["label"])} class.')
                         + (buys_html([("This battery", myppw)]
                                      + ([(f'Cheapest in class<small>{esc(cc["cheap"]["brand"])}</small>', ppw(cc["cheap"]))] if rank > 1 else [])
                                      + [(f'Class median<small>of {cc["n"]} models</small>', med)]) if cc["n"] > 2 else "")
                         + mini_table(rows_c[lo:hi], p, lo)
                         + product_alert_html(site, p, f"/product/{slug}/")
                         + product_runtime_html(p)
                         + f'<h2>Keep comparing</h2><ul class="links">{"".join(rel)}</ul>'
                         + related_list(prod_guides)
                         + faq_html(product_faqs(p, cc, site, date_str))
                         + f'<div class="buybar" id="buybar"><div class="bbt"><span>{esc(short_name(p["title"], p["brand"]))}</span>'
                         + f'<b class="pricedata">{money(p["price"])}</b></div>'
                         + f'<a class="buy" href="{esc(out_href)}" rel="nofollow sponsored noopener" target="_blank">'
                         + f'{esc(("Search Amazon" if show_buy_destination else "View on Amazon") if on_amazon else ("View at maker" if show_buy_destination else "View deal"))}</a></div>')
                pd = root / "product" / slug
                pd.mkdir(parents=True, exist_ok=True)
                if (root / "brand" / brand_slug(p["brand"]) / "index.html").exists():
                    CRUMB_PARENT[(site["domain"], f"/product/{slug}/")] = f'/brand/{brand_slug(p["brand"])}/'
                (pd / "index.html").write_text(page(
                    site, f"/product/{slug}/", PROD_TITLE[(DOMAIN_SEG[site["domain"]], p["url"])] + ": Price and $/Wh",
                    f'{PROD_TITLE[(DOMAIN_SEG[site["domain"]], p["url"])]}: {money(p["price"])} at the maker\'s store, ${myppw:.3f}/Wh. #{rank} of {cc["n"]} {"batteries" if cc["label"].startswith("all") else "in the " + cc["label"] + " class"} by price per Wh. Refreshed {date_str}.',
                    pbody, extra_head=product_ld(p, site, slug)))
        # click layer: /go/ redirect pages for this site's home products.
        # Manifest-tracked cleanup: only directories this builder generated
        # are ever removed, so hand-made /go/ pages (e.g. parasite campaign
        # redirects like /go/medium-48v-cost/) are preserved.
        if p2:
            hp_go = home_pools[DOMAIN_SEG[site["domain"]]]
            go_dir = root / "go"; go_dir.mkdir(exist_ok=True)
            manifest_path = go_dir / ".generated.json"
            old_gen = set()
            if manifest_path.exists():
                try:
                    old_gen = set(json.loads(manifest_path.read_text()))
                except Exception:
                    old_gen = set()
            new_gen = set()
            for p in hp_go:
                slug = SLUG_OF.get((DOMAIN_SEG[site["domain"]], p["url"]))
                if not slug:
                    continue
                if p is package:
                    # Existing links remain usable while the exact offer is
                    # unverified. Neither entry path redirects to a merchant.
                    for gslug in (slug, slug + "-amazon"):
                        gd = go_dir / gslug
                        gd.mkdir(exist_ok=True)
                        body = ('<h1>Compare the LiTime ComFlex package</h1>'
                                f'<p><a href="/product/{esc(slug)}/">See what the package includes</a></p>')
                        (gd / "index.html").write_text(page(
                            site, f"/go/{gslug}/", "LiTime ComFlex package details",
                            "See the package contents before comparing prices.", body,
                            extra_head='<meta name="robots" content="noindex">'))
                        new_gen.add(gslug)
                    continue
                variants = [(slug, dest_url(p))]
                amz = amazon_url(p)
                if amz and amz != out(p):
                    variants.append((slug + "-amazon", dest_url(p, amazon=True)))
                for gslug, dest in variants:
                    if not dest:
                        continue
                    gd = go_dir / gslug; gd.mkdir(exist_ok=True)
                    (gd / "index.html").write_text(go_page(p, dest))
                    new_gen.add(gslug)
            for stale in old_gen - new_gen:
                shutil.rmtree(go_dir / stale, ignore_errors=True)
            manifest_path.write_text(json.dumps(sorted(new_gen)))
        # phase 2: deals page - rendered in tracking state until the
        # history gate passes; joins the sitemap only once it is live.
        if p2:
            dbody, dopen = deals_body(site, pool, fetched, date_str)
            dd = root / "deals"
            dd.mkdir(exist_ok=True)
            (dd / "index.html").write_text(page(
                site, "/deals/", f'{site["display"]} Price Drops - Biggest $/Wh Falls',
                f'The biggest recorded price drops on {site["phrase"]} models in the makers\' own stores, ranked by percentage and $/Wh.',
                dbody))
            if dopen:
                urls.append("/deals/")
        # about
        urls.append("/about/")
        adir = root / "about"; adir.mkdir(exist_ok=True)
        (adir / "index.html").write_text(page(site, "/about/", f'How We Track {site["display"].replace("Batteries", "Battery")} Prices',
                                              f'Where the {site["phrase"].replace("batteries", "battery")} prices on {site["domain"]} come from, which makers and sizes are covered, and how price per watt-hour is worked out.',
                                              about_html(site, pool, date_str)))
        # site index (indexing fix, 2026-12-18): one crawlable page that
        # links every sitemap URL in plain <a href>, linked from every
        # page's header and footer, so no page is more than two clicks deep.
        titles = PAGE_H1.get(site["domain"], {})
        cluster_paths = {f'/{c["slug"]}/' for c in site["clusters"]}
        guide_card = {f'/{g["slug"]}/': g.get("card", True) for g in guides}
        hub_paths = {f'/{h["slug"]}/' for h in hubs}
        groups = [("Price tables by need", lambda u: u in cluster_paths),
                  ("Guides and explainers", lambda u: guide_card.get(u) is True and u not in cluster_paths),
                  ("Runtime by load and battery size", lambda u: guide_card.get(u) is False),
                  ("Browse by brand, size and price", lambda u: u in hub_paths),
                  ("Product pages", lambda u: u.startswith("/product/")),
                  ("More", lambda u: True)]
        placed = set()
        sections = []
        for gname, test in groups:
            items = [u for u in urls if u != "/" and u not in placed and test(u)]
            if gname == "Product pages":
                items.sort(key=lambda u: titles.get(u, u).lower())
            placed.update(items)
            if items:
                lis = "".join(f'<li><a href="{u}">{esc(titles.get(u, u))}</a></li>' for u in items)
                sections.append(f'<h2>{esc(gname)} ({len(items)})</h2><ul class="links">{lis}</ul>')
        ibody = (f'<h1>All guides and pages on {esc(site["name"])}</h1>'
                 f'<p class="lede">Every page on this site in one list: the live <a href="/">{esc(site["phrase"])} price table</a>, '
                 f'buying guides, explainers and the {sum(1 for u in urls if u.startswith("/product/"))} product pages, '
                 f'each priced from the maker\'s own store.</p>' + "".join(sections))
        urls.append(f"/{SITE_INDEX_SLUG}/")
        idir = root / SITE_INDEX_SLUG; idir.mkdir(exist_ok=True)
        (idir / "index.html").write_text(page(
            site, f"/{SITE_INDEX_SLUG}/", f'All Guides and Pages - {site["name"]}',
            f'Index of every guide, comparison, brand hub and product page on {site["name"]}.', ibody))
        (root / "404.html").write_text(page(
            site, "/404.html", f'Page not found - {site["name"]}', "This page isn't here any more.", not_found_html(site),
            extra_head='<meta name="robots" content="noindex">'))
        # sitemap + robots. lastmod: editorial date for guides/about,
        # otherwise the last build whose normalized content changed.
        today = dt.strftime("%Y-%m-%d")
        lm_state = LASTMOD_ALL.setdefault(site["domain"], {})
        seed = previous_sitemap_lastmods(root)
        new_state = {}
        sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        # Thin and near-duplicate pages stay online but leave the sitemap
        # (rules and reasons in content_compare.py, Dec 28, 2026).
        seg_ = DOMAIN_SEG[site["domain"]]
        keepers = content_compare.product_keepers(site["domain"], [
            (f"/product/{SLUG_OF[(seg_, p['url'])]}/", p) for p in home_pools[seg_] if (seg_, p["url"]) in SLUG_OF])
        listed = [u for u in urls if not content_compare.sitemap_reason(site["domain"], u, keepers)]
        for u in listed:
            f = page_file(root, u)
            h = content_hash(f) if f.exists() else ""
            prev = lm_state.get(u)
            if prev and prev.get("hash") == h:
                lm = prev["lastmod"]
            elif prev and prev.get("v") != HASH_V:
                lm = prev["lastmod"]
            elif prev:
                lm = today
            else:
                lm = seed.get(u, today)
            new_state[u] = {"hash": h, "lastmod": lm, "v": HASH_V}
            lm = lastmods.get(u, lm)
            sm.append(f'<url><loc>https://{site["domain"]}{u}</loc><lastmod>{lm}</lastmod></url>')
        sm.append('</urlset>')
        LASTMOD_ALL[site["domain"]] = new_state
        (root / "sitemap.xml").write_text("\n".join(sm))
        # Google Search Console HTML-file verification (account-level token,
        # same file on every site; the meta-tag method in VERIFY_META is the
        # backup). Must stay in place to remain verified.
        (root / "google389f2fc75ee6ba5c.html").write_text(
            "google-site-verification: google389f2fc75ee6ba5c.html")
        _ge = ("User-agent: Google-Extended\nAllow: /\n"
               if site["domain"] in OG_DOMAINS else "")
        # /go/ holds noindex click-redirect pages (one or two per product):
        # keep every crawler off them so crawl goes to real pages. Each
        # named group repeats the rule because a crawler that matches a
        # named group ignores the * group.
        _bots = ["*", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
                 "PerplexityBot", "Bingbot"] + (["Google-Extended"] if _ge else [])
        (root / "robots.txt").write_text(
            "".join(f"User-agent: {b}\nAllow: /\nDisallow: /go/\n" for b in _bots)
            + f"Sitemap: https://{site['domain']}/sitemap.xml\n")
        # Phase D S1: llms.txt - full sitemap inventory, grouped, with the
        # $/Wh method stated once. Built from the pages rendered this run.
        if site["domain"] in OG_DOMAINS:
            _cfg = LLMS_CONFIG[site["domain"]]
            _groups = _cfg["groups"]
            _reg = {p: (t, d) for p, t, d in LLMS_REGISTRY.get(site["domain"], [])}
            _lines = [
                f"# {site['name']} ({site['domain']})",
                "",
                _cfg["entity"],
                "",
            ]
            _seen = set()
            for _gname, _paths in _groups:
                if _paths is None:
                    _prefix = "/brand/" if _gname == "Brand hubs" else "/product/"
                    _items = [(p, _reg[p]) for p in listed if p.startswith(_prefix) and p in _reg]
                else:
                    _items = [(p, _reg[p]) for p in listed if p in _paths and p in _reg]
                if not _items:
                    continue
                _lines.append(f"## {_gname}")
                for _p, (_t, _d) in _items:
                    _lines.append(f"- [{_t}](https://{site['domain']}{_p}): {_d}")
                    _seen.add(_p)
                _lines.append("")
            _missing = [p for p in listed if p not in _seen]
            if _missing:
                _lines.append("## More pages")
                for _p in _missing:
                    if _p in _reg:
                        _t, _d = _reg[_p]
                        _lines.append(f"- [{_t}](https://{site['domain']}{_p}): {_d}")
                _lines.append("")
            (root / "llms.txt").write_text("\n".join(_lines))
        (root / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY)
        # Self-hosted variable fonts (no CDN): copied from the committed
        # pipeline assets into every site root at /fonts/.
        og_src = ROOT / "pipeline" / "assets" / "og" / f'{site["domain"]}.jpg'
        if og_src.exists():
            shutil.copyfile(og_src, root / "og.jpg")
        _acc = THEMES[site["domain"]]["accs"]
        (root / "favicon.svg").write_text(favicon_svg(_acc))
        for _png in ("favicon-96.png", "apple-touch-icon.png"):
            shutil.copyfile(ASSETS / "icons" / site["domain"] / _png, root / _png)
        # Font files are versioned by name, so browsers can keep them for good.
        # www answered with a full copy of every page; send it to the apex.
        (root / "vercel.json").write_text(json.dumps({"redirects": [
            {"source": "/(.*)", "has": [{"type": "host", "value": f"www.{site['domain']}"}],
             "destination": f"https://{site['domain']}/$1", "permanent": True}], "headers": [
            {"source": "/fonts/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]}]}, indent=1) + "\n")
        _llms = root / "llms.txt"
        _line = f"- [Current prices as CSV](https://{site['domain']}/prices.csv): every tracked model with price, rated Wh, $/Wh and stock status, refreshed several times a day."
        if _llms.exists() and "/prices.csv" not in _llms.read_text():
            _llms.write_text(_llms.read_text().rstrip() + "\n\n## Data\n" + _line + "\n")
        fonts_src = ROOT / "pipeline" / "assets" / "fonts"
        if fonts_src.exists():
            fdir = root / "fonts"; fdir.mkdir(exist_ok=True)
            for old in fdir.glob("*.woff2"):
                old.unlink()
            for ff in fonts_src.glob("*.woff2"):
                shutil.copyfile(ff, fdir / ff.name)
        post_hashes = _hash_tree(root)
        indexnow_changes[site["domain"]] = [
            f"https://{site['domain']}{u}" for u in listed
            if post_hashes.get(u) != pre_hashes.get(u)]
        summary[site["domain"]] = {"pages": len(urls), "products": len(pool)}
        print(f'[build] {site["domain"]}: {len(urls)} pages, {len(listed)} in the sitemap, {len(pool)} products in pool')
    LASTMOD_PATH.write_text(json.dumps(LASTMOD_ALL, indent=0, sort_keys=True))
    # Several refreshes land between two daily submissions, and each used to
    # overwrite the last one's list. Changes now stay listed for 36 hours.
    seen_at = pending_changes(indexnow_changes, fetched)
    (ROOT / "indexnow-changed.json").write_text(json.dumps(
        {"key": INDEXNOW_KEY, "generated_at": fetched,
         "sites": {d: sorted(m) for d, m in seen_at.items()}, "changed_at": seen_at}, indent=1))
    return summary

if __name__ == "__main__":
    build()
