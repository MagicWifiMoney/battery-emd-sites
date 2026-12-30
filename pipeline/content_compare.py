"""Comparison and long-tail pages (added 2026-12-28).

Three things live here, all driven by the same live catalog as every table:

1. Table builders. Each returns HTML computed at build time from in-stock,
   single-battery listings, so a pick can never go stale or name a kit, a
   multi-pack or a sold-out battery.
2. New guide pages (GUIDES entries). Any text field may be a callable; the
   builder calls it with no arguments once the catalog is loaded.
3. EXTRA_TABLES / HUB_META: comparison tables and "best X under $Y" titles
   for pages that already exist, keyed by (domain, slug).

Ground rules: a pick always states the measurable reason it was picked. No
hands-on testing is claimed. Specs that are not in the feed were read on the
makers' own pages on the date printed next to them. Prices only ever come
from the catalog, except in the Dec 18 pages, where each one carries its date.
"""
import functools
import math
import re
import statistics
from datetime import datetime, timezone

from content_guides import GUIDES, title_year

_Y = title_year()
D12, D24, D48, RACK = ("12vlifepo4battery.com", "24vlifepo4battery.com",
                       "48vlifepo4battery.com", "serverrackbatteries.com")
H = None       # the build_sites namespace, set by setup()
POOLS = {}     # "12v" | "24v" | "36v" | "48v" | "rack" -> catalog rows
EXTRA = []     # 48V rows that only the comparison blocks know (READ_SPECS)

_BUNDLE = re.compile(r"\bkits?\b|inverter|\bcomflex battery and\b|[2-9]\s*[x×]\s*\d+\s*v|\((?:[2-9]|1\d)\s*[x×]", re.I)


def setup(ns, pools):
    global H
    H = ns
    POOLS.clear()
    POOLS.update(pools)
    EXTRA[:] = [dict(p, **READ_SPECS[p["url"].split("?")[0]]) for p in pools.get("all", ())
                if p["url"].split("?")[0] in READ_SPECS and H["segment"](p) is None]
    for url, (what, _, last) in SHIPS_LATER.items():
        if _today() > last:
            print(f"[compare] read {url} again: it was a {what} item on {LATER_READ}, and its page says \"check shipping\" until someone does")
    for slug in PAGE_PICKS:  # guide filter "picks:<slug>": the short list for one page
        ns["FILTERS"]["picks:" + slug] = lambda pool, s=slug: page_rows(s, pool)


_AT = {"page": "a page outside the page loops"}


def at(page):
    """build_sites.py says which page it is building, for the build log."""
    _AT["page"] = page


def frozen():
    """Whether this is a page of the 12V site, which stays as it is (docs/playbook-2027.md)."""
    return _AT["page"].startswith(D12)


def pool(seg):
    """The catalog rows of one voltage class, with those that only a maker's manual places in it."""
    return POOLS.get(seg, []) + (EXTRA if seg == "48v" and not frozen() else [])


def render(fn):
    """Run one computed block. A gap in the catalog (a brand sold out, a class
    with nothing left) must never stop the price refresh, so a block that
    can't be computed is left out and named in the build log with its page."""
    try:
        return fn() or ""
    except (TypeError, IndexError, KeyError, ValueError, ZeroDivisionError) as e:
        code = getattr(fn, "__code__", None)
        print(f"[compare] {_AT['page']}: skipped {getattr(fn, '__name__', fn)}"
              f"{f' (line {code.co_firstlineno})' if code else ''}: {type(e).__name__}: {e}")
        return ""


NO_STOCK = "<p>Current prices are unavailable: too little is in stock at the makers' own stores to work this out today.</p>"


def priced(fn):
    """A block that a page or section is built around. With too little in stock
    it says so, instead of leaving an empty heading, and the build log names it."""
    @functools.wraps(fn)
    def block():
        html = render(fn)
        if not html:
            print(f"[compare] {_AT['page']}: {fn.__name__} has too little in stock, so the page says so")
        return html or NO_STOCK
    return block


# ---------- picking rows ----------
def is_single(p):
    """One battery sold on its own: no multi-pack, kit or inverter bundle."""
    t = p.get("title") or ""
    return bool(p.get("wh")) and not H["_multipack"](p) and not _BUNDLE.search(t)


def _perks(p):
    """Tie-breaker: at the same price, the battery that names more features."""
    return -(len(set(H["_row_feats"](p)) - {"sale"}) + bool(re.search(r"low[- ]?temp", p["title"], re.I)))


def ah(p):
    return p.get("display_ah") or H["ah_of"](p) or 0


def rows(seg, lo=0, hi=1e9, brand=None, feats=(), cap=None, title=None):
    """In-stock single batteries of one voltage class, cheapest $/Wh first."""
    out = []
    for p in pool(seg):
        if not p.get("available", True) or not is_single(p):
            continue
        if not lo <= ah(p) <= hi or (brand and p["brand"] != brand) or (cap and p["price"] > cap):
            continue
        if any(f not in H["_row_feats"](p) for f in feats):
            continue
        if title and not re.search(title, p["title"], re.I):
            continue
        out.append(p)
    return sorted(out, key=lambda p: (H["ppw"](p), p["price"], _perks(p), p["title"]))


def cheapest(seg, *a, **k):
    r = rows(seg, *a, **k)
    return min(r, key=lambda p: (p["price"], H["ppw"](p), _perks(p), p["title"])) if r else None


def value(seg, *a, **k):
    r = rows(seg, *a, **k)
    return r[0] if r else None


def biggest(seg, *a, **k):
    r = rows(seg, *a, **k)
    return min(r, key=lambda p: (-p["wh"], p["price"], _perks(p), p["title"])) if r else None


# ---------- small HTML helpers ----------
def m(x):
    return H["money"](x)


def d0(x):
    """A price difference, to the dollar."""
    return f"${abs(x):,.0f}"


_MODEL = re.compile(r"Cubix100 Pro V3|Cubix100|EnergyRock|EnergyTrek|PowerMega|PowerMax|CoreX \d \w+|ComFlex|Starry Sea|DuoHeat|"
                    r"Reserve Mini|Core Mini|Core Series|Pro Series|Pro S1|Xtra[- ]Mini|Ultra[- ]Mini|Ultra Slim|\bSGH?\d{4,}\w*|\bB\d{4}\b|"
                    r"Group ?\d+\w*|\b8D\b|\bGC2\b|\b\d+ CCA\b|Off-Grid Home", re.I)


def label(p):
    """Short, readable name for a table cell: brand, size, model, features."""
    v = 48 if (p["wh"] / ah(p) if ah(p) else 48) > 44 else H["volts"](p) or 0
    v = {12: 12, 13: 12, 24: 24, 25: 24, 26: 24, 36: 36, 38: 36}.get(int(round(v)), 48)
    t = p["title"]
    said = {int(x) for x in re.findall(r"\b(\d{2,3}) ?Ah\b", t, re.I)}  # the maker's own name for the size
    a = said.pop() if len(said) == 1 else ah(p)
    size = f"{a:.0f}Ah" if a else f'{p["wh"] / 1000:.1f}kWh'
    seen = []
    for x in _MODEL.findall(t):
        if x.lower() not in (y.lower() for y in seen):
            seen.append(x)
    f = H["_row_feats"](p)
    tags = ([w for w, rx in (("rack", r"rack"), ("wall mount", r"wall"), ("golf cart", r"golf"), ("trolling motor", r"trolling|\bTM\b"))
             if re.search(rx, t, re.I)][:1]
            + (["Bluetooth"] if "bt" in f else []) + (["WiFi"] if re.search(r"wi.?fi", t, re.I) else []) + (["self-heating"] if "heat" in f else [])
            + (["low-temp protection"] if re.search(r"low[- ]?temp", t, re.I) and "heat" not in f else []))
    return " ".join([p["brand"], f"{v}V", size] + seen[:2]) + (", " + ", ".join(tags) if tags else "")


# A maker's feed says a battery can be ordered. It doesn't say that the battery
# ships later: only the text on the product page does. These were read there by
# hand, so each note names its date and drops out a while after the ship date.
# listing -> (what it is, when it ships, the last day we say so)
LATER_READ = "December 30"
_SGP = "https://www.sungoldpower.com/products/"
_SGP_DEC = ("preorder", "shipping around the end of December", "2027-01-14")
# Once that day is past, nobody knows any more whether it ships now. So the
# pages say "check shipping", never "in stock", until someone reads the maker's
# page again and takes the listing out of here. The build log asks for that.
SHIPS_LATER = {
    "https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery":
        ("preorder", "shipping about January 15", "2027-01-29"),
    _SGP + "48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p": _SGP_DEC,
    _SGP + "2-x-48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p": _SGP_DEC,
    _SGP + "4-x-48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p": _SGP_DEC,
    _SGP + "24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65": _SGP_DEC,
    _SGP + "2-x-24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65": _SGP_DEC,
    _SGP + "4-x-24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65": _SGP_DEC,
    "https://www.vatrerpower.com/products/vatrer-48v-51-2v-100ah-wifi-heated-server-rack-lithium-solar-battery":
        ("preorder", "shipping in mid to late December", "2027-01-14"),
    "https://www.renogy.com/products/48v-105ah-golf-cart-lithium-iron-phosphate-battery":
        ("backordered", "with no ship date", "2027-01-29"),
}


def _today():
    return datetime.now(timezone.utc).date().isoformat()


CHECK = "check shipping"

# Voltage and amp-hours for listings whose feed names neither, so that the
# catalog can't place them in a voltage class. Read in the maker's own manual
# for the SG48100M on December 30, 2026 (51.2V, 100Ah, up to 63 in parallel).
# They get no page of their own: the 48V site is on hold (docs/playbook-2027.md).
_SGM = _SGP + "5-12kwh-wall-mounted-lifepo4-lithium-battery-sg48100m-ul1973"
READ_SPECS = {
    _SGM: {"voltage": 51.2, "ah": 100.0},
    _SGP + "2-x-5-12kwh-powerwall-lifepo4-lithium-battery-sg48100m": {"voltage": 51.2, "ah": 200.0},
    _SGP + "4-x-5-12kwh-powerwall-lifepo4-lithium-battery-sg48100m": {"voltage": 51.2, "ah": 400.0},
}


def ships_later(p):
    """"preorder" or "backordered" when the maker's page said so, "check shipping" once that is too old to repeat, else "".
    The 12V site is frozen, so its pages stay as they are."""
    what, _, last = SHIPS_LATER.get(p["url"].split("?")[0], ("", "", ""))
    if frozen() or not what or not p.get("available", True):
        return ""
    return what if _today() <= last else CHECK


def later(p):
    """The same as a note to put behind the battery's name."""
    now = ships_later(p)
    if not now:
        return ""
    what, when, _ = SHIPS_LATER[p["url"].split("?")[0]]
    return f" ({what} on {LATER_READ}, {'so ask the maker when it ships' if now == CHECK else when})"


def to_order(*ps):
    """How a page may speak of these: "in stock" only when none of them ships later."""
    return "you can order" if any(p and ships_later(p) for p in ps) else "in stock"


def name(p):
    href = H["_pref"](p)
    ours = href.startswith("/") or href.split("/")[2] in SITE_SEGS
    return f'<a href="{H["esc"](href)}"{"" if ours else " rel=\"nofollow sponsored noopener\""}>{H["esc"](label(p))}</a>{later(p)}'


def pr(p):
    """Price and $/Wh, hidden with every other price when the feed goes stale."""
    return f'<span class="pricedata">{m(p["price"])} (${H["ppw"](p):.3f}/Wh)</span>'


def cell(p, none="None in stock"):
    return f'{name(p)}<br>{pr(p)}' if p else none


def table(head, body, num=(), win=None):
    """win: index of the body row a table's own verdict names (highlighted)."""
    if not body and not frozen():
        return NO_STOCK
    ths = "".join(f"<th>{h}</th>" for h in head)
    trs = "".join(("<tr class='win'>" if k == win else "<tr>") + "".join(
        f"<td class='num'>{c}</td>" if i in num else f"<td>{c}</td>" for i, c in enumerate(r)) + "</tr>"
        for k, r in enumerate(body))
    return f"<table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>"


def feats_txt(p):
    f = H["_row_feats"](p)
    return ", ".join(x for x in (("Bluetooth" if "bt" in f else ""), ("heater" if "heat" in f else "")) if x) or "Neither named"


RULE = ("<p class='muted'>Single batteries in stock at the maker's own store. Kits, multi-packs and anything marked Check stock are left out. "
        "Bluetooth and heaters count only when the listing's title names them. We haven't tested these, and nobody pays for a spot.</p>")
RULE_ORDER = RULE.replace("Single batteries in stock at the maker's own store.",
                          "Single batteries you can order at the maker's own store. One that ships later is marked, with what its page said.")
# For a block that has a maker's own packs next to the single batteries.
RULE_PACKS = RULE_ORDER.replace("Kits, multi-packs and anything marked Check stock are left out.",
                                "Kits and anything marked Check stock are left out. Only the maker's own packs, where we name them, are multi-packs.")


def rule():
    """The rule under a table. The makers' feeds don't say what ships later, so only the frozen 12V site still says "in stock"."""
    return RULE if frozen() else RULE_ORDER


# ---------- reusable tables ----------
def budget_ladder(seg, caps, what):
    """'Best <what> under $Y': the most energy each budget buys in one battery."""
    body, prev = [], None
    for c in caps:
        p = biggest(seg, cap=c)
        if not p:
            continue
        v = value(seg, cap=c)
        h_ = biggest(seg, cap=c, feats=("heat",))
        same = prev is not None and prev[0] == p["url"]
        if same and prev[1] == (h_ and h_["url"]):
            continue  # nothing changes at this budget
        body.append([f"Under {m(c)}", cell(p) + ("<br>Same pick: this extra budget buys nothing bigger" if same else ""),
                     f'{p["wh"]:,.0f}Wh', cell(h_, "None at this price"),
                     cell(v) if v["url"] != p["url"] else "Same battery"])
        prev = (p["url"], h_ and h_["url"])
    if len(body) < 2:
        return ""
    return (f"<h2>Best {what} at each budget</h2><div class='prose'>"
            "<p>The pick in each row is the battery that stores the most energy without going over the budget. "
            "That's the number that turns into hours of runtime.</p>"
            + table(["Budget", "Most energy for the money", "Stores", "Most energy with a built-in heater", "Lowest price per Wh"], body, (2,))
            + rule() + "</div>")


def brand_matrix(seg, lo, hi, label, head=None, cap=None):
    """Each brand's cheapest plain, Bluetooth and heated battery in one class."""
    brands = sorted({p["brand"] for p in rows(seg, lo, hi, cap=cap)})
    if len(brands) < 2:
        return ""
    body, none = [], "None at this price" if cap else "None named"
    for b in brands:
        a = cheapest(seg, lo, hi, brand=b, cap=cap)
        bt = cheapest(seg, lo, hi, brand=b, feats=("bt",), cap=cap)
        ht = cheapest(seg, lo, hi, brand=b, feats=("heat",), cap=cap)
        body.append((a["price"], [f"<b>{H['esc'](b)}</b>", cell(a),
                                  "Same battery" if bt and bt["url"] == a["url"] else cell(bt, none),
                                  "Same battery" if ht and ht["url"] == a["url"] else cell(ht, none)]))
    body.sort(key=lambda r: r[0])
    return (f"<h2>{head or f'{label}, brand by brand'}</h2><div class='prose'>"
            f"<p>The lowest price each maker {'has in stock' if frozen() else 'takes orders at'}, and what the same maker charges once you ask for Bluetooth or a heater.</p>"
            + table(["Brand", "Cheapest", "Cheapest with Bluetooth", "Cheapest with a heater"], [r for _, r in body])
            + rule() + "</div>")


def heater_cost(seg, label):
    """What the built-in heater adds, maker by maker, at the same capacity."""
    body = []
    keys = sorted({(p["brand"], round(ah(p))) for p in rows(seg, feats=("heat",))}, key=lambda k: (k[1], k[0]))
    for b, a in keys:
        hot = cheapest(seg, a - .5, a + .5, brand=b, feats=("heat",))
        cold = [p for p in rows(seg, a - .5, a + .5, brand=b) if "heat" not in H["_row_feats"](p)]
        if not hot or not cold:
            continue
        plain = min(cold, key=lambda p: p["price"])
        d = hot["price"] - plain["price"]
        diff = f'{d0(d)} {"more" if d > 0 else "less"}' if abs(d) >= 1 else "No difference"
        body.append([f"<b>{H['esc'](b)}</b> {a:.0f}Ah", cell(plain), cell(hot),
                     f'<span class="pricedata">{diff}</span>'])
    if not body:
        return ""
    return (f"<h2>What the heater costs on {label}</h2><div class='prose'>"
            "<p>Same maker, same capacity, with and without self-heating. The heater only earns its price if you have to "
            "<b>charge</b> below freezing. Running the battery in the cold is fine without one. The two can differ in other ways, like WiFi or "
            "UL listings, so read both pages before you pay for the heater.</p>"
            + table(["Battery", "Cheapest without a heater", "Cheapest with a heater", "Heater version costs"], body, (3,))
            + rule() + "</div>")


def on_sale(seg, what):
    """Maker markdowns next to the lowest price this tracker has recorded."""
    got = [p for p in rows(seg) if p.get("compare_at") and p["compare_at"] > p["price"] * 1.02]
    got.sort(key=lambda p: (-(1 - p["price"] / p["compare_at"]), p["price"]))
    seen, body = set(), []
    for p in got:
        k = (p["brand"], round(ah(p)), p["price"])
        if k in seen:
            continue
        seen.add(k)
        pts = H["price_series"](p["url"])
        if len(pts) >= 3:
            low = min(pts, key=lambda t: t[1])
            rec = (f'{m(low[1])}, {H["_parse_ts"](low[0]).strftime("%b %-d")}' if low[1] < p["price"] - .5
                   else "Today's price is the lowest we've recorded")
        else:
            rec = "Read by hand, no daily record"
        body.append([name(p), f'<span class="pricedata">{m(p["price"])}</span>', f'<span class="pricedata">{m(p["compare_at"])}</span>',
                     f'<span class="pricedata">{100 * (1 - p["price"] / p["compare_at"]):.0f}%</span>',
                     f'<span class="pricedata">{rec}</span>'])
        if len(body) == 15:
            break
    if len(body) < 3:
        return ""
    return (f"<h2>{what} on sale right now</h2><div class='prose'>"
            "<p>The list price is the maker's own struck-through number, and makers can leave a \"sale\" up all year. "
            "So the last column is the one to trust: the lowest price we've recorded for that same battery since late November.</p>"
            + table(["Battery", "Price now", "Maker's list price", "Off list", "Lowest we've recorded"], body, (1, 2, 3)) + "</div>")


def _hrs(h):
    return f"{h:.0f}h" if h >= 10 else f"{h:.1f}h"


# ---------- comparison tables used by the new pages ----------
def _pair(seg, a, b, jobs):
    """Same job, two brands: cheapest in-stock battery from each, and who wins."""
    body, wins = [], {a: 0, b: 0}
    for label, sg, lo, hi, fe in jobs:
        pa, pb = cheapest(sg or seg, lo, hi, brand=a, feats=fe), cheapest(sg or seg, lo, hi, brand=b, feats=fe)
        if not pa and not pb:
            continue
        if pa and pb:
            d = pa["price"] - pb["price"]
            if abs(d) < 1:
                res = "Same price"
            else:
                w = b if d > 0 else a
                wins[w] += 1
                res = f'<span class="pricedata">{w}, by {d0(d)}</span>'
        else:
            res = f"Only {a if pa else b}"
        body.append([label, cell(pa, "None in stock"), cell(pb, "None in stock"), res])
    return table(["Battery", a, b, "Cheaper today"], body), wins


_LR_JOBS = [("12V 100Ah, any version", "12v", 95, 105, ()),
            ("12V 100Ah with Bluetooth", "12v", 95, 105, ("bt",)),
            ("12V 100Ah with a heater", "12v", 95, 105, ("heat",)),
            ("12V 300Ah class", "12v", 280, 330, ()),
            ("12V 400Ah and up", "12v", 380, 480, ()),
            ("24V 50Ah", "24v", 45, 55, ()),
            ("24V 100Ah, any version", "24v", 95, 105, ()),
            ("24V 100Ah with Bluetooth", "24v", 95, 105, ("bt",)),
            ("24V 200Ah class", "24v", 190, 240, ()),
            ("48V 100Ah", "48v", 95, 105, ())]


def _lr_table():
    return _pair("12v", "LiTime", "Redodo", _LR_JOBS)[0]


def _lr_wins():
    w = _pair("12v", "LiTime", "Redodo", _LR_JOBS)[1]
    a, b = w["Redodo"], w["LiTime"]
    if a > b:
        return f"<b>Redodo is cheaper in {a} of the {a + b} match-ups below where both have stock today</b>"
    if b > a:
        return f"<b>LiTime is cheaper in {b} of the {a + b} match-ups below where both have stock today</b>"
    return "<b>the two split the sizes evenly on price today</b>"


def _uses(seg, jobs):
    body = []
    for need, why, fn in jobs:
        p = fn()
        if p:
            body.append([f"<b>{need}</b>", cell(p), why])
    return table(["What you need", "Pick today", "Why it's the pick"], body)


_BEST12 = [
    ("Most stored energy per dollar", "Lowest price per Wh of every 12V battery in stock", lambda: value("12v")),
    ("One 100Ah battery, lowest price", "Cheapest 100Ah in stock", lambda: cheapest("12v", 95, 105)),
    ("100Ah you can check on your phone", "Cheapest 100Ah that names Bluetooth", lambda: cheapest("12v", 95, 105, feats=("bt",))),
    ("Charging below freezing", "Cheapest 100Ah that names a built-in heater", lambda: cheapest("12v", 95, 105, feats=("heat",))),
    ("RV or van house battery", "Lowest price per Wh from 200Ah to 330Ah with Bluetooth", lambda: value("12v", 195, 330, feats=("bt",))),
    ("55 lb trolling motor", "Cheapest 100Ah listed for trolling motors", lambda: cheapest("12v", 95, 105, title=r"trolling")),
    ("Fish finder or small electronics", "Cheapest battery of 10Ah to 30Ah", lambda: cheapest("12v", 10, 31)),
    ("The most energy in one case", "Biggest single 12V battery in stock", lambda: biggest("12v")),
]
_BEST48 = [
    ("Most stored energy per dollar", "Lowest price per Wh of every 48V battery you can order", lambda: value("48v")),
    ("One 100Ah battery, lowest price", "Cheapest 48V 100Ah you can order", lambda: cheapest("48v", 95, 110)),
    ("100Ah you can check on your phone", "Cheapest 48V 100Ah that names Bluetooth", lambda: cheapest("48v", 95, 110, feats=("bt",))),
    ("Golf cart", "Cheapest 100Ah class listed for golf carts", lambda: cheapest("48v", 95, 110, title=r"golf")),
    ("Home battery on the wall", "Lowest price per Wh of the wall-mounted batteries", lambda: value("48v", title=r"wall")),
    ("Charging below freezing", "Cheapest 48V battery that names a built-in heater", lambda: cheapest("48v", feats=("heat",))),
    ("Smallest bill", "Lowest price of any 48V battery you can order", lambda: cheapest("48v")),
    ("The most energy in one case", "Biggest single 48V battery you can order", lambda: biggest("48v")),
]


def _brand_board(seg, lo, hi):
    """One line per brand: how many we track, and its best price per Wh."""
    body = []
    for b in sorted({p["brand"] for p in rows(seg, lo, hi)}):
        r = rows(seg, lo, hi, brand=b)
        body.append((H["ppw"](r[0]), [f"<b>{H['esc'](b)}</b>", str(len(r)), cell(r[0]),
                                      "Yes" if any("bt" in H["_row_feats"](p) for p in r) else "Not named",
                                      "Yes" if any("heat" in H["_row_feats"](p) for p in r) else "Not named"]))
    body.sort(key=lambda x: x[0])
    return table(["Brand", "In stock" if frozen() else "Listings", "Its best price per Wh", "Sells Bluetooth", "Sells a heated one"], [r for _, r in body], (1,))


_SONAR = [("Basic sonar", 10), ("Color sonar and GPS combo", 18), ("Forward-facing sonar", 25)]


def _sonar_table():
    body = []
    for a, lb, p in ((12, "3.4 lb", cheapest("12v", 11, 13)), (20, "6.0 lb", cheapest("12v", 19, 21)),
                     (30, "6.2 lb", cheapest("12v", 29, 31)), (50, "11 to 12 lb", cheapest("12v", 45, 55)),
                     (100, "about 22 lb", cheapest("12v", 95, 105))):
        if p:
            body.append([f"{a}Ah", lb] + [_hrs(p["wh"] * .85 / w) for _, w in _SONAR] + [cell(p)])
    return table(["Battery", "Weight"] + [f"{n} ({w}W)" for n, w in _SONAR] + ["Cheapest in stock"], body, (1, 2, 3, 4))


# Continuous output read on the maker's own page (Dec 28, 2026): LiTime 50Ah
# 50A; Eco-Worthy, LiTime and Redodo 100Ah 100A. Renogy lists none for its
# 50Ah Core Series, so it can't be a pick on a page about amps.
_RATED = {50: ("LiTime",), 100: ("Eco-Worthy", "LiTime", "Redodo")}


def _rated(a):
    got = [p for b in _RATED[a] for p in rows("12v", a - 2, a + 2, brand=b)]
    return min(got, key=lambda p: (p["price"], _perks(p), p["title"])) if got else None


_KAYAK_M = [("30 lb", 30), ("45 lb", 42), ("55 lb", 50)]


def thrust_12v():
    """12V motors by thrust: amps, hours and the cheapest battery that covers them."""
    p50, p100, p200 = cheapest("12v", 48, 52), cheapest("12v", 95, 105), cheapest("12v", 195, 250)
    body = []
    for n, a in _KAYAK_M:
        fit = _rated(50) if a < 50 else _rated(100)
        body.append([f"{n} thrust", f"{a}A"] + [_hrs(ah(p) * .85 / a) if p else "" for p in (p50, p100, p200)] + [cell(fit)])
    pick, note = _rated(50), ""
    if p50 and pick and p50["price"] < pick["price"] and p50["brand"] not in _RATED[50]:
        note = (f"<p>The {name(p50)} costs less, but its maker's page didn't state a nonstop amp rating when we read it on December 28, 2026. "
                "So we don't pick it for a motor. It's fine for sonar.</p>")
    return table(["Motor", "Most it draws", "50Ah at full speed", "100Ah at full speed", "200Ah at full speed", "Cheapest one rated for it"],
                 body, (1, 2, 3, 4)) + note


def _marine_by_motor():
    return ("<h2>Best 12V battery for a trolling motor, by thrust</h2><div class='prose'>"
            "<p>Match the battery to the motor's biggest draw first, then buy hours. These are the full-speed numbers, using 85% of the "
            "battery. Most people run slower than that, and slower running lasts far longer.</p>" + thrust_12v()
            + "<p>A 55 lb motor can pull 50A, which is right at the limit of a typical 50Ah battery. That's why it gets a 100Ah pick. "
            "Fishing from a kayak? The <a href=\"/kayak-fish-finder-battery/\">kayak battery guide</a> covers sonar and small motors together. "
            "Motors over 55 lb need <a href=\"https://24vlifepo4battery.com/24v-battery-for-80-lb-trolling-motor/\">24V</a> or "
            "<a href=\"https://24vlifepo4battery.com/24v-vs-36v-trolling-motor-battery/\">36V</a>.</p>"
            "<p class='muted'>A battery counts as rated for the motor only when its maker's page states the amps. Motor draws are Minn Kota's published figures as listed in Dakota Lithium's "
            "<a href=\"https://dakotalithium.com/how-to-choose-a-lithium-battery-for-trolling-motors/\" rel=\"nofollow noopener\">trolling motor battery guide</a>, "
            "read December 28, 2026.</p>" + rule() + "</div>")


def _rv_by_use():
    jobs = [("Weekends on hookups: lights, water pump, phones", 300, 95, 105),
            ("Weekends off-grid: 12V fridge, fan, lights", 1000, 195, 250),
            ("Weeks off-grid: fridge, laptops, TV, furnace fan", 2000, 280, 330),
            ("Full-time: all that plus a microwave or coffee maker", 3000, 380, 480)]
    body = []
    for label, wh, lo, hi in jobs:
        p, h_ = value("12v", lo, hi), value("12v", lo, hi, feats=("heat",))
        if p:
            body.append([label, f"{wh:,}Wh", f'{p["wh"] * .85 / wh:.1f} days', cell(p),
                         "Same battery" if h_ and h_["url"] == p["url"] else cell(h_, "None in stock")])
    return ("<h2>Best RV battery by how you camp</h2><div class='prose'>"
            "<p>Pick the row that sounds like your trips. The days column is how long the battery lasts with no charging at all, using 85% of it.</p>"
            + table(["How you camp", "Uses per day", "Lasts", "Best price per Wh in that size", "Best with a heater"], body, (1, 2))
            + "<p>The daily figures are round planning numbers, so swap in your own with the <a href=\"/battery-runtime-calculator/\">runtime calculator</a>. "
            "Get the heater only if the battery charges below freezing, like in an outside bay while you ski.</p>" + rule() + "</div>")


def _two_vs_one():
    body = []
    pairs = [("Any brand", None)] + [(b, b) for b in sorted({p["brand"] for p in rows("12v", 95, 105)})]
    for label, b in pairs:
        s, d = cheapest("12v", 95, 105, brand=b), cheapest("12v", 195, 205, brand=b)
        if not s or not d:
            continue
        two = 2 * s["price"]
        diff = d["price"] - two
        body.append([f"<b>{label}</b>", f'{name(s)} × 2<br><span class="pricedata">{m(two)} for {2 * s["wh"]:,.0f}Wh</span>',
                     f'{name(d)}<br><span class="pricedata">{m(d["price"])} for {d["wh"]:,.0f}Wh</span>',
                     f'<span class="pricedata">{"Two 100Ah" if diff > 0 else "One 200Ah"}, by {d0(diff)}</span>'])
    if not body:
        return ""
    return ("<h2>Two 100Ah batteries or one 200Ah?</h2><div class='prose'>"
            + table(["Brand", "Two 100Ah", "One 200Ah", "Cheaper today"], body)
            + "<ul><li><b>Two 100Ah:</b> each one is light enough to lift easily, and if one fails you still have the other. You'll need matching "
            "cables, and they should be the same model bought together.</li>"
            "<li><b>One 200Ah:</b> fewer cables, less space, and one battery to watch. If it shuts itself off, everything goes dark.</li></ul>"
            "<p>Wiring two? Read <a href=\"/12v-lifepo4-series-parallel-guide/\">the parallel wiring guide</a> first, and "
            "<a href=\"/how-to-fuse-parallel-lifepo4-batteries/\">fuse each battery</a>.</p>" + rule() + "</div>")


def _vs_volt():
    """24V against 36V trolling setups at today's prices."""
    a24, a12, b36s, b36b = cheapest("24v", 95, 105), cheapest("12v", 95, 105), cheapest("36v", 48, 52), cheapest("36v", 95, 105)
    body = []

    def add(label, p, n, amps, motor):
        if p:
            wh = p["wh"] * n
            body.append([label, (f"{name(p)} × {n}" if n > 1 else name(p)), f'<span class="pricedata">{m(p["price"] * n)}</span>', f"{wh:,.0f}Wh",
                         f"{_hrs(ah(p) * .85 / amps)} ({motor})"])
    add("24V, one battery", a24, 1, 56, "80 lb")
    add("24V, two 12V in series", a12, 2, 56, "80 lb")
    add("36V, one 50Ah", b36s, 1, 52, "112 lb")
    add("36V, one 100Ah", b36b, 1, 52, "112 lb")
    add("36V, three 12V in series", a12, 3, 52, "112 lb")
    tm, note = cheapest("24v", 95, 105, title=r"trolling"), ""
    if tm and a24 and tm["price"] > a24["price"]:
        note = (f"<p>The first row is the cheapest 24V 100Ah of any kind. The cheapest one its maker lists for trolling motors is the {name(tm)} "
                f'at <span class="pricedata">{m(tm["price"])}</span>. Before you save the difference, check that the cheaper one stops itself charging in the cold.</p>')
    return table(["Setup", "Cheapest to order", "Price", "Stores", "Full-speed run time"], body, (2, 3)) + note


def _golf_volt():
    body = []
    for label, lo, hi in (("50Ah to 60Ah class", 45, 65), ("100Ah class", 95, 110), ("150Ah class", 140, 170)):
        a = cheapest("36v", lo, hi, title=r"golf")
        b = cheapest("48v", lo, hi, title=r"golf")
        if a or b:
            body.append([label, cell(a, "None in stock"), cell(b, "None in stock")])
    return table(["Size", "36V", "48V"], body)


_RACK_JOBS = [("Cheapest", ()), ("Cheapest with a heater", ("heat",)), ("Cheapest with Bluetooth", ("bt",))]


def _ve_table():
    body, done = [], set()
    for label, fe in _RACK_JOBS:
        a, b = cheapest("rack", brand="Vatrer", feats=fe), cheapest("rack", brand="Eco-Worthy", feats=fe)
        pair = (a and a["url"], b and b["url"])
        if not (a or b) or pair in done:
            continue
        done.add(pair)
        if a and b:
            d = a["price"] - b["price"]
            res = f'<span class="pricedata">{"Eco-Worthy" if d > 0 else "Vatrer"}, by {d0(d)}</span>' if abs(d) >= 1 else "Same price"
        else:
            res = "Only one sells it"
        body.append([label, cell(a, "None named"), cell(b, "None named"), res])
    return table(["Rack battery", "Vatrer", "Eco-Worthy", "Cheaper today"], body)


def _wall_rack():
    pool = POOLS.get("all", [])
    single = [p for p in pool if p.get("available", True) and is_single(p) and p.get("price")]
    racks = [p for p in single if H["segment"](p) == "rack"]
    done = set()
    walls = [p for p in single if re.search(r"wall", p["title"], re.I) and p["wh"] >= 4500]
    body = []
    for label, r, w in (("Cheapest of any brand, 5kWh", racks, [p for p in walls if p["wh"] < 7000]),
                        ("SunGoldPower, 5kWh", [p for p in racks if p["brand"] == "SunGoldPower" and p["wh"] < 7000],
                         [p for p in walls if p["brand"] == "SunGoldPower" and p["wh"] < 7000]),
                        ("Cheapest per Wh, any size", racks, walls)):
        if not r or not w:
            continue
        key = H["ppw"] if "per Wh" in label else (lambda p: p["price"])
        a, b = min(r, key=key), min(w, key=key)
        if (a["url"], b["url"]) not in done:
            done.add((a["url"], b["url"]))
            body.append([label, cell(a), cell(b)])
    return table(["Compared like for like", "Server rack", "Wall mount"], body)


# ---------- three pages drafted Dec 18, 2026 (PR #49) ----------
# AI-answer pages (2026-12-18). One page per site, each answering the buyer
# question an AI search visibility pass (Dec 18, 2026) found the site had no
# page for. Every spec, warranty and checked price below was read from the
# maker's own page (or the motor maker's spec sheet) on December 18, 2026 and
# is labeled as dated context; live prices only come through placeholders.
# No brand placeholders, so a brand leaving the catalog can't leave a block
# unformatted. No hands-on testing is claimed; third-party test findings are
# attributed and dated.
_BB_SRC = ("<p class='note'>Sources, checked December 29, 2026: Battle Born Batteries, "
           "<a href=\"https://battlebornbatteries.com/products/100ah-12v-lifepo4-deep-cycle-battery\" rel=\"nofollow noopener\">100Ah 12V LiFePO4 Deep Cycle Battery</a> "
           "(sale price $799.00, regular $949.00; 10-year warranty; 31 lb; 12.76 × 6.86 × 8.95 in; ETL listed to UL 2054 and UL 62133-2, UN 38.3, cells UL recognized to UL 1642) and its "
           "<a href=\"https://battlebornbatteries.com/cdn/shop/files/BB10012_Data_Sheet.pdf\" rel=\"nofollow noopener\">BB10012 data sheet</a> "
           "(100A continuous; cold charging protection; charge temperature 25°F to 135°F; cylindrical cells); "
           "LiTime, <a href=\"https://www.litime.com/products/litime-12v-100ah-lithium-lifepo4-battery\" rel=\"nofollow noopener\">12V 100Ah LiFePO4 Lithium Deep Cycle Battery</a> "
           "($335.99; 5 years; 100A; 24.25 lb; 13 × 6.77 × 8.43 in; no low-temperature protection, charge above 32°F; FCC, CE, RoHS, UN38.3); "
           "SOK, <a href=\"https://sokbattery.com/sk12v100h-12v-100ah-self-heating-lifepo4-battery.html\" rel=\"nofollow noopener\">SK12V100H</a> "
           "($369.00; 7-year limited warranty; 100A; about 30 lb; built-in heater; serviceable BMS and cells; cells certified to UL 1973, not the complete battery) and "
           "<a href=\"https://sokbattery.com/sk12v100pc-sok-12v100ah-lifepo4-battery-bluetooth-clear-sealed-box.html\" rel=\"nofollow noopener\">SK12V100PC</a> "
           "($319.00; 3 years; 100A; 24.7 lb; 10.24 × 6.69 × 8.27 in; IP65; same UL 1973 cells); "
           "Redodo, <a href=\"https://www.redodopower.com/products/12v-100ah-lithium-battery\" rel=\"nofollow noopener\">12V 100Ah LiFePO4 Lithium Battery</a> "
           "($242.99; 5 years; 100A; 22.05 lb; 13 × 6.77 × 8.43 in; no low-temperature protection; CE, FCC, RoHS, UN38.3; prismatic cells). "
           "Mortons on the Move, <a href=\"https://www.mortonsonthemove.com/quality-vs-budget-battery-testing/\" rel=\"nofollow noopener\">Quality vs Budget Battery Testing</a> "
           "(published July 13, 2024, updated May 23, 2025; includes a Battle Born discount code).</p>")

GUIDES[D12] += [
    {
        "slug": "is-battle-born-worth-it",
        "updated": "2026-12-29",
        "title": "Is Battle Born Worth It? Battle Born vs LiTime vs SOK vs Redodo (2026)",
        "desc": "Battle Born vs LiTime, SOK and Redodo 12V 100Ah: price per watt-hour, warranty, low-temperature charging, certifications and what independent testing found. Makers' pages checked December 29, 2026.",
        "h1": "Is Battle Born Worth It? Battle Born vs LiTime vs SOK vs Redodo",
        "blurb": "The four 12V 100Ah batteries people compare most: price, warranty, cold-charging protection and listings side by side.",
        "lede": "Battle Born is worth it if you'll use what the extra money buys: a 10-year warranty, assembly in Reno, Nevada, built-in cold-charging protection and UL safety listings for the whole pack. If you won't, LiTime, SOK and Redodo store the same 1,280Wh for roughly a third to a half of the price. On December 29, 2026 the Battle Born 100Ah was $799 on its maker's site, against $242.99 to $369 for the LiTime, SOK and Redodo 100Ah models we checked, so one Battle Born cost about the same as two or three of them. The live table below ranks the {n} LiTime and Redodo 100Ah-class listings we track, from ${minppw}/Wh in stock.",
        "filter": "brand:LiTime+Redodo@ah90_115",
        "table_heading": "LiTime and Redodo 12V 100Ah-class batteries, live from the makers' stores, ranked by $/Wh",
        "sections": [
            ("The four batteries side by side", [
                "<table><thead><tr><th></th><th>Battle Born BB10012</th><th>LiTime 12V 100Ah</th><th>SOK SK12V100H</th><th>SOK SK12V100PC</th><th>Redodo 12V 100Ah</th></tr></thead><tbody>"
                "<tr><td>Price checked</td><td class='num'>$799 (reg. $949)</td><td class='num'>$335.99</td><td class='num'>$369 (reg. $630)</td><td class='num'>$319</td><td class='num'>$242.99 (reg. $329.99)</td></tr>"
                "<tr><td>$/Wh at that price</td><td class='num'>$0.624</td><td class='num'>$0.262</td><td class='num'>$0.288</td><td class='num'>$0.249</td><td class='num'>$0.190</td></tr>"
                "<tr><td>Warranty</td><td>10 years</td><td>5 years</td><td>7-year limited</td><td>3 years</td><td>5 years</td></tr>"
                "<tr><td>Price per warranty year</td><td class='num'>$80</td><td class='num'>$67</td><td class='num'>$53</td><td class='num'>$106</td><td class='num'>$49</td></tr>"
                "<tr><td>Continuous discharge</td><td class='num'>100A</td><td class='num'>100A</td><td class='num'>100A</td><td class='num'>100A</td><td class='num'>100A</td></tr>"
                "<tr><td>Cold-charging protection</td><td>Yes, low-temp cutoff (charges 25°F to 135°F)</td><td>No; charge above 32°F only</td><td>Built-in heater and low-temp protection</td><td>Not stated</td><td>No; charge above 32°F only</td></tr>"
                "<tr><td>Safety listings the maker names</td><td>Pack ETL listed to UL 2054 and UL 62133-2; UN 38.3; cells UL 1642</td><td>FCC, CE, RoHS, UN38.3</td><td>Cells certified to UL 1973, not the complete battery</td><td>Cells certified to UL 1973, not the complete battery</td><td>CE, FCC, RoHS, UN38.3</td></tr>"
                "<tr><td>Weight</td><td class='num'>31 lb</td><td class='num'>24.25 lb</td><td class='num'>~30 lb</td><td class='num'>24.7 lb</td><td class='num'>22.05 lb</td></tr>"
                "<tr><td>Case (L × W × H, in)</td><td class='num'>12.76 × 6.86 × 8.95</td><td class='num'>13 × 6.77 × 8.43</td><td>Not listed</td><td class='num'>10.24 × 6.69 × 8.27</td><td class='num'>13 × 6.77 × 8.43</td></tr>"
                "</tbody></table>",
                "<p>Every battery here is 12.8V 100Ah LiFePO4 with a 100A continuous rating, so they do the same job on paper. The differences are in the rows below capacity: who stands behind it for how long, whether it protects itself when you charge it in the cold, and what independent safety listing the pack carries. Prices are the makers' own on December 29, 2026, and sales move them often; the LiTime and Redodo rows refresh live in the table at the bottom of this page.</p>",
            ]),
            ("What independent testing found", [
                "<p>We don't test batteries ourselves. The most-cited head-to-head is Mortons on the Move's teardown and bench test of Battle Born, Dakota Lithium, Renogy, LION Energy and LiTime batteries, published in July 2024 and updated in May 2025. The article includes a Battle Born discount code, so weigh it with that in mind. What it reported:</p>",
                "<ul><li>All the batteries delivered close to their rated capacity in a 1C discharge test.</li>"
                "<li>Battle Born was the only one with UL 62133-2 and UL 2054 certifications, and it shut down safely in the temperature, overcurrent and short-circuit tests.</li>"
                "<li>The LiTime battery they tested had poor cell matching, failed their overcurrent test, smoked in the short-circuit test, and was the only one without a cold-temperature disconnect.</li></ul>",
                "<p>Two cautions before you read too much into it. It tested one sample of each brand, and it doesn't name the LiTime model, so it describes that unit rather than every battery LiTime sells today. SOK and Redodo weren't in it. Our own guide to <a href=\"/are-cheap-lifepo4-batteries-safe/\">whether cheap LiFePO4 batteries are safe</a> collects other teardowns and a 7-point check you can run on any listing.</p>",
            ]),
            ("When Battle Born is worth it", [
                "<ul><li><b>You charge below freezing.</b> Battle Born's BMS blocks charging in the cold, and its data sheet allows charging from 25°F. The basic LiTime and Redodo 100Ah models have no low-temperature protection at all, so they must only be charged above 32°F. SOK's SK12V100H gets there differently, with a built-in heater. See <a href=\"/lifepo4-cold-weather-charging/\">cold weather charging</a> for why this matters.</li>"
                "<li><b>The install needs a listed pack.</b> If an RV maker, boat builder or insurer asks for a UL-listed battery, Battle Born names pack-level listings (UL 2054, UL 62133-2) on its product page. The others name cell-level or general marks.</li>"
                "<li><b>You'll use a decade of warranty support.</b> Ten years is the longest here. Per warranty year it isn't the most expensive, either: about $80 a year against $49 to $106 for the others.</li>"
                "<li><b>You're adding to a Battle Born bank.</b> Don't parallel different brands or models.</li></ul>",
            ]),
            ("When it isn't", [
                "<p>If the battery lives somewhere that stays above freezing when it charges, you don't need a UL pack listing, and you'd rather spend the difference on more capacity, the cheaper brands win on stored energy per dollar. At the prices above, the $799 for one Battle Born buys two Redodo 100Ah batteries with money left over, or two SOK SK12V100PC packs. Of the three, SOK's heated model is the closest match to Battle Born's cold-weather protection and has the longest warranty after it, at 7 years.</p>",
                "<p>For the rest of the market, the <a href=\"/battle-born-alternatives/\">Battle Born alternatives</a> page ranks every 12V model we track by $/Wh, and the <a href=\"/12v-100ah-lifepo4-battery/\">12V 100Ah page</a> prices the whole 100Ah class live.</p>",
                _BB_SRC,
            ]),
        ],
        "faqs": [
            ("Is Battle Born worth the money?",
             "It is if you'll use its 10-year warranty, its cold-charging protection and its UL 2054 and UL 62133-2 pack listings. If your battery charges above freezing and you don't need a listed pack, LiTime, SOK and Redodo 100Ah batteries store the same 1,280Wh for about a third to a half of the price, based on the makers' prices on December 29, 2026."),
            ("What is the difference between Battle Born and LiTime?",
             "Both are 12V 100Ah LiFePO4 with a 100A continuous rating. Battle Born has a 10-year warranty, a low-temperature charging cutoff and UL pack listings; the basic LiTime 100Ah has a 5-year warranty, no low-temperature protection and lists FCC, CE, RoHS and UN38.3. LiTime cost $335.99 against Battle Born's $799 on December 29, 2026."),
            ("Is SOK as good as Battle Born?",
             "On paper they're closer than the price suggests: SOK's SK12V100H has a 100A rating, a built-in heater for cold charging, a 7-year limited warranty and a serviceable case, and it was $369 on December 29, 2026. Battle Born still has the longer warranty and names pack-level UL listings."),
            ("What is the cheapest of the four?",
             "Redodo's 12V 100Ah was the cheapest we checked, at $242.99 ($0.190/Wh). The live table on this page ranks the LiTime and Redodo 100Ah-class listings we track: the best price per watt-hour in stock today is the {cheap_title} at {cheap_price}."),
        ],
        "related": ["battle-born-alternatives", "are-cheap-lifepo4-batteries-safe", "12v-100ah-lifepo4-battery"],
    },
]

_TM80_SRC = ("<p class='note'>Sources, checked December 29, 2026: Minn Kota, "
             "<a href=\"https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/44251283735703-Fuse-Size-Current-Draw-and-Power-Cable-Extension-Requirements\" rel=\"nofollow noopener\">fuse size, current draw and cable extension table</a> "
             "(80 lb: 56A maximum draw, 60A breaker at 24V; 70 lb: 42A; QUEST 24V: 60A; maximum draw occurs only intermittently and is not a continuous load rating; 80 lb cable gauges by length) and "
             "<a href=\"https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/6470890831895\" rel=\"nofollow noopener\">Trolling Motor Power Considerations</a> "
             "(lithium continuous discharge must cover the motor's maximum draw; 110Ah per battery for 6-8 hours; brushed motors at speed 8.5 or lower on lithium); "
             "MotorGuide, <a href=\"https://www.motorguide.com/content/dam/motorguide/owners-resources/sell-sheets/MG_SellSheet_Xi5Freshwater_1-9-23.pdf\" rel=\"nofollow noopener\">Xi5 freshwater sell sheet</a> "
             "(Xi5-80: 56A maximum draw at 24V); battery ratings from each maker's product page: "
             "<a href=\"https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery\" rel=\"nofollow noopener\">LiTime 24V 50Ah TM</a>, "
             "<a href=\"https://www.litime.com/products/24v-60ah-trolling-motor-battery-with-bluetooth\" rel=\"nofollow noopener\">LiTime 24V 60Ah</a>, "
             "<a href=\"https://www.litime.com/products/litime-24v-100ah-lifepo4-rv-marine-battery-with-bluetooth\" rel=\"nofollow noopener\">LiTime 24V 100Ah Bluetooth</a>, "
             "<a href=\"https://www.litime.com/products/24v-100ah-group-31-marine-lithium-battery\" rel=\"nofollow noopener\">LiTime 24V 100Ah Group 31</a>, "
             "<a href=\"https://www.redodopower.com/products/redodo-24v-50ah-trolling-motor-battery-with-bluetooth\" rel=\"nofollow noopener\">Redodo 24V 50Ah</a>, "
             "<a href=\"https://www.redodopower.com/products/24v-100ah-lifepo4-battery\" rel=\"nofollow noopener\">Redodo 24V 100Ah</a>, "
             "<a href=\"https://www.redodopower.com/products/redodo-24v-100ah-group-31-bluetooth-lithium-battery\" rel=\"nofollow noopener\">Redodo 24V 100Ah Group 31</a> and "
             "<a href=\"https://www.eco-worthy.com/products/eco-worthy-24v-100ah-bluetooth-lithium-battery-with-soc-led-display-built-in-bms-with-low-temperature-protection\" rel=\"nofollow noopener\">Eco-Worthy 24V 100Ah</a>. "
             "LiTime's own <a href=\"https://www.litime.com/blogs/buying-guides/best-trolling-motor-battery-for-80-lb-thrust\" rel=\"nofollow noopener\">80 lb thrust buying guide</a> (November 4, 2026) cites the same 56A figure. "
             "Where a maker's page gives two different figures, the table uses its spec table.</p>")

GUIDES[D24] += [
    {
        "slug": "24v-battery-for-80-lb-trolling-motor",
        "updated": "2026-12-29",
        "title": "24V Battery for an 80 lb Thrust Trolling Motor: BMS Amps vs Motor Draw",
        "desc": "Which 24V lithium battery can run an 80 lb thrust trolling motor: Minn Kota and MotorGuide's 56A maximum draw against each battery's continuous discharge rating, with runtimes and live $/Wh prices.",
        "h1": "Which 24V Battery Can Run an 80 lb Thrust Trolling Motor?",
        "blurb": "The motor makers' 56A draw figure against each battery's continuous rating, then runtime and $/Wh.",
        "lede": "An 80 lb thrust 24V trolling motor draws up to <b>56A</b>, according to both Minn Kota and MotorGuide, so the battery's continuous discharge rating needs to be at least 56A. The 24V 50Ah packs we checked fall short: they are rated 50A continuous, or 60A for 30 minutes, even though their makers list them for motors up to 100 lb. A 60Ah pack rated 60A clears it by 4A, and the 24V 100Ah packs, rated 100A, clear it easily and run about twice as long. The live table below ranks the trolling and marine listings we track ({n} today) by price per watt-hour, from ${minppw}/Wh in stock.",
        "filter": "marine", "pick_min_ah": 60,
        "table_heading": "24V trolling motor and marine batteries, live from the makers' stores, ranked by $/Wh",
        "sections": [
            ("The motor side: 56A at full throttle", [
                "<table><thead><tr><th>Motor (24V)</th><th>Maximum draw</th><th>Breaker the maker specifies</th></tr></thead><tbody>"
                "<tr><td>Minn Kota 80 lb thrust</td><td class='num'>56A</td><td>60A</td></tr>"
                "<tr><td>MotorGuide Xi5-80</td><td class='num'>56A</td><td>Not on the sell sheet</td></tr>"
                "<tr><td>Minn Kota 70 lb thrust (for comparison)</td><td class='num'>42A</td><td>50A</td></tr>"
                "</tbody></table>",
                "<p>Minn Kota says its maximum draw figures \"only occur intermittently\" and aren't continuous loads, but it also says a lithium battery's continuous discharge rating should cover the motor's maximum draw. If it doesn't, Minn Kota warns the motor can run for a short time and then shut off. That's the BMS protecting the battery, and it tends to happen exactly when you need full power: in wind, against current, or holding a spot.</p>",
            ]),
            ("The battery side: continuous ratings checked", [
                "<table><thead><tr><th>24V battery</th><th>Continuous discharge</th><th>vs 56A</th><th>Case and weight</th><th>Low-temp charge protection</th></tr></thead><tbody>"
                "<tr><td>LiTime 24V 50Ah TM (Group 24)</td><td class='num'>50A (60A for 30 min)</td><td>6A short</td><td>Group 24, 21.15 lb</td><td>Yes</td></tr>"
                "<tr><td>Redodo 24V 50Ah (Group 24)</td><td class='num'>50A (60A for 30 min)</td><td>6A short</td><td>Group 24, 21.14 lb</td><td>Yes</td></tr>"
                "<tr><td>LiTime 24V 60Ah (Group 24)</td><td class='num'>60A</td><td>4A spare</td><td>Group 24, 26.9 lb</td><td>Yes</td></tr>"
                "<tr><td>LiTime 24V 100Ah Group 31</td><td class='num'>100A</td><td>44A spare</td><td>13.11 × 6.93 × 9.45 in, 44.09 lb</td><td>Yes</td></tr>"
                "<tr><td>Redodo 24V 100Ah Group 31</td><td class='num'>100A</td><td>44A spare</td><td>13.11 × 6.93 × 9.45 in, 44.09 lb</td><td>Yes</td></tr>"
                "<tr><td>LiTime 24V 100Ah Bluetooth</td><td class='num'>100A</td><td>44A spare</td><td>20.94 × 8.15 × 8.5 in, 43.67 lb</td><td>Yes</td></tr>"
                "<tr><td>Redodo 24V 100Ah</td><td class='num'>100A</td><td>44A spare</td><td>20.95 × 8.15 × 8.5 in, 45.58 lb</td><td>Not listed</td></tr>"
                "<tr><td>Eco-Worthy 24V 100Ah Bluetooth</td><td class='num'>100A</td><td>44A spare</td><td>16.3 × 8.46 × 10.24 in, 44.1 lb</td><td>Yes, below 19°F (-7°C)</td></tr>"
                "</tbody></table>",
                "<p>The 50Ah packs are the trap. Both makers list them for 70-100 lb motors, and both rate them at 50A continuous, with 60A for up to 30 minutes. On an 80 lb motor at full throttle the continuous rating is 6A short of Minn Kota's figure, so a short burst is covered but a long run at full power can end in a cut-out. The 60Ah pack meets the number with little margin, which is fine for most fishing but leaves nothing for a motor that draws a little over its rating. LiTime's own 80 lb buying guide quotes the same 56A figure and recommends its 60Ah and 100Ah packs, but doesn't put the two numbers side by side; this table does.</p>",
            ]),
            ("How long each size runs an 80 lb motor", [
                "<p>Same method as our <a href=\"/24v-trolling-motor-battery-runtime-calculator/\">24V trolling motor runtime calculator</a>: hours = amp-hours × 0.85 ÷ average amps. The 30% and 50% throttle lines are planning assumptions, not maker data.</p>",
                "<table><thead><tr><th>Use</th><th>Average draw</th><th>24V 50Ah</th><th>24V 60Ah</th><th>24V 100Ah</th></tr></thead><tbody>"
                "<tr><td>Slow trolling (about 30%)</td><td class='num'>~16.8A</td><td class='num'>~2.5 hrs</td><td class='num'>~3.0 hrs</td><td class='num'>~5.1 hrs</td></tr>"
                "<tr><td>Mixed (about 50%)</td><td class='num'>~28A</td><td class='num'>~1.5 hrs</td><td class='num'>~1.8 hrs</td><td class='num'>~3.0 hrs</td></tr>"
                "<tr><td>Wide open</td><td class='num'>56A</td><td class='num'>~0.8 hr</td><td class='num'>~0.9 hr</td><td class='num'>~1.5 hrs</td></tr>"
                "</tbody></table>",
                "<p>An 8-hour day of slow trolling works out to about 158Ah (16.8A × 8 ÷ 0.85), so even a 24V 100Ah pack is a long morning, not a full tournament day. For that, look at the <a href=\"/24v-200ah-lifepo4-battery/\">24V 200Ah class</a> or two 100Ah packs in parallel.</p>",
            ]),
            ("Before you buy", [
                "<ul><li><b>Brushed motors on lithium.</b> Minn Kota advises running brushed motors at speed 8.5 (85%) or lower on lithium, because LiFePO4 holds a higher voltage than the lead-acid those motors were designed for.</li>"
                "<li><b>Cable and breaker.</b> Minn Kota specifies a 60A breaker for its 80 lb motor and cable gauges by extension length: 8 AWG at 5 ft, 6 AWG at 10-15 ft, 4 AWG at 20 ft and 2 AWG at 25 ft.</li>"
                "<li><b>Case size.</b> The 100Ah packs come in two shapes: about 13 × 7 inches (Group 31 style) or about 21 × 8 inches. Measure the compartment. LiTime notes its Group 31-style 100Ah is not a standard BCI Group 31 battery and may not fit enclosed boxes.</li>"
                "<li><b>Charging.</b> You'll need a 24V lithium profile on the charger; the <a href=\"/charging-24v-lifepo4-battery/\">24V charging guide</a> has the voltages, and <a href=\"/series-vs-native-24v/\">series vs native 24V</a> covers running two 12V batteries instead.</li></ul>",
                _TM80_SRC,
            ]),
        ],
        "faqs": [
            ("How many amps does an 80 lb thrust trolling motor draw?",
             "Up to 56A at 24V, according to Minn Kota's current draw table and MotorGuide's Xi5-80 spec sheet. Minn Kota specifies a 60A breaker. Average draw while trolling is much lower and depends on speed, wind, current and boat weight."),
            ("Can a 24V 50Ah lithium battery run an 80 lb trolling motor?",
             "Not for long at full throttle. The 24V 50Ah packs we checked are rated 50A continuous, below the 56A maximum draw, and 60A for up to 30 minutes. They'll run the motor at lower speeds for about 2.5 hours of slow trolling, but a 60A or 100A rated pack is the safer match."),
            ("Is a 24V 60Ah battery enough for an 80 lb trolling motor?",
             "LiTime's 24V 60Ah is rated 60A continuous, which covers the 56A maximum draw with 4A to spare. It runs about 3 hours of slow trolling or under 1 hour wide open. A 100Ah pack gives about 5 hours of slow trolling."),
            ("What size battery do I need for a full day with an 80 lb motor?",
             "About 158Ah for 8 hours of slow trolling at roughly 16.8A, using 85% of the rated capacity. That's a 24V 200Ah-class battery or two 24V 100Ah packs in parallel. The best price per watt-hour among the trolling and marine listings you can order today is the {cheap_title} at {cheap_price}."),
        ],
        "related": ["24v-trolling-motor-battery-runtime-calculator", "trolling-motor-batteries", "24v-200ah-lifepo4-battery"],
    },
]

_RACK4_SRC = ("<p class='note'>Sources, checked December 29, 2026: EG4 Electronics, "
              "<a href=\"https://eg4electronics.com/categories/batteries/lifepower4-48v-v2/\" rel=\"nofollow noopener\">LifePower4 48V v2</a> "
              "(UL 1973, UL 9540A; its summary still says UL 9540 pending, but the page links a UL 9540 certificate for the module with the EG4 18kPV; 10-year warranty; 100A BMS; CAN and RS485; 64 in parallel; 6.1 × 19 × 17.4 in; 99.6 lb; no price listed) and "
              "<a href=\"https://eg4electronics.com/categories/batteries/eg4-ll-s-48v-100ah-lithium-iron-phosphate-battery/\" rel=\"nofollow noopener\">LL-S 48V 100Ah</a> "
              "(UL 1973, UL 9540A, and a UL 9540 certificate with the EG4 18kPV; same size and weight; no price listed), with the LL-S user manual (read December 18, 2026: 100A maximum continuous, 50A recommended; UL1973, UL9540A); "
              "Signature Solar's <a href=\"https://signaturesolar.com/eg4-lifepower4-v2-lithium-battery-48v-100ah-server-rack-battery-ul1973-ul9540a-10-year-warranty\" rel=\"nofollow noopener\">LifePower4 V2</a> and "
              "<a href=\"https://signaturesolar.com/eg4-ll-s-lithium-battery-48v-100ah-server-rack-battery-ul1973-ul9540a-10-year-warranty\" rel=\"nofollow noopener\">LL-S</a> pages (both \"Currently unavailable\"; LifePower4 V2: UL 9540 listed with the EG4 18kPV-12LV); "
              "SOK, <a href=\"https://sokbattery.com/sk48v100n-48v100ah-server-rack-lifepo4-battery.html\" rel=\"nofollow noopener\">SK48V100N</a> "
              "($899 per battery for 4 to 7, $859 for 8 to 11, $829 for 12 to 24, minimum order 4, pre-order; its FAQ says no UL 1973 certification, IEC 62619:2022 instead; 5-year limited warranty; 100A, 120A for 1 minute; built-in heating; CAN and RS485; 19.14 × 16.95 × 5.22 in; 100 lb); "
              "RUiXU, <a href=\"https://www.ruixubattery.com/product-page/rx-lfp48v100-19-rack-mounted-3u-module-ul1973-certified\" rel=\"nofollow noopener\">RX-LFP48100</a> "
              "($1,059 sale, $1,159 regular, pre-order shipping early January 2027; UL1973, UL9540A, CEC, SGIP; inverter protocol list; 19 × 18.1 × 5.23 in; 103.6 lb) and its "
              "<a href=\"https://dealer.ruixubattery.com/products/lithiflex/\" rel=\"nofollow noopener\">LithiFlex spec page</a> "
              "(100A maximum and 50A recommended discharge; 10-year warranty; heated RX-LFP48100-H); "
              "Eco-Worthy, <a href=\"https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery\" rel=\"nofollow noopener\">Cubix100</a> "
              "($890 sale for one, $850 each in sixes; 10-year warranty; 100A; UL 1973, UL 9540A, CEC listed, system-level UL 9540 testing by Intertek; RS485, CAN, RS232; 22.09 × 19.02 × 5.63 in; 103 lb) and "
              "<a href=\"https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973\" rel=\"nofollow noopener\">Cubix100 Pro V3</a> "
              "($970; self-heating below 32°F; passed UL1973 test). Listing status changes; check a model's current certificate before relying on it for a permit.</p>")

GUIDES[RACK] += [
    {
        "slug": "eg4-vs-sok-vs-ruixu-vs-eco-worthy",
        "updated": "2026-12-29",
        "title": "EG4 vs SOK vs Ruixu vs Eco-Worthy Server Rack Batteries (2026)",
        "desc": "EG4 LifePower4 V2 and LL-S vs SOK SK48V100N vs Ruixu RX-LFP48100 vs Eco-Worthy Cubix100: price per kWh, warranty, discharge, heating, inverter communication and UL listings, from each maker's page on December 29, 2026.",
        "h1": "EG4 vs SOK vs Ruixu vs Eco-Worthy Server Rack Batteries",
        "blurb": "Four 48V 100Ah rack modules side by side: $/kWh, warranty, heating, comms and UL status, checked December 2026.",
        "lede": "All four make the same thing, a 51.2V 100Ah (5.12kWh) rack module rated 100A, so the choice comes down to price, warranty, heating and paperwork. On December 29, 2026, <b>Eco-Worthy's Cubix100 was the cheapest for a single module at $890 ($174/kWh), with a 10-year warranty and UL 1973 and 9540A</b>; SOK's heated SK48V100N was $899 each with a minimum of four, a 5-year warranty and no UL 1973 certification; Ruixu's RX-LFP48100 was $1,059 on pre-order with a 10-year warranty and a long list of named inverter protocols; and EG4's LifePower4 V2 and LL-S showed no price on EG4's site and \"Currently unavailable\" at Signature Solar. The live table below ranks the {n} rack battery listings we track from the makers' stores, from ${minppw}/Wh in stock.",
        "filter": "all",
        "table_heading": "Server rack batteries we track live from the makers' stores, ranked by $/Wh",
        "sections": [
            ("The four side by side", [
                "<table><thead><tr><th></th><th>EG4 LifePower4 V2 / LL-S</th><th>SOK SK48V100N</th><th>Ruixu RX-LFP48100</th><th>Eco-Worthy Cubix100</th></tr></thead><tbody>"
                "<tr><td>Price checked</td><td>None listed; both \"Currently unavailable\" at Signature Solar</td><td class='num'>$899 each (min. order 4, pre-order)</td><td class='num'>$1,059 (pre-order)</td><td class='num'>$890</td></tr>"
                "<tr><td>$/kWh at that price</td><td>n/a</td><td class='num'>$176</td><td class='num'>$207</td><td class='num'>$174</td></tr>"
                "<tr><td>Warranty</td><td>10 years</td><td>5-year limited</td><td>10 years</td><td>10 years</td></tr>"
                "<tr><td>Max continuous discharge</td><td class='num'>100A (50A recommended)</td><td class='num'>100A</td><td class='num'>100A (50A recommended)</td><td class='num'>100A</td></tr>"
                "<tr><td>Self-heating</td><td>Not mentioned</td><td>Built in</td><td>Separate -H model</td><td>Separate Pro V3 ($970)</td></tr>"
                "<tr><td>Inverter comms</td><td>CAN, RS485; closed loop up to 64 units</td><td>CAN, RS485; Bluetooth</td><td>CAN, RS485; DIP-selectable protocol</td><td>RS485, CAN, RS232; Bluetooth, WiFi</td></tr>"
                "<tr><td>UL status the maker states</td><td>UL 1973, UL 9540A; UL 9540 certificate for each with the EG4 18kPV</td><td>No UL 1973; IEC 62619 instead</td><td>UL 1973, UL 9540A, CEC, SGIP</td><td>UL 1973, UL 9540A, CEC; system UL 9540 testing</td></tr>"
                "<tr><td>Size (in) and weight</td><td>6.1 × 19 × 17.4, 99.6 lb</td><td>19.14 × 16.95 × 5.22, 100 lb</td><td>19 × 18.1 × 5.23, 103.6 lb</td><td>22.09 × 19.02 × 5.63, 103 lb</td></tr>"
                "</tbody></table>",
                "<p>$/kWh is the checked price divided by 5.12kWh. Prices are each maker's own on December 29, 2026 and move with sales; Eco-Worthy's rack modules are in our live table below, so their current price is there. SOK, Ruixu and EG4 aren't: SOK and Ruixu don't sell through a store feed we read, and EG4 sells through dealers.</p>",
            ]),
            ("Brand by brand", [
                "<p><b>EG4</b>'s main draw is its inverter ecosystem: both 100Ah rack modules have a UL 9540 system certificate with EG4's own 18kPV inverter, which matters for a permitted install. Both of its 100Ah rack modules showed as unavailable at Signature Solar on December 29, so check stock with a dealer before planning around one. The <a href=\"/eg4-ll-s-alternatives/\">EG4 LL-S alternatives</a> page covers what to buy instead.</p>",
                "<p><b>SOK</b> includes heating in its standard rack module, which the others sell as a separate model. The catches are the 5-year warranty, half the others', a minimum order of four batteries (20.48kWh), and paperwork: SOK's own page says the SK48V100N does not have UL 1973 certification. It is certified to IEC 62619 instead, so ask your inspector before you plan a permitted install around it. The price drops with quantity, to $859 each for 8 to 11 and $829 each for 12 to 24, which is $162/kWh.</p>",
                "<p><b>Ruixu</b> publishes the longest list of inverter protocols by name, over CAN for Victron, SMA, Sol-Ark, Growatt, Deye, Luxpower, Schneider and more, plus RS485 for MPP and Voltronic types. It costs the most per kWh here and was on pre-order for early January 2027 when we checked.</p>",
                "<p><b>Eco-Worthy</b> was the cheapest per kWh for a single module, with the same 10-year warranty as EG4 and Ruixu. In sixes it was $850 each ($166/kWh). Its Cubix100 page names UL 1973, UL 9540A and the CEC list, and says the system went through UL 9540 testing at Intertek. For a cold garage, its self-heating Cubix100 Pro V3 was $970. The <a href=\"/eco-worthy-cubix100-vs-litime-comflex/\">Cubix100 vs LiTime ComFlex</a> page compares it with LiTime's rack module.</p>",
            ]),
            ("Which one fits your install", [
                "<ul><li><b>Permitted, grid-tied, EG4 inverter:</b> the EG4 module with the listed pairing, if you can get one. Otherwise ask your inspector which listing they need; the <a href=\"/server-rack-battery-ul-listing/\">UL listing guide</a> explains UL 1973, 9540A and 9540.</li>"
                "<li><b>Cold room or unheated garage:</b> SOK (heating built in), Ruixu -H or Eco-Worthy Pro V3. See the <a href=\"/rack-battery-winter-heating-guide/\">winter heating guide</a>.</li>"
                "<li><b>Lowest cost per kWh with a long warranty:</b> Eco-Worthy at the prices we checked, and compare against the live table.</li>"
                "<li><b>A specific non-EG4 inverter:</b> check that the battery names your inverter's protocol before you buy. The <a href=\"/inverter-compatibility/\">inverter compatibility guide</a> walks through the settings.</li></ul>",
                "<p>Whichever you pick, don't mix brands in a parallel bank. How many modules you need for a given backup time is worked out on the <a href=\"/how-many-server-rack-batteries/\">how many server rack batteries</a> calculator.</p>",
                _RACK4_SRC,
            ]),
        ],
        "faqs": [
            ("Is EG4 better than SOK?",
             "They trade strengths. EG4's rack modules have a 10-year warranty, UL 1973 and 9540A, and a UL 9540 system listing with EG4's own inverter, but showed no price on EG4's site and were unavailable at Signature Solar on December 29, 2026. SOK's SK48V100N has built-in heating and was $899 each in fours, with a 5-year warranty and, by SOK's own statement, no UL 1973 certification."),
            ("Which server rack battery is cheapest per kWh?",
             "Of these four on December 29, 2026, Eco-Worthy's Cubix100 at $890 ($174/kWh), then SOK at $176/kWh and Ruixu at $207/kWh. Buying 12 or more flips the first two: SOK drops to $829 each ($162/kWh). Across every rack module we track live, the best price per watt-hour you can order today is the {cheap_title} at {cheap_price}."),
            ("Do Ruixu batteries work with Sol-Ark and Victron inverters?",
             "Ruixu lists Sol-Ark, Victron, SMA, Growatt, Deye, Luxpower, Schneider and others among its CAN protocols for the RX-LFP48100, set with DIP switches. Check your inverter's own battery list too."),
            ("Are these batteries UL 9540 listed?",
             "UL 9540 is a system listing, battery plus inverter. EG4's product pages link a UL 9540 certificate with the EG4 18kPV for both the LifePower4 V2 and the LL-S; Eco-Worthy says its Cubix100 went through system-level UL 9540 testing; Ruixu's product page names UL 1973 and UL 9540A. SOK says its SK48V100N doesn't have UL 1973 certification; it carries IEC 62619."),
        ],
        "related": ["eg4-ll-s-alternatives", "server-rack-battery-ul-listing", "inverter-compatibility"],
    },
]



# ---------- new pages, December 28, 2026 ----------
_NF = "rel=\"nofollow noopener\""
_LT = "https://www.litime.com/products/"
_RD = "https://www.redodopower.com/products/"

GUIDES[D12] += [
    {
        "slug": "litime-vs-redodo",
        "updated": "2026-12-28",
        "title": f"LiTime vs Redodo: Same Specs, Different Prices ({_Y})",
        "desc": "LiTime vs Redodo compared size by size at today's prices: 12V, 24V and 48V, plain, Bluetooth and heated, plus the specs both makers publish side by side.",
        "h1": "LiTime vs Redodo: Which One Should You Buy?",
        "blurb": "The two brands size by size at today's prices, plus where their published specs match and where they don't.",
        "lede": lambda: f"Buy whichever is cheaper in the size you need, because on paper these batteries are close to twins. {_lr_wins()}. "
                        "Go with LiTime when you need a size Redodo doesn't sell, like a small 12Ah to 50Ah battery, a 36V pack or a 48V golf cart kit.",
        "filter": "brand:LiTime+Redodo",
        "table_heading": "Every 12V LiTime and Redodo we track, ranked by $/Wh",
        "sections": [
            ("Price by size, today", [
                "<p>Each cell is the cheapest single battery that brand has in stock in that size. Kits and multi-packs are left out so the two are fair to compare.</p>",
                _lr_table, rule,
            ]),
            ("Specs side by side", [
                "<p>This is the best-matched pair they sell: the 12V 100Ah Group 24 with Bluetooth. The numbers are from each maker's own product page.</p>",
                "<table><thead><tr><th></th><th>LiTime</th><th>Redodo</th></tr></thead><tbody>"
                "<tr><td>Continuous output</td><td class='num'>100A</td><td class='num'>100A</td></tr>"
                "<tr><td>Weight</td><td class='num'>21.87 lb</td><td class='num'>21.8 lb</td></tr>"
                "<tr><td>Case (L × W × H, in)</td><td class='num'>10.24 × 6.61 × 8.27</td><td class='num'>10.24 × 6.61 × 8.30</td></tr>"
                "<tr><td>Stops charging in the cold</td><td>Below 32°F, starts again at 41°F</td><td>Below 32°F, starts again at 41°F</td></tr>"
                "<tr><td>Most you can wire together</td><td>4 in series, 4 in parallel</td><td>4 in series, 4 in parallel</td></tr>"
                "<tr><td>Water rating</td><td>IP65</td><td>IP65</td></tr>"
                "<tr><td>Warranty</td><td>5 years</td><td>5 years</td></tr></tbody></table>",
                "<p>The case, output, cold cutoff and warranty line up almost exactly. So when both have the size in stock, price is the honest tiebreaker.</p>",
            ]),
            ("The cheap models leave something out", [
                "<p>Both brands sell a basic 12V 100Ah Group 31, and it's often one of their lowest prices. Neither basic model has low-temperature charge "
                "protection. Charge one below freezing and it won't stop you, and that damages the cells for good.</p>",
                "<ul><li><b>It charges somewhere warm:</b> the basic one is fine.</li>"
                "<li><b>It might see a freezing morning on solar or an alternator:</b> get the version with a low-temperature cutoff. Check its price first, because it's sometimes no more than the basic one.</li>"
                "<li><b>It has to charge while it's freezing:</b> get a self-heating one. Redodo's warms itself below 32°F and wants a charger of at least 15A to do it.</li></ul>",
                "<p>The <a href=\"/lifepo4-cold-weather-charging/\">cold weather charging guide</a> has the limits maker by maker.</p>",
            ]),
            ("When LiTime is the better buy", [
                "<ul><li><b>Small batteries:</b> LiTime sells 12Ah, 30Ah and 50Ah batteries for fish finders and kayaks. We don't see a Redodo in those sizes. The "
                "<a href=\"/kayak-fish-finder-battery/\">kayak battery guide</a> compares them.</li>"
                "<li><b>Victron gear:</b> LiTime's ComFlex line is sold as talking to Victron systems.</li>"
                "<li><b>36V motors and 48V golf carts:</b> LiTime has both, and they're priced in the <a href=\"https://48vlifepo4battery.com/36v-vs-48v-golf-cart-battery/\">36V vs 48V golf cart guide</a>.</li></ul>",
            ]),
            ("Before you order from either", [
                "<p>Both stores run near-permanent sales, so ignore the percent-off badge and compare the price you'd pay. Both advertise extra discounts in the cart at times, "
                "which our prices don't include. Warranty terms and who covers return shipping are in the <a href=\"/lifepo4-battery-warranty/\">LiFePO4 warranty guide</a>. "
                "And don't mix the two brands in one bank, even though the specs match: parallel batteries should be the same model.</p>",
                "<p class='note'>Specs read December 28, 2026 on the makers' product pages: Redodo "
                f"<a href=\"{_RD}12v-100ah-group-24-battery-with-bluetooth\" {_NF}>12V 100Ah Group 24 Bluetooth</a>, "
                f"<a href=\"{_RD}12v-100ah-lithium-battery\" {_NF}>12V 100Ah Group 31</a> and "
                f"<a href=\"{_RD}self-heating-redodo-12v-100ah-lithium-battery\" {_NF}>12V 100Ah self-heating</a>; LiTime 12V 100Ah Group 24 Bluetooth and "
                f"<a href=\"{_LT}litime-12v-100ah-lithium-lifepo4-battery\" {_NF}>12V 100Ah</a>.</p>",
            ]),
        ],
        "faqs": [
            ("Is Redodo as good as LiTime?",
             "On paper, yes. The 12V 100Ah Group 24 Bluetooth models list the same 100A output, the same cold cutoff, nearly the same weight and case, and the same 5-year warranty. We haven't tested either one."),
            ("Are LiTime and Redodo the same company?",
             "We couldn't confirm that from either maker's own site, so we won't say they are. What you can check is that their matching models publish nearly the same specs."),
            ("Which is cheaper, LiTime or Redodo?",
             lambda: re.sub("</?b>", "", _lr_wins()) + ". The size-by-size table on this page updates several times a day for LiTime, and Redodo's prices are read by hand."),
            ("Can I use a LiTime and a Redodo battery together?",
             "Not in the same bank. Batteries wired in parallel or series should be the same brand, model and age, or one ends up doing more of the work."),
        ],
        "related": ["12v-100ah-lifepo4-battery", "is-battle-born-worth-it", "litime-vs-renogy-12v-100ah", "eco-worthy-vs-litime-12v", "lifepo4-battery-warranty"],
    },
    {
        "slug": "best-12v-lifepo4-battery",
        "updated": "2026-12-28",
        "title": f"Best 12V LiFePO4 Battery ({_Y}): Picks by Use and Price",
        "desc": "The best 12V LiFePO4 battery for each job: best value, best 100Ah, Bluetooth, cold weather, RV, trolling motor and fish finder. Picked by price and published features, updated with live prices.",
        "h1": "Best 12V LiFePO4 Battery for Each Job",
        "blurb": "One pick per job, each chosen on a rule you can check: price per Wh, size, Bluetooth, a heater.",
        "lede": lambda: (lambda p, q: f"The best value 12V LiFePO4 battery in stock today is the {name(p)} at {pr(p)}. If you want a normal 100Ah battery that drops into "
                         f"most RVs and boats, the cheapest one is the {name(q)} at {pr(q)}. For anything more specific, find your job in the table.")(value("12v"), cheapest("12v", 95, 105)),
        "sections": [
            ("Best 12V battery by job", [lambda: _uses("12v", _BEST12), rule]),
            ("How we pick, and what we leave out", [
                "<p>Every pick follows one rule, and the rule is printed next to it. There's no score and no \"editor's choice\". If the price moves or something sells out, the pick changes by itself.</p>",
                "<ul><li><b>We only count what the maker states.</b> Bluetooth or a heater has to be in the listing name.</li>"
                "<li><b>We haven't tested these batteries.</b> For what testing by others has found, see <a href=\"/are-cheap-lifepo4-batteries-safe/\">are cheap LiFePO4 batteries safe?</a></li>"
                "<li><b>Some good brands aren't here.</b> We can't pull live prices from Battle Born, Dakota Lithium, Epoch or SOK, so we don't rank them. "
                "<a href=\"/is-battle-born-worth-it/\">Is Battle Born worth it?</a> compares two of them on price, warranty and cold charging.</li></ul>",
            ]),
            ("Which brand is cheapest", [
                "<p>Each brand's best price per watt-hour across every single 12V battery it has in stock.</p>",
                lambda: _brand_board("12v", 5, 600),
            ]),
            ("Four checks before you buy", [
                "<ol><li><b>Will it ever charge below freezing?</b> If so, you need a low-temperature cutoff at least, and a heater if charging can't wait.</li>"
                "<li><b>What's the biggest thing you'll run?</b> A 100A battery tops out around 1,280W. A microwave on an inverter can need more, and "
                "<a href=\"/what-size-inverter-for-12v-lifepo4-battery/\">the inverter guide</a> does that math.</li>"
                "<li><b>Will it fit?</b> Measure the tray, then check the <a href=\"/group-24-27-31-lithium-battery/\">Group 24, 27 and 31 sizes</a>.</li>"
                "<li><b>Can your charger do lithium?</b> If it has no lithium setting, <a href=\"/lifepo4-battery-charger/\">budget for one that does</a>.</li></ol>",
                "<p>On a tight budget? <a href=\"/under-500/\">The best 12V battery under $500</a> shows the pick at every price step.</p>",
            ]),
        ],
        "faqs": [
            ("What is the best 12V LiFePO4 battery right now?",
             lambda: f"By stored energy per dollar, it's the {name(value('12v'))} at {pr(value('12v'))}. The best one for you depends on the job, so the table above has a pick for each."),
            ("What is the best 12V 100Ah lithium battery?",
             lambda: f"The cheapest single 12V 100Ah in stock is the {name(cheapest('12v', 95, 105))} at {pr(cheapest('12v', 95, 105))}. Add a low-temperature cutoff or a heater if it will charge in the cold."),
            ("Are expensive LiFePO4 batteries better?",
             "Sometimes, in ways you can check: longer warranties, full safety listings and support by phone. They don't store more energy. If you won't use those extras, a cheaper battery does the same work."),
            ("How long does a 12V LiFePO4 battery last?",
             "Makers in this group commonly rate them for thousands of full cycles, which is a decade or more of regular use. Heat, freezing charges and sitting empty shorten that."),
        ],
        "related": ["cheapest-12v-lifepo4-battery", "12v-100ah-lifepo4-battery", "litime-vs-redodo", "is-battle-born-worth-it", "kayak-fish-finder-battery"],
    },
    {
        "slug": "kayak-fish-finder-battery",
        "updated": "2026-12-28",
        "title": f"Best Kayak Battery for a Fish Finder or Trolling Motor ({_Y})",
        "desc": "What size lithium battery a kayak needs: hours for basic, combo and forward-facing sonar, amps for 30, 45 and 55 lb motors, weight and today's cheapest 12Ah, 20Ah, 30Ah, 50Ah and 100Ah.",
        "h1": "Best Lithium Battery for a Kayak Fish Finder or Trolling Motor",
        "blurb": "Hours on the water by sonar and motor size, with the weight and the cheapest battery for each.",
        "lede": "For a fish finder alone, a <b>12Ah</b> battery is plenty: it weighs about 3.4 lb and runs a color sonar and GPS combo for a full morning. "
                "For a small trolling motor, step up to <b>50Ah</b>, and for a 55 lb motor get <b>100Ah</b>. Don't run the motor and the sonar off the same small battery, "
                "because the motor will drain it and leave you without both.",
        "filter": "ah5_60",
        "table_heading": "Small 12V lithium batteries up to 60Ah, ranked by $/Wh",
        "sections": [
            ("Fish finder run time by battery size", [
                "<p>Hours of run time using 85% of the battery. Your unit's draw is printed in its manual, usually as watts or amps. Multiply amps by 12.8 to get watts.</p>",
                _sonar_table,
                "<p>A 20Ah battery covers a dawn-to-dusk day on a normal combo unit, and it's still only 6 lb. Forward-facing sonar is the one that justifies 30Ah or more.</p>",
            ]),
            ("Kayak trolling motor: match the amps first", [
                "<p>A motor's thrust rating tells you how many amps it can pull. The battery has to be rated to deliver that, or it shuts itself off when you hit full speed.</p>",
                thrust_12v,
                "<p>Full speed is the worst case. Trolling at a slow walk uses a small part of that, so real days last several times longer. Kayak Angler's buying guide lands in the "
                "same place: about 10Ah for a fish finder, 50Ah for a 33 to 55 lb motor and 100Ah when you're running a motor plus full electronics. We're stricter on 55 lb, because "
                "that motor can pull 50A, the most a typical 50Ah battery is rated to give.</p>", rule,
            ]),
            ("One battery or two?", [
                "<ul><li><b>Two is safer.</b> Put the sonar on its own small battery. If the motor battery runs out, you still have your map to get home.</li>"
                "<li><b>It also stops interference.</b> Motors put electrical noise on the line, and that can show up as clutter on the sonar screen.</li>"
                "<li><b>Weight is the trade.</b> A 12Ah and a 50Ah together come to about 15 lb, still less than one lead-acid Group 24.</li></ul>",
            ]),
            ("Wiring and water", [
                "<ul><li><b>Fuse it at the battery.</b> Use the size in your sonar or motor manual. Minn Kota and others publish the breaker size for each motor.</li>"
                "<li><b>Look for IP65.</b> LiTime lists it on its 12Ah, 30Ah and 50Ah batteries, and Renogy lists it on its 20Ah. That covers splashes and rain, not a dunking, so use a dry box.</li>"
                "<li><b>Charge it indoors.</b> The 12Ah and basic 50Ah don't list low-temperature protection, so don't charge them below freezing.</li>"
                "<li><b>Check for a charger.</b> LiTime's 12Ah comes without one. You need a 12V <a href=\"/lifepo4-battery-charger/\">LiFePO4 charger</a>, not a lead-acid one.</li></ul>",
                "<p>Fishing through winter too? The <a href=\"/ice-fishing-battery-guide/\">ice fishing battery guide</a> covers what cold does to the same batteries. On a bigger boat, start with "
                "<a href=\"/marine-trolling-motor-batteries/\">12V marine batteries</a>.</p>",
                "<p class='note'>Sources, read December 28, 2026: makers' product pages for weight, output and IP rating (LiTime 12V 12Ah, 30Ah and 50Ah, Renogy 12V 20Ah, LiTime and Redodo 12V 100Ah); "
                f"motor draws from <a href=\"https://dakotalithium.com/how-to-choose-a-lithium-battery-for-trolling-motors/\" {_NF}>Dakota Lithium's motor battery guide</a>, which cites Minn Kota; "
                f"battery sizes from <a href=\"https://kayakanglermag.com/gear/kayak-batteries/\" {_NF}>Kayak Angler</a>. The sonar watts are planning figures, not measurements.</p>",
            ]),
        ],
        "faqs": [
            ("What size battery do I need for a kayak fish finder?",
             "12Ah runs a typical color sonar and GPS combo for about 7 hours. Get 20Ah for a full day, and 30Ah or more for forward-facing sonar."),
            ("What size battery for a 55 lb kayak trolling motor?",
             "100Ah at 12V. A 55 lb motor can pull 50A at full speed, which is the most a typical 50Ah battery is rated for, so a 50Ah one leaves no margin."),
            ("Can I run my trolling motor and fish finder off one battery?",
             "You can, but two batteries work better. The motor can drain a shared battery and take your sonar and map with it, and motor noise can clutter the sonar screen."),
            ("How much does a kayak lithium battery weigh?",
             "About 3.4 lb for 12Ah, 6 lb for 20Ah or 30Ah, 11 to 12 lb for 50Ah and about 22 lb for 100Ah, going by the makers' specs."),
        ],
        "related": ["marine-trolling-motor-batteries", "ice-fishing-battery-guide", "12v-50ah-lifepo4-battery", "battery-runtime-calculator", "lifepo4-battery-charger"],
    },
]

GUIDES[D24] += [
    {
        "slug": "24v-vs-36v-trolling-motor-battery",
        "updated": "2026-12-28",
        "title": f"24V vs 36V Trolling Motor: Battery Cost and Run Time ({_Y})",
        "desc": "24V vs 36V trolling motors compared on battery cost, amps, run time and wiring, with today's prices for one 24V, one 36V, or two and three 12V lithium batteries.",
        "h1": "24V vs 36V Trolling Motor Batteries",
        "blurb": "What each voltage costs in batteries today, how long it runs, and whether three 12V batteries beat one 36V.",
        "lede": "Let the motor decide. Motors up to about 80 lb of thrust run on <b>24V</b>, and the 100 lb and 112 lb class needs <b>36V</b>. The voltages don't mix, so a 36V battery won't work on a 24V motor. "
                "If you're still choosing the motor, 24V is the cheaper system to feed, and 36V is for big boats, heavy current and wind.",
        "filter": "marine", "pick_min_ah": 60,
        "table_heading": "24V trolling motor batteries, ranked by $/Wh",
        "sections": [
            ("The two systems side by side", [
                "<table><thead><tr><th></th><th>24V</th><th>36V</th></tr></thead><tbody>"
                "<tr><td>Motors it runs</td><td>70 lb and 80 lb thrust</td><td>101 lb and 112 lb thrust</td></tr>"
                "<tr><td>Most the motor draws</td><td class='num'>42A (70 lb), 56A (80 lb)</td><td class='num'>46A (101 lb), 52A (112 lb)</td></tr>"
                "<tr><td>Power at full speed</td><td class='num'>About 1,340W (80 lb)</td><td class='num'>About 1,870W (112 lb)</td></tr>"
                "<tr><td>Batteries</td><td>One 24V, or two 12V in series</td><td>One 36V, or three 12V in series</td></tr>"
                "<tr><td>Breaker</td><td class='num'>60A</td><td class='num'>60A</td></tr></tbody></table>",
                "<p>Look at the amps: a 112 lb motor pulls slightly less current than an 80 lb one, because the extra push comes from the higher voltage. That's the point of 36V. You get about 40% more power through the same size of wire.</p>",
            ]),
            ("What the batteries cost today", [
                "<p>Run time is at full speed using 85% of the battery, so it's the worst case. Slower trolling lasts much longer.</p>",
                _vs_volt, rule,
                "<p>We track 36V batteries from LiTime only, so treat those rows as one brand's price and not the whole market.</p>",
            ]),
            ("One 36V battery or three 12V?", [
                "<ul><li><b>One 36V:</b> one case, two cables and one charger. If it quits, so does the motor.</li>"
                "<li><b>Three 12V:</b> easy to spread around the boat for balance, and any one can be replaced. You need three matching batteries, two jumper cables and a three-bank charger.</li>"
                "<li><b>Weight is close.</b> LiTime lists its 36V 100Ah at 63.6 lb. Three 12V 100Ah batteries come to about 65 lb.</li></ul>",
                "<p>The same trade at 24V is worked through in <a href=\"/series-vs-native-24v/\">two 12V batteries or one 24V</a>.</p>",
            ]),
            ("Check the amp rating on small 36V batteries", [
                "<p>LiTime's 36V 50Ah trolling battery is rated for 50A nonstop and 60A for 30 minutes. LiTime lists it for 100 to 120 lb motors. A 112 lb motor can pull 52A flat out, "
                "so it's fine for normal use but has no margin if you fight wind at full speed all day. For that, the 100Ah model is rated at 100A.</p>",
                "<p>On an 80 lb 24V motor the bar is 56A, and the <a href=\"/24v-battery-for-80-lb-trolling-motor/\">80 lb motor battery guide</a> checks each 24V battery against it.</p>",
            ]),
            ("Which one to pick", [
                "<ul><li><b>Pick 24V if</b> your motor is 70 or 80 lb, or you want the lowest battery bill. One 24V 100Ah battery does it.</li>"
                "<li><b>Pick 36V if</b> you already have or want a 101 or 112 lb motor.</li>"
                "<li><b>Stay at 12V if</b> your motor is 55 lb or less. The <a href=\"https://12vlifepo4battery.com/marine-trolling-motor-batteries/\">12V trolling motor batteries</a> page covers those.</li></ul>",
                "<p class='note'>Sources, read December 28, 2026: motor draws from "
                f"<a href=\"https://dakotalithium.com/how-to-choose-a-lithium-battery-for-trolling-motors/\" {_NF}>Dakota Lithium's trolling motor guide</a>, which cites Minn Kota; wiring and breaker size from "
                f"<a href=\"https://www.westmarine.com/marine-battery-hub/trolling-motor-battery-wiring-guide.html\" {_NF}>West Marine</a>; battery ratings from LiTime's "
                f"<a href=\"{_LT}litime-36v-50ah-trolling-motor-lithium-battery\" {_NF}>36V 50Ah</a> and "
                f"<a href=\"{_LT}36v-100ah-lithium-electric-outboard-motor-battery\" {_NF}>36V 100Ah</a> product pages.</p>",
            ]),
        ],
        "faqs": [
            ("Is a 36V trolling motor better than 24V?",
             "It's stronger, not better for everyone. A 112 lb 36V motor has roughly 40% more power than an 80 lb 24V one. On a lighter boat that's money and battery weight you won't use."),
            ("Can I run a 24V trolling motor on 36V?",
             "No. Match the battery to the voltage on the motor's label. Some motors are sold as 24V/36V and accept either, and the manual will say so."),
            ("How many batteries does a 36V trolling motor need?",
             "Three 12V batteries in series, or one 36V battery."),
            ("How long will a 36V 100Ah battery run a 112 lb motor?",
             "About 1.6 hours at nonstop full speed, using 85% of the battery and a 52A draw. Normal fishing uses far less, so expect it to last much longer than that."),
        ],
        "related": ["trolling-motor-batteries", "24v-battery-for-80-lb-trolling-motor", "series-vs-native-24v", "24v-trolling-motor-battery-runtime-calculator"],
    },
]

GUIDES[D48] += [
    {
        "slug": "best-48v-lifepo4-battery",
        "updated": "2026-12-28",
        "title": f"Best 48V LiFePO4 Battery ({_Y}): Picks for Home, Solar and Golf Carts",
        "desc": "The best 48V LiFePO4 battery for each job: best value, best 100Ah, golf cart, wall mount, cold weather and the most energy in one case. Picked by price and published features.",
        "h1": "Best 48V LiFePO4 Battery for Each Job",
        "blurb": "One pick per job with the rule behind it: price per Wh, golf cart, wall mount, heater, biggest.",
        "lede": lambda: (lambda p, q: f"The best value 48V LiFePO4 battery {to_order(p)} today is the {name(p)} at {pr(p)}. That's a lot of battery, so if you want to start smaller, "
                         f"the cheapest 100Ah (about 5kWh) is the {name(q)} at {pr(q)}.")(value("48v"), cheapest("48v", 95, 110)),
        "sections": [
            ("Best 48V battery by job", [lambda: _uses("48v", _BEST48), rule]),
            ("Should it be a server rack battery instead?", [
                lambda: (lambda r: "<p>For a home or cabin bank, often yes. Rack batteries are 48V too, they stack in a cabinet, and the good ones talk to the inverter. "
                         + (f"The cheapest one we track is the {name(r)} at {pr(r)}. " if r else "")
                         + "Our sister site compares <a href=\"https://serverrackbatteries.com/server-rack-vs-wall-mount-battery/\">server rack and wall mount batteries</a>. "
                         "For a golf cart or a boat, stay with the single-case batteries on this page.</p>")(cheapest("rack")),
            ]),
            ("Which brand is cheapest at 48V", [
                "<p>Each brand's best price per watt-hour across every single 48V battery you can order from it. Rack batteries are counted on the sister site.</p>",
                lambda: _brand_board("48v", 5, 600),
            ]),
            ("How to choose", [
                "<ol><li><b>Size it first.</b> A 100Ah battery holds about 5kWh. The <a href=\"/48v-battery-bank-calculator/\">battery bank calculator</a> turns your bills into a number of batteries.</li>"
                "<li><b>Check the output.</b> 100A at 48V is about 5,000W. A golf cart controller or a big inverter can ask for more, so match the battery's continuous rating to it.</li>"
                "<li><b>Check your inverter's list.</b> For solar, the battery and inverter should name each other. The <a href=\"https://serverrackbatteries.com/inverter-compatibility/\">compatibility guide</a> covers the common pairs.</li>"
                "<li><b>Plan for cold.</b> If it lives in a garage or shed, look for a heater or keep it from charging below freezing.</li></ol>",
                "<p>For carts, <a href=\"/golf-cart-batteries/\">48V golf cart batteries</a> has fit and range. If your cart is 36V, read <a href=\"/36v-vs-48v-golf-cart-battery/\">36V vs 48V golf cart batteries</a> before you order.</p>",
            ]),
        ],
        "faqs": [
            ("What is the best 48V LiFePO4 battery right now?",
             lambda: f"By stored energy per dollar, it's the {name(value('48v'))} at {pr(value('48v'))}. The table above has a pick for each job, and each one says why."),
            ("What is the best 48V 100Ah lithium battery?",
             lambda: f"The cheapest single 48V 100Ah {to_order(cheapest('48v', 95, 110))} is the {name(cheapest('48v', 95, 110))} at {pr(cheapest('48v', 95, 110))}. For a home bank, compare it with rack batteries too."),
            ("What is the best 48V battery under $1,000?",
             lambda: f"The one that stores the most energy for the money is the {name(biggest('48v', cap=1000))} at {pr(biggest('48v', cap=1000))}. See the under $1,000 page for every price step."),
            ("How many 48V batteries do I need to run a house?",
             "It depends on what you back up. Essentials like a fridge, lights and internet can run overnight on one or two 5kWh batteries. A whole home with air conditioning takes far more."),
        ],
        "related": ["cheapest-48v-lifepo4-battery", "under-1000", "48v-100ah-lifepo4-battery", "golf-cart-batteries", "48v-battery-bank-calculator"],
    },
    {
        "slug": "36v-vs-48v-golf-cart-battery",
        "updated": "2026-12-28",
        "title": f"36V vs 48V Golf Cart Battery: Price, Range and Converting ({_Y})",
        "desc": "36V vs 48V golf cart batteries: how to tell which you have, today's lithium prices for both, range, and what else has to change if you convert a 36V cart to 48V.",
        "h1": "36V vs 48V Golf Cart Batteries",
        "blurb": "How to tell which cart you have, what lithium costs for each today, and what a 36V to 48V conversion really involves.",
        "lede": "Buy the voltage your cart already runs. A 48V battery in a 36V cart can burn out the controller, so it isn't a cheap way to go faster. "
                "Count the batteries under the seat to find out which you have: <b>six 6V batteries make 36V</b>, and <b>six 8V or four 12V make 48V</b>. "
                "If your 36V cart runs fine, a 36V lithium battery is the simple upgrade.",
        "filter": "golf",
        "table_heading": "48V golf cart lithium batteries, ranked by $/Wh",
        "sections": [
            ("36V vs 48V at a glance", [
                "<table><thead><tr><th></th><th>36V cart</th><th>48V cart</th></tr></thead><tbody>"
                "<tr><td>Usual lead-acid set</td><td>Six 6V</td><td>Six 8V or four 12V</td></tr>"
                "<tr><td>Energy in a 100Ah lithium battery</td><td class='num'>3,840Wh</td><td class='num'>5,120Wh</td></tr>"
                "<tr><td>Amps to make 10kW on a hill</td><td class='num'>About 278A</td><td class='num'>About 208A</td></tr>"
                "<tr><td>Range on a lead-acid set, per LiTime</td><td class='num'>20 to 25 miles</td><td class='num'>25 to 35 miles</td></tr>"
                "<tr><td>Lithium choice</td><td>Fewer batteries to pick from</td><td>Most of the market</td></tr></tbody></table>",
                "<p>At the same amp-hours, 48V stores a third more energy, and it needs less current for the same climb. Less current means less heat in the cables, motor and controller.</p>",
            ]),
            ("What lithium costs for each today", [
                "<p>The cheapest single golf cart battery you can order at each size. We track 36V batteries from LiTime only, so that column is one brand.</p>",
                _golf_volt, rule,
                "<p>These are batteries on their own. Most carts also need a lithium charger and a hold-down, and those are priced in <a href=\"/golf-cart-battery-cost/\">what golf cart batteries cost</a>.</p>",
            ]),
            ("Converting a 36V cart to 48V", [
                "<p>It can be done, but the battery is only one part of it. LiTime and Vatrer both list these jobs:</p>",
                "<ol><li><b>Controller:</b> a 36V controller isn't built for 48V, and Vatrer warns that it can fail. This is usually the biggest cost after the battery.</li>"
                "<li><b>Solenoid</b> rated for 48V, plus its diode and resistor.</li>"
                "<li><b>Charger:</b> your 36V charger won't charge a 48V battery.</li>"
                "<li><b>Motor:</b> check that it's rated for the higher voltage.</li>"
                "<li><b>Lights and accessories:</b> you need a 48V to 12V converter.</li></ol>",
                "<p>Convert if you want more speed and hill power and you're ready to replace the electronics anyway. If all you want is less weight and no more watering, stay at 36V.</p>",
            ]),
            ("Pick by the cart you have", [
                "<ul><li><b>Your cart is 36V and works:</b> buy a 36V lithium battery and a matching charger. LiTime lists its 36V 100Ah for E-Z-GO TXT, Yamaha and Club Car.</li>"
                "<li><b>Your cart is 48V:</b> go to <a href=\"/golf-cart-batteries/\">48V golf cart batteries</a>, which has the fit table by cart model.</li>"
                "<li><b>You're shopping for a cart:</b> choose 48V. You get more range and far more batteries to choose from later.</li></ul>",
                "<p>Whichever you buy, read <a href=\"/golf-cart-lithium-conversion-mistakes/\">the lithium conversion mistakes</a> before you pull the old batteries.</p>",
                "<p class='note'>Sources, read December 28, 2026: "
                f"<a href=\"https://www.litime.com/blogs/blogs/36v-vs-48v-golf-cart\" {_NF}>LiTime on 36V vs 48V carts</a>; Vatrer on "
                f"<a href=\"https://www.vatrerpower.com/blogs/news/can-you-put-a-48-volt-lithium-battery-in-a-36-volt-golf-cart\" {_NF}>putting a 48V battery in a 36V cart</a>; LiTime's "
                f"<a href=\"{_LT}36v-100ah-bluetooth-golf-cart-lithium-battery\" {_NF}>36V 100Ah golf cart battery</a>. Both companies sell golf cart batteries. The amps are 10,000W divided by the voltage.</p>",
            ]),
        ],
        "faqs": [
            ("Can I put a 48V battery in a 36V golf cart?",
             "Not on its own. The controller, solenoid and charger all have to be changed to 48V parts, and the motor has to be rated for it. Vatrer warns that a 36V controller can fail on 48V."),
            ("How do I know if my golf cart is 36V or 48V?",
             "Count the batteries and multiply by the volts printed on one. Six 6V batteries is 36V. Six 8V or four 12V batteries is 48V."),
            ("Is a 48V golf cart faster than a 36V?",
             "Usually, because the motor gets a third more voltage. How much faster depends on the motor, the gearing and what the controller allows."),
            ("How far will a 36V 100Ah lithium battery go?",
             "LiTime claims up to 35 miles for its 36V 100Ah lithium battery. That's more than the 20 to 25 miles in the table above, because those figures are for a lead-acid set. Hills, passengers and bigger tires all cut that."),
        ],
        "related": ["golf-cart-batteries", "golf-cart-battery-cost", "golf-cart-lithium-conversion-mistakes", "golf-cart-lithium-battery-calculator"],
    },
]

GUIDES[RACK] += [
    {
        "slug": "vatrer-vs-eco-worthy-server-rack-battery",
        "updated": "2026-12-28",
        "title": f"Vatrer vs Eco-Worthy Server Rack Battery: 48V 100Ah Compared ({_Y})",
        "desc": "Vatrer vs Eco-Worthy 48V 100Ah server rack batteries: today's prices, warranty, UL listings, heating, WiFi and Bluetooth, and which one to buy for your setup.",
        "h1": "Vatrer vs Eco-Worthy: 48V 100Ah Server Rack Batteries",
        "blurb": "Four Vatrer models and two Eco-Worthy ones on price, warranty, UL listings, heating and inverter support.",
        "lede": lambda: (lambda a, b: "For most home setups, <b>Eco-Worthy is the stronger buy on paper</b>: a 10-year warranty against Vatrer's 5, more UL paperwork on the standard model, and named inverter brands on the heated one. "
                         + (f"It's also the cheaper of the two today, {pr(b)} against {pr(a)}." if b["price"] < a["price"] - 1 else
                            f"Vatrer costs less today, {pr(a)} against {pr(b)}, so you're weighing that saving against five fewer years of cover."))(
                             cheapest("rack", brand="Vatrer"), cheapest("rack", brand="Eco-Worthy")) if cheapest("rack", brand="Vatrer") and cheapest("rack", brand="Eco-Worthy")
                        else "Eco-Worthy lists a 10-year warranty against Vatrer's 5, and more UL paperwork on its standard model. The table has today's prices.",
        "filter": "brand:Vatrer+Eco-Worthy",
        "table_heading": "Every Vatrer and Eco-Worthy rack battery we track, ranked by $/Wh",
        "sections": [
            ("Price today", [_ve_table, rule]),
            ("Specs side by side", [
                "<table><thead><tr><th></th><th>Vatrer WiFi</th><th>Vatrer heated WiFi</th><th>Eco-Worthy Cubix100</th><th>Eco-Worthy Cubix100 Pro V3</th></tr></thead><tbody>"
                "<tr><td>Warranty</td><td>5 years</td><td>5 years</td><td>10 years</td><td>10 years, limited</td></tr>"
                "<tr><td>UL paperwork the maker names</td><td>UL 1973</td><td>UL 1973</td><td>UL 1973, UL 9540A, CEC list, and UL 9540 testing</td><td>UL 1973</td></tr>"
                "<tr><td>Heater</td><td>No, stops charging below 32°F</td><td>Yes, warms below 32°F, off above 41°F</td><td>No</td><td>Yes, warms from below 32°F up to 50°F</td></tr>"
                "<tr><td>App and screen</td><td>WiFi and Bluetooth</td><td>WiFi and Bluetooth</td><td>WiFi and Bluetooth</td><td>Check the listing</td></tr>"
                "<tr><td>Inverter link</td><td>CAN, RS485, RS232</td><td>Not checked</td><td>CAN, RS485, RS232</td><td>Names EG4, Sol-Ark, Deye, SRNE, Victron, Growatt</td></tr>"
                "<tr><td>Weight</td><td class='num'>102.5 lb</td><td>Not checked</td><td class='num'>103 lb</td><td>Not checked</td></tr></tbody></table>",
                "<p>Vatrer also sells two models without WiFi. The Bluetooth-only heated one doesn't name a UL standard on its page, so skip that one if an inspector will be looking.</p>",
            ]),
            ("Pick by your setup", [
                "<ul><li><b>Indoors, any inverter you can set by voltage:</b> buy the cheaper standard model. Today's prices are at the top of the page.</li>"
                "<li><b>A permit or an insurer is involved:</b> the Eco-Worthy Cubix100. It names UL 1973 and UL 9540A, and says the system went through UL 9540 testing. Ask your inspector which one they need. "
                "The <a href=\"/server-rack-battery-ul-listing/\">UL listing guide</a> explains each one.</li>"
                "<li><b>An unheated garage or shed:</b> either heated model. Vatrer's heated WiFi battery was listed as a pre-order when we checked, so look at the ship date first.</li>"
                "<li><b>You want the battery and inverter to talk:</b> check your exact inverter on the <a href=\"/inverter-compatibility/\">inverter compatibility</a> page before you pick a brand.</li></ul>",
            ]),
            ("What to watch with each", [
                "<ul><li><b>Vatrer:</b> its product page talks about a 10-year life, but the warranty is 5 years. Judge it on the 5. Our Vatrer prices are read by hand, so confirm on the store page.</li>"
                "<li><b>Eco-Worthy:</b> \"10 years\" is the battery warranty on these rack models. Its 12V batteries have shorter terms, so don't assume it carries over.</li></ul>",
                "<p>Thinking about a bigger name? <a href=\"/eg4-vs-sok-vs-ruixu-vs-eco-worthy/\">EG4 vs SOK vs Ruixu vs Eco-Worthy</a> covers the brands people usually shop next.</p>",
                "<p class='note'>Sources, read December 27 and 28, 2026: Vatrer's "
                f"<a href=\"https://www.vatrerpower.com/products/vatrer-48v-100ah-wifi-bluetooth-server-rack-lithium-solar-battery\" {_NF}>WiFi</a>, "
                f"<a href=\"https://www.vatrerpower.com/products/vatrer-48v-51-2v-100ah-wifi-heated-server-rack-lithium-solar-battery\" {_NF}>heated WiFi</a> and "
                f"<a href=\"https://www.vatrerpower.com/products/vatrer-48v-100ah-self-heating-lifepo4-lithium-solar-battery\" {_NF}>heated</a> product pages and its "
                f"<a href=\"https://www.vatrerpower.com/pages/warranty-policy\" {_NF}>warranty policy</a>; Eco-Worthy's "
                f"<a href=\"https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery\" {_NF}>Cubix100</a> and "
                f"<a href=\"https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973\" {_NF}>Cubix100 Pro V3</a>. We haven't tested either brand.</p>",
            ]),
        ],
        "faqs": [
            ("Is Vatrer or Eco-Worthy better for a server rack battery?",
             "On paper Eco-Worthy, for the 10-year warranty and the extra UL listings on the Cubix100. Vatrer is worth a look when its price is clearly lower and 5 years of cover is enough for you."),
            ("Does Vatrer have a 10-year warranty?",
             "Not on these rack batteries when we checked in December 2026. Vatrer's warranty policy gives 5 years for its 51.2V 100Ah to 200Ah rack and wall batteries."),
            ("Which one works with my inverter?",
             "Vatrer's WiFi model and Eco-Worthy's Cubix100 both list CAN and RS485 ports. Eco-Worthy names EG4, Sol-Ark, Deye, SRNE, Victron and Growatt for the Pro V3. For Vatrer, ask for the exact protocol for your inverter before you buy."),
            ("Can I mix Vatrer and Eco-Worthy rack batteries?",
             "No. Keep a bank to one brand and model, so the batteries share the load evenly and can report to the inverter as one."),
        ],
        "related": ["eg4-vs-sok-vs-ruixu-vs-eco-worthy", "cheapest-server-rack-battery", "server-rack-battery-ul-listing", "inverter-compatibility", "rack-battery-winter-heating-guide"],
    },
    {
        "slug": "server-rack-vs-wall-mount-battery",
        "updated": "2026-12-28",
        "title": f"Server Rack vs Wall Mount Battery: Cost and Which to Buy ({_Y})",
        "desc": "Server rack vs wall mount batteries for home solar: today's prices for both, the extra cabinet and bus bar cost, floor space, wiring and how each one grows.",
        "h1": "Server Rack vs Wall Mount Batteries",
        "blurb": "What each costs today, what the cabinet and cables add, and which suits a garage, a closet or a growing bank.",
        "lede": "Buy <b>server rack</b> batteries if you'll add more later or want to do the swap yourself. Buy a <b>wall mount</b> if you want one or two batteries, clear floor space and less wiring. "
                "Both hold the same kind of 48V LiFePO4 cells, so you're really choosing between two ways to install them.",
        "filter": "all",
        "table_heading": "Server rack batteries, ranked by $/Wh",
        "sections": [
            ("What each costs today", [
                _wall_rack, rule,
                "<p>Add the parts around a rack battery before you compare. The Solar Lab puts a basic cabinet at about $100 plus bus bars and cables. One cabinet holds several batteries, so it stings on the first and fades by the third.</p>",
            ]),
            ("Side by side", [
                "<table><thead><tr><th></th><th>Server rack</th><th>Wall mount</th></tr></thead><tbody>"
                "<tr><td>Usual size of one</td><td>5kWh, about 100 lb</td><td>5kWh to 16kWh</td></tr>"
                "<tr><td>Where it goes</td><td>A cabinet on the floor</td><td>On studs or a floor stand, clear of the floor</td></tr>"
                "<tr><td>Wiring</td><td>Bus bars, plus two cables and a comms lead for each battery</td><td>Fewer connections, since each one is bigger</td></tr>"
                "<tr><td>Adding more</td><td>Slide in another</td><td>Find more wall</td></tr>"
                "<tr><td>If one fails</td><td>Pull it, and the rest keep running</td><td>You lose a bigger share of the bank</td></tr>"
                "<tr><td>Choice of brands</td><td>Wide</td><td>Narrower</td></tr></tbody></table>",
            ]),
            ("Pick a rack if", [
                "<ul><li>You want to start with 5kWh and build up. See <a href=\"/how-many-server-rack-batteries/\">how many rack batteries you need</a>.</li>"
                "<li>You're installing it yourself, since each battery is a two-person lift and no more.</li>"
                "<li>Price per kWh matters most. The <a href=\"/cheapest-server-rack-battery/\">cheapest rack batteries</a> are ranked live.</li></ul>",
            ]),
            ("Pick a wall mount if", [
                "<ul><li>Floor space is tight, or water could reach the floor.</li>"
                "<li>You want 10kWh or more in one tidy box with few cables.</li>"
                "<li>Someone else is installing it. Check that your wall can carry it, because the big ones weigh more than a person.</li></ul>",
                "<p>Either way, ask for the UL listing your inspector wants, and check <a href=\"/where-to-install-server-rack-battery/\">where a home battery is allowed to go</a> before you buy. "
                "If you're weighing a fully installed system, <a href=\"/server-rack-battery-vs-powerwall-cost/\">rack bank vs Powerwall</a> compares the whole bill.</p>",
                f"<p class='note'>Source for the cabinet cost and the wiring difference: The Solar Lab, <a href=\"https://www.thesolarlab.com/how-tos/server-rack-vs-wall-battery\" {_NF}>Server Rack vs Wall-Mounted Battery</a>, read December 28, 2026. "
                "Battery prices are from the makers' stores. The wall mounts we track are mostly SunGoldPower, so that column is a small sample.</p>",
            ]),
        ],
        "faqs": [
            ("Are server rack batteries cheaper than wall mount?",
             lambda: "Usually per kWh, before the cabinet. The table at the top of this page compares today's prices, and it includes one maker that sells the same 5kWh size both ways."),
            ("Can I mount a server rack battery on the wall?",
             "Some makers sell wall brackets for rack batteries. Use the bracket made for that model, and check the weight against your wall."),
            ("Can I mix rack and wall mount batteries?",
             "Not in one bank, unless the maker says those exact models can run together. Different batteries share the load unevenly."),
            ("Which is better for a garage?",
             "A wall mount keeps clear of cars and water. A rack in a cabinet is easier to grow. In a cold garage, the heater matters more than the shape."),
        ],
        "related": ["cheapest-server-rack-battery", "server-rack-battery-vs-powerwall-cost", "where-to-install-server-rack-battery", "how-many-server-rack-batteries"],
    },
]


# ---------- tables and titles for pages that already existed ----------
def _agm_section():
    c = cheapest("12v", 95, 105)
    return (table(["12V 100Ah", "LiFePO4", "AGM", "Flooded lead-acid"], [
        ["Price", f"From {pr(c)}" if c else "See the table below", "About $180 to $250", "Usually the cheapest to buy"],
        ["Energy you can use each time", "About 1,020Wh (80%)", "About 640Wh (50%)", "About 640Wh (50%)"],
        ["Full cycles, planning figure", "About 3,000", "About 500", "About 500 or fewer"],
        ["Weight", "About 24 lb", "About 60 lb", "About 60 lb"],
        ["Charging below freezing", "Not without a heater", "Yes", "Yes"],
        ["Upkeep", "None", "None", "Add water, keep it vented"],
        ["Starting an engine", "Only models rated for it", "Yes, if it's a starting battery", "Yes, if it's a starting battery"],
    ]) + "<ul><li><b>Pick LiFePO4 if</b> you'll cycle it every week: RV living, solar, trolling. It wins on weight, usable energy and cost over its life.</li>"
        "<li><b>Pick AGM if</b> it sits on a charger most of the year, has to charge in the cold, or starts an engine.</li>"
        "<li><b>Pick flooded if</b> the lowest price today is all that matters and you don't mind topping up the water.</li></ul>"
        "<p class='muted'>Lead-acid prices, weights and cycle counts are typical planning figures. We only track LiFePO4 prices.</p>")


for _g in GUIDES[D12]:
    if _g["slug"] == "lifepo4-vs-lead-acid-cost":
        _g["title"] = f"LiFePO4 vs AGM vs Lead-Acid Battery: Cost, Weight and Life ({_Y})"
        _g["h1"] = "LiFePO4 vs AGM vs Lead-Acid: Which Costs Less in the End?"
        _g["blurb"] = "The three battery types side by side, then what a delivered kWh costs from each over its working life."
        _g["updated"] = "2026-12-28"
        _g["sections"] = [("LiFePO4, AGM and flooded lead-acid side by side", [_agm_section])] + list(_g["sections"])

for _g in GUIDES[D48]:
    if _g["slug"] == "golf-cart-batteries":
        _g["sections"] = [(h, [b.replace("A 36V pack. This site tracks 48V packs only",
                                         'A 36V pack, priced in <a href="/36v-vs-48v-golf-cart-battery/">36V vs 48V golf cart batteries</a>')
                               if isinstance(b, str) else b for b in bl]) for h, bl in _g["sections"]]

# ---------- 4 x 12V in series vs one 48V pack: the true cost (Dec 28, 2026) ----------
# Promised in the r/golfcarts thread (redd.it/1yw0w9v). Battery prices are the
# live catalog. The parts a string needs and a pack doesn't, and the charger,
# are LiTime's own store prices read by hand on the date below; they don't
# refresh, so re-read them with the Vatrer/Redodo hand prices. Discharge
# ratings come from GOLF_SPECS (build_sites.py) or from SERIES_SPECS, each
# read on the maker's product page; a battery with no rating on record is
# never picked, so the table can't print a rating nobody checked.
SERIES_CHECKED = "December 28, 2026"
SERIES_PARTS = {
    "cables": ("LiTime 4AWG 1.5ft battery cable set", 28.99, 2, "https://www.litime.com/products/litime-4awg-battery-cable-set"),
    "balancer": ("LiTime Battery Balancer (24V, 36V and 48V banks)", 72.99, 1,
                 "https://www.litime.com/products/litime-48v-battery-balancer-for-24v-36v-48v-battery-bank"),
    "charger": ("LiTime 48V (58.4V) 18A LiFePO4 charger", 169.99, 1, "https://www.litime.com/products/48v-18a-lifepo4-battery-charger"),
}
# url -> (continuous discharge in amps, the maker's wording, allows 4 in series?)
SERIES_SPECS = {
    "https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-iron-phosphate-battery-with-bluetooth-and-low-temperature-protection":
        (100, "100A BMS; supports 4S4P", True),
    "https://www.redodopower.com/products/redodo-51-2v-100ah-lithium-solar-battery":
        (100, "100A max. continuous discharge", None),
}


def _amps(p):
    s = SERIES_SPECS.get(p["url"].split("?")[0])
    if s:
        return s[0], s[1]
    g = H["GOLF_SPECS"].get(p["url"].split("?")[0])
    mt = g and re.match(r"(\d+)A", g[0])
    return (int(mt.group(1)), g[0]) if mt else (None, None)


def _charger_included(p):
    g = H["GOLF_SPECS"].get(p["url"].split("?")[0])
    return bool(g and g[1].startswith("Yes"))


def _string_pick():
    """Cheapest in-stock 12V 100Ah whose maker states both a rating and 4S."""
    ok = [p for p in rows("12v", 95, 105) if (SERIES_SPECS.get(p["url"].split("?")[0]) or (0, 0, False))[2]]
    return ok[0] if ok else None


def _native_picks():
    """The cheapest native 48V 100Ah, the cheapest golf cart edition, and the
    cheapest golf pack rated 200A or more, each with a rating on record."""
    rated = [p for p in rows("48v", 95, 110) if _amps(p)[0]]
    golf = [p for p in rated if re.search(r"golf", p["title"], re.I)]
    strong = [p for p in golf if _amps(p)[0] >= 200]
    out = []
    for label, pool in (("One native 48V 100Ah pack", rated), ("Native 48V golf cart pack", golf),
                        ("Golf cart pack rated 200A or more", strong)):
        p = min(pool, key=lambda p: (p["price"], p["title"])) if pool else None
        if p and p["url"] not in (q["url"] for _, q in out):
            out.append((label, p))
    return out


def _parts_cost():
    c, b = SERIES_PARTS["cables"], SERIES_PARTS["balancer"]
    return c[1] * c[2] + b[1] * b[2]


@priced
def series_true_cost():
    s = _string_pick()
    natives = _native_picks()
    if not s or not natives:
        return ""
    charger = SERIES_PARTS["charger"][1]
    parts = _parts_cost()
    body, totals = [], {}

    def row(label, bat, n, extra, chg, amps):
        cost = bat["price"] * n
        wh = bat["wh"] * n
        total = cost + extra + chg
        totals[label] = (total, wh, cost)
        body.append([f"<b>{label}</b>", f"{name(bat)}" + (f" × {n}" if n > 1 else ""),
                     f'<span class="pricedata">{m(cost)}<br>${cost / wh:.3f}/Wh</span>',
                     f'<span class="pricedata">{m(extra)}</span>' if extra else "None needed",
                     "Comes with one" if not chg else f'<span class="pricedata">{m(chg)}</span>',
                     f'<span class="pricedata"><b>{m(total)}</b><br>${total / wh:.3f}/Wh</span>',
                     amps])

    sa, sw = _amps(s)
    row("Four 12V 100Ah in series", s, 4, parts, charger, f"{sa}A, the rating of one battery ({sw}, maker's page)")
    for label, p in natives:
        a, w = _amps(p)
        row(label, p, 1, 0, 0 if _charger_included(p) else charger, f"{a}A ({w}, maker's page)" if w != f"{a}A" else f"{a}A (maker's page)")

    st_total, st_wh, st_cost = totals["Four 12V 100Ah in series"]
    nat_label, nat = min(((k, v) for k, v in totals.items() if k != "Four 12V 100Ah in series"), key=lambda kv: kv[1][0])
    nat_p = dict(natives)[nat_label]
    cheapest_sticker = min(((k, v) for k, v in totals.items() if k != "Four 12V 100Ah in series"), key=lambda kv: kv[1][2] / kv[1][1])
    sticker_gap = cheapest_sticker[1][2] / cheapest_sticker[1][1] - st_cost / st_wh
    if sticker_gap > 0:
        sticker_line = (f"On sticker price per Wh the string wins today: <span class=\"pricedata\">${st_cost / st_wh:.3f}/Wh against "
                        f"${cheapest_sticker[1][2] / cheapest_sticker[1][1]:.3f}/Wh</span> for the cheapest native pack. ")
    else:
        sticker_line = (f"Today the string doesn't even win on sticker price: four batteries cost <span class=\"pricedata\">${st_cost / st_wh:.3f}/Wh "
                        f"against ${cheapest_sticker[1][2] / cheapest_sticker[1][1]:.3f}/Wh</span> for the cheapest native pack, "
                        "though a sale on either side can flip that. ")
    gap = st_total - nat[0]
    true_line = (f"Counting the parts and the charger, the string comes to <span class=\"pricedata\">{m(st_total)}</span> against "
                 f"<span class=\"pricedata\">{m(nat[0])}</span> for the {name(nat_p)}, "
                 + (f'<span class="pricedata">{d0(gap)} more</span>.' if gap > 0 else f'<span class="pricedata">{d0(gap)} less</span>.'))
    drift = st_total / (st_wh * .85)
    best = st_cost + SERIES_PARTS["balancer"][1] + charger
    c_, b_, g_ = SERIES_PARTS["cables"], SERIES_PARTS["balancer"], SERIES_PARTS["charger"]
    src = (f"<p class='note'>Battery prices and $/Wh: this site's live catalog, maker stores only, refreshed with every table. "
           f"Parts, read on LiTime's own store on {SERIES_CHECKED} (they don't refresh): <a href=\"{c_[3]}\" rel=\"nofollow noopener\">{c_[0]}</a>, "
           f"${c_[1]:.2f} a set of one red and one black wire, two sets for the three short links a 4S string needs; "
           f"<a href=\"{b_[3]}\" rel=\"nofollow noopener\">{b_[0]}</a>, ${b_[1]:.2f}; "
           f"<a href=\"{g_[3]}\" rel=\"nofollow noopener\">{g_[0]}</a>, ${g_[1]:.2f}. Cheaper generic cables and equalizers exist; "
           "the range discussed in the thread for cables plus an equalizer was roughly $40 to $90 combined, an estimate range, not a price we checked listing by listing. "
           f"Discharge ratings: each battery's own product page, read {SERIES_CHECKED} or on the date in the <a href=\"/golf-cart-batteries/\">golf cart batteries</a> table. "
           "The main cables from the battery to the cart are left out of every row, because every setup needs them. "
           "The first native row is the cheapest rated 48V 100Ah of any kind and may be sold for solar storage, so check that its maker approves cart use.</p>")
    return ("<p>The cheapest 12V 100Ah battery whose maker states a discharge rating and allows four in series, "
            "against the cheapest native 48V packs with a published rating, at today's prices:</p>"
            + table(["Setup", "Battery", "Batteries alone", "Extra parts (cables, balancer)", "58.4V LiFePO4 charger",
                     "True cost", "Continuous discharge limit"], body, (2, 3, 4, 5), win=list(totals).index(nat_label))
            + src
            + f"<p><b>What the table says today.</b> {sticker_line}{true_line} "
            "The string also has to be looked after (see the usable capacity section below), and if its batteries drift apart the way some owners report, "
            f"so that it gives about 85% of its label, the string's true cost rises from <span class=\"pricedata\">${st_total / st_wh:.3f} to ${drift:.3f}</span> per Wh.</p>"
            + f"<p class='note'>The string's best case, with cables you already own and the balancer still fitted: <span class=\"pricedata\">{m(best)}</span>"
            + (f", against <span class=\"pricedata\">{m(totals['Native 48V golf cart pack'][0])}</span> for the cheapest golf cart edition pack with the charger added"
               if "Native 48V golf cart pack" in totals else "") + ".</p>")


def series_bms_note():
    natives = _native_picks()
    strong = [p for label, p in natives if label.startswith("Golf cart pack rated")]
    s = (f"Of the native packs above, only the {name(strong[0])} is rated over 100A continuous; the rest are 100A packs too, so "
         "\"native\" alone doesn't buy you current. Read the rating, not the format.") if strong else \
        "None of the native 100Ah-class packs you can order today with a published rating is rated over 100A, so \"native\" alone doesn't buy you current."
    return ("<p>A series string carries one current through every battery, so the whole string can only deliver what one battery's BMS allows. "
            "Four 100A batteries make a 100A string at 48V, not a 400A one, and when any one BMS trips, the cart stops. "
            "A typical 12V 100Ah battery is rated about 100A continuous, as the one in the table is; check your exact model's page. "
            f"{s} A stock cart can pull about 150 to 160A on a hard start, by the forum figure the calculator above uses, so a 100A pack of either kind "
            "needs the controller's current limit set to match it.</p>")


SERIES_SECTIONS = [
    ("Four 12V batteries in series vs one 48V pack: the true cost", [series_true_cost]),
    ("The discharge limit: one battery's BMS sets the whole string", [series_bms_note]),
    ("Usable capacity: why a string can give less than its label", [
        "<p>Each 12V battery's BMS balances the cells inside it, but nothing inside the batteries balances one battery against the next. "
        "Over months they settle at slightly different states of charge. The lowest one reaches empty first and its BMS cuts the string off, "
        "while the others still hold charge; on the way up, the highest one reaches full first and stops the charge. "
        "Owners running strings report this costing a noticeable share of capacity in bad cases, around 85% of the label in one report in the thread below. "
        "That is an owner's report, not a measurement we made, and a well-matched, well-maintained string can do much better.</p>",
        "<p>The fix is maintenance: an active balancer across the four batteries (LiTime says its unit works until the batteries are within 10mV of each other, "
        "at up to 10A), plus a full individual charge of each battery with a 12V LiFePO4 charger every few months or whenever range sags. "
        "A native 48V pack does that balancing inside one case with one BMS, which is the babysitting you are paying to skip. "
        "The routine is the same one on our sister site's <a href=\"https://12vlifepo4battery.com/12v-lifepo4-series-parallel-guide/\">12V series and parallel guide</a>.</p>",
    ]),
    ("The charger: neither setup can keep a lead-acid charger", [
        "<p>A 48V LiFePO4 bank, four 12V batteries or one pack, charges to <b>58.4V</b> (3.65V per cell, 16 cells), with no equalize or desulfate stage. "
        "A lead-acid golf cart charger doesn't do that, so budget for a 58.4V LiFePO4 charger either way unless the pack comes with one. "
        "Your old 12V charger can't charge the string as a unit, though it is useful for the periodic one-battery-at-a-time top-up. "
        "Settings are in the <a href=\"/how-to-charge-48v-lifepo4-battery/\">48V LiFePO4 charging guide</a>.</p>",
    ]),
    ("The verdict: when the string pencils out", [
        "<p>The owners who answered our post on r/golfcarts reached the same place the table does. The string can look cheaper on sticker $/Wh, "
        "and for most cart owners it loses once the cables, the balancer, the 100A ceiling and the upkeep are counted. "
        "One commenter pointed out that battery makers don't recommend series strings for carts and said one golf cart battery brand stopped selling them. "
        "Check that your 12V model's maker allows four in series <i>and</i> cart use: Redodo's page for its 12V 100Ah Group 31 battery, for example, says it is "
        "\"not suitable for starter batteries or golf carts\" (<a href=\"https://www.redodopower.com/products/12v-100ah-lithium-battery\" rel=\"nofollow noopener\">Redodo product page</a>, read December 28, 2026).</p>",
        "<p><b>The string makes sense in a narrow case:</b> a stock or mild controller that never asks for more than one battery's rating, cables you already own, "
        "a balancer fitted from day one, and an owner who will actually do the individual charges. "
        "If you want an upgraded controller, hills with a full load, or no upkeep, buy one native pack and check its continuous rating first. "
        "The discussion: <a href=\"https://redd.it/1yw0w9v\" rel=\"nofollow noopener\" target=\"_blank\">r/golfcarts, December 28, 2026</a>.</p>",
    ]),
]

SERIES_FAQS = [
    ("Is it cheaper to use four 12V batteries instead of one 48V golf cart battery?",
     "Sometimes on sticker price, rarely on true cost. The string needs three short series cables and a 48V balancer that a single pack doesn't, "
     "and its continuous current is limited to one 12V battery's rating, often 100A. The live table on this page prices both with the parts included."),
    ("How many amps can four 12V lithium batteries in series deliver?",
     "No more than one of them. Series wiring puts the same current through every battery, so four 100A batteries make a 100A string at 48V."),
]

for _g in GUIDES[D48]:
    if _g["slug"] == "golf-cart-lithium-battery-calculator":
        _g["updated"] = "2026-12-28"
        _i = next(i for i, (h, _) in enumerate(_g["sections"]) if h == "Before you order")
        _g["sections"] = _g["sections"][:_i] + SERIES_SECTIONS + _g["sections"][_i:]
        _g["faqs"] = list(_g["faqs"]) + SERIES_FAQS

# ---------- Charging-settings cards by device brand (Dec 28, 2026) ----------
# Tier 1 item 3 of the Dec 28 community deep dive: what to type into THIS
# controller, charger, converter or inverter. Every value is quoted from the
# device maker's own manual, datasheet or support page, read on the date
# below; a value the maker doesn't publish says so instead of borrowing the
# generic profile. Values scaled to 24V/48V appear only where the manual
# itself gives them or states the multiply rule. Re-read when a manual
# revision changes (the version is printed in each source line).
CHARGE_CHECKED = "Dec 28, 2026"
NS = f"Not stated in the maker's published guidance (checked {CHARGE_CHECKED})"


def _src(*docs):
    return ("<p class='note'>Source" + ("s" if len(docs) > 1 else "") + f", read {CHARGE_CHECKED}: "
            + "; ".join(f'<a href="{u}" rel="nofollow noopener">{t}</a>' for t, u in docs) + ".</p>")


def card(title, cols, rows, sources, note=""):
    """One device card: a settings table, one column per nominal voltage.
    A row value that is a str spans every column."""
    head = "".join(f"<th>{c}</th>" for c in cols)
    body = "".join(f"<tr><td>{label}</td>" + (f"<td colspan='{len(cols)}'>{v}</td>" if isinstance(v, str) else "".join(f"<td>{x}</td>" for x in v)) + "</tr>"
                   for label, v in rows)
    return (f"<h3>{title}</h3><table><thead><tr><th>Setting</th>{head}</tr></thead><tbody>{body}</tbody></table>"
            + (f"<p>{note}</p>" if note else "") + _src(*sources))


def model_card(title, cols, rows, sources, note=""):
    """Inverter-chargers: one row per model, one column per setting."""
    head = "".join(f"<th>{c}</th>" for c in cols)
    body = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return (f"<h3>{title}</h3><table><thead><tr><th>Model</th>{head}</tr></thead><tbody>{body}</tbody></table>"
            + (f"<p>{note}</p>" if note else "") + _src(*sources))


_VIC_MPPT = [("Victron SmartSolar MPPT 100/30 and 100/50 manual, configuration and operation",
              "https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_100-30__100-50/en/configuration-and-settings.html"),
             ("Victron SmartSolar MPPT 150/35 and 150/45 manual, configuration",
              "https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_150-35__150-45/en/configuration-and-settings.html"),
             ("150/35 and 150/45 manual, operation (lithium batteries section)",
              "https://www.victronenergy.com/media/pg/Manual_SmartSolar_MPPT_150-35__150-45/en/operation.html")]
VICTRON_MPPT_CARD = card(
    "Victron SmartSolar MPPT (100/30, 100/50, 150/35, 150/45)",
    ["12V", "24V", "48V (150/35 and 150/45 only)"],
    [("LiFePO4 profile", "Rotary switch position 7, &quot;Lithium Iron Phosphate (LiFePo4) batteries&quot;. The VictronConnect preset name: " + NS + "."),
     ("Absorption", ["14.2V", "28.4V", "56.8V"]),
     ("Float", ["13.5V in the battery table; 13.2V in the manual's lithium section", "27.0V in the table; 26.4V in the lithium section",
                "54V in the table; 52.8V in the lithium section"]),
     ("Equalization", "Off. &quot;For the lithium battery preset, equalization is not available.&quot;"),
     ("Temperature compensation", "Off: 0 mV/&deg;C on the lithium preset."),
     ("36V banks", "The 150/35 and 150/45 can be set to 36V by hand; lithium values for 36V: " + NS + ".")],
    _VIC_MPPT,
    "Victron's manual gives two float figures for the same preset, so both are shown: the battery-type table says 13.5V, and the lithium section's "
    "&quot;default lithium (and recommended) settings&quot; say 14.2V absorption for 2 hours and 13.2V float, adding &quot;These settings are adjustable.&quot; "
    "Either is a float well under the absorption; if your battery maker states a float, use theirs. "
    "The low-temperature charge cut-off (default 5&deg;C) works only with a Smart Battery Sense or battery monitor on a VE.Smart network, and is off by default.")

VICTRON_BSC_CARD = card(
    "Victron Blue Smart IP65 and IP22 chargers",
    ["12V models", "24V models"],
    [("LiFePO4 profile", "&quot;Li-ion&quot; charge mode"),
     ("Absorption", ["14.2V", "28.4V"]),
     ("Float", "Disabled in Li-ion mode"),
     ("Storage", ["13.5V", "27.0V"]),
     ("Equalization", "Off. The Recondition stage is &quot;Disabled&quot; in Li-ion mode."),
     ("Temperature compensation", "Off: &quot;N/A for Li-ion&quot;.")],
    [("Victron Blue Smart IP65 Charger 120V manual, operation",
      "https://www.victronenergy.com/media/pg/Blue_Smart_IP65_Charger_120V_manual/en/operation---bsc---psc.html"),
     ("Blue Smart IP22 Charger 120V manual, operation",
      "https://www.victronenergy.com/media/pg/Blue_Smart_IP22_Charger_120V_manual/en/operation---bsc---psc.html")],
    "The 230V manuals give the same Li-ion row. Victron's manuals also say the LiFePO4 charge current should not exceed about 0.5C, and to follow the battery maker's recommendations.")

_RENOGY_ROVER = [("Renogy Rover Li 20A/30A/40A manual, revision B3 (January 2026)",
                  "https://au.renogy.com/cdn/shop/files/RNG-CTRL-RVR20_30_40_Rover_Li_Series__UM_B3.pdf"),
                 ("Rover 60A manual, version A5 (April 15, 2025)", "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/RVR60-Manual.pdf"),
                 ("Rover 100A manual, version A5 (April 15, 2025)",
                  "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/RNG-CTRL-RVR100-Manual_482f1ac8-befb-4e9c-b2ef-2ebad086477c.pdf"),
                 ("Rover Elite 20A/40A manual, version 1.1",
                  "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/RVRE2040-Manual_bcc72d96-e008-4030-b3ea-deb256302b8b.pdf")]
RENOGY_ROVER_CARD = card(
    "Renogy Rover MPPT (Rover Li 20 to 40A, Rover 60A and 100A, Rover Elite 20A and 40A)",
    ["12V", "24V", "36V (60A, 100A)", "48V (60A, 100A)"],
    [("LiFePO4 profile", "Battery type &quot;Li&quot; (LFP). Set the nominal voltage by hand: lithium mode has no auto-detect."),
     ("Boost (absorption)", ["14.4V", "28.8V (Rover Li, 60A, 100A: the manuals say double). Rover Elite 20A and 40A: " + NS,
                             "43.2V (triple, per the 60A and 100A manuals)", "57.6V (quadruple, per the 60A and 100A manuals)"]),
     ("Float", "None in Li mode (the manuals print a dash)"),
     ("Equalization", "None in Li mode (dash). In User mode, Renogy says: &quot;If no equalization is required, set it to the same voltage as Boost.&quot;"),
     ("Temperature compensation", "Off on the Rover Li, 60A and Elite (&quot;Lithium: 0mV / &deg;C / 2V; no compensation&quot;; &quot;Lithium batteries do not have temperature compensation&quot;). Rover 100A: " + NS + ".")],
    _RENOGY_ROVER,
    "Boost return is 13.2V on the 12V setting. Renogy's Rover Li manual also says not to fit the temperature sensor to a LiFePO4 battery that has its own BMS. "
    "The Rover Elite 60A (12 to 48V) is different again: boost 14.4V and boost return 14.0V, times 1, 2, 3 or 4 for 12, 24, 36 or 48V, by its June 2024 manual.")

RENOGY_WANDERER_CARD = card(
    "Renogy Wanderer PWM (Wanderer Li 30A, Wanderer 10A)",
    ["12V", "24V (Wanderer 10A only)"],
    [("LiFePO4 profile", "Battery type &quot;LI&quot; (LFP), programmed for a 12.8V battery"),
     ("Boost (absorption)", ["14.2V", NS + "; the 10A can be set to a 24V lithium bank, but its manual gives no 24V value or multiply rule"]),
     ("Float", "None in LI mode (dash)"),
     ("Equalization", "None in LI mode (dash)"),
     ("Temperature compensation", NS + ". The Wanderer Li 30A spec table lists -3mV/&deg;C/2V without saying whether it applies in LI mode.")],
    [("Renogy Wanderer Li 30A manual, version 1.1",
      "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/WND30-LI-Manual_e7a63040-f7ab-425e-a3e7-9d1e9b1f3f3c.pdf"),
     ("Wanderer 10A manual, version A4 (March 17, 2025)", "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/WND10-Manual.pdf")],
    "Both manuals say to set the parameters to the battery maker's suggestions if the defaults don't match your battery.")

_EG4 = [("EG4 3000EHV-48 manual v1.3.6", "https://eg4electronics.com/wp-content/uploads/2024/04/EG4-3000EHV-48-V2-Manual.pdf"),
        ("EG4 6000XP manual v1.7.3", "https://eg4electronics.com/wp-content/uploads/2024/04/EG4-6000XP-Manual.pdf"),
        ("EG4 12000XP manual v1.2.3", "https://eg4electronics.com/wp-content/uploads/2024/09/EG4-12000XP-Manual.pdf"),
        ("EG4 18kPV manual v2.7.6", "https://eg4electronics.com/wp-content/uploads/2024/04/EG4-18KPV-12LV-Manual-1.pdf"),
        ("EG4 12kPV and 18kPV menu map v1.0", "https://eg4electronics.com/wp-content/uploads/2024/09/EG4-12kPV-and-18kPV-Menu-Map.pdf")]
EG4_CARD = model_card(
    "EG4 inverter-chargers (48V)",
    ["LiFePO4 setting", "Absorption (bulk)", "Float", "Equalization", "Temperature compensation"],
    [["3000EHV-48", "Program 05: &quot;Li4&quot; (EG4 protocol) with comms; &quot;USE&quot; (user-defined) for lithium without comms",
      "Program 26. Without comms, EG4 says: &quot;Set Charging Voltage (CV) to Max charging voltage of BMS-0.5V&quot;. Default 56.4V, range 48.0 to 62.0V",
      "Program 27. Without comms: &quot;Set floating charging voltage as C.V voltage.&quot; Default 54.0V", "Program 33: disabled by default; leave it disabled", NS],
     ["6000XP", "Setting 3: lithium, then the battery brand code (0 EG4, 2 Pylon, 6 LuxPower, 8 Dyness). No user-defined lithium type",
      "Setting 7 is labelled lead-acid only: default 56.4V, range 50.0 to 59.0V. Lithium without comms: " + NS,
      "Setting 8, lead-acid only: default 54.0V", NS, NS],
     ["12000XP", "Lithium with comms; without the comms cable the inverter runs on voltage (&quot;lithium battery in lead-acid mode&quot;)",
      "Lead-acid charge voltage: default 57.4V, range 50 to 59V", "Lead-acid float: default 54.0V, range 50 to 58V",
      "&quot;When using lithium batteries in lead acid mode, set to 0&quot; (voltage, period and time)", NS],
     ["18kPV", "Lithium with comms; &quot;Select the 'Lead-Acid' setting if the lithium battery cannot communicate with the inverter&quot;",
      "Absorb voltage: &quot;Follow the battery manufacturer's recommendation.&quot; Default: " + NS, "Float voltage: same instruction. Default: " + NS,
      NS, NS + " (an optional lead-acid temperature sensor exists)"]],
    _EG4,
    "No EG4 inverter manual we read gives a LiFePO4 voltage for running without comms; they point you to the battery maker's figures. "
    "For EG4's own batteries those are on the battery side: the LL-S 48V 100Ah manual recommends 56.2V (&plusmn;0.2V) bulk/absorb and 54V (&plusmn;0.2V) float "
    "(<a href=\"https://eg4electronics.com/wp-content/uploads/2024/04/EG4%C2%AE-LL-S-100AH-User-Manual.pdf\" rel=\"nofollow noopener\">LL-S user manual v2.3.5</a>).")

_GW = [("Growatt SPF 3500/5000 ES manual v4.0", "https://en.growatt.com/upload/file/SPF_3500-5000_ES_User_Manual_EN_202109.pdf"),
       ("Growatt SPF 3000TL LVM manual v4.0", "https://en.growatt.com/upload/file/SPF_3000TL_LVM_User_Manual_EN_202109.pdf"),
       ("Growatt SPF 4000 to 12000T DVM(-MPV) manual v1.1", "https://us.growatt.com/upload/file/SPF_4000-12000_DVM-MPV_User_Manual_EN_202212.pdf")]
GROWATT_CARD = model_card(
    "Growatt off-grid inverter-chargers (24V and 48V)",
    ["LiFePO4 setting", "Absorption (C.V., program 19)", "Float (program 20)", "Equalization", "Temperature compensation"],
    [["SPF 3500 ES, SPF 5000 ES (48V)", "Program 05: &quot;LI&quot; only with BMS comms; &quot;US2&quot; (User-Defined 2) for lithium without comms",
      "Default 56.4V, settable 48.0 to 58.4V. For US2, Growatt recommends programs 19 and 20 at the same value, the battery's full-charge voltage",
      "Default 54.0V, settable 48.0 to 58.4V; set equal to program 19 on US2", "Program 43: disabled by default; leave it disabled", NS],
     ["SPF 3000TL LVM-24P (24V)", "Same as above", "Default 28.2V, settable 24.0 to 29.2V; same US2 advice",
      "Default 27.0V, settable 24.0 to 29.2V; set equal to program 19 on US2", "Program 43: disabled by default", NS],
     ["SPF 3000TL LVM-48P (48V)", "Same as above", "Default 56.4V, settable 48.0 to 58.4V; same US2 advice",
      "Default 54.0V, settable 48.0 to 58.4V", "Program 43: disabled by default", NS],
     ["SPF 4000 to 12000T DVM and DVM-MPV (48V)", "Program 05: Lithium only with BMS comms; US2 for lithium without comms",
      "Default 56.4V, settable 48.0 to 58.4V (this manual does not repeat the set-19-equal-to-20 advice)", "Default 54.0V, settable 48.0 to 58.4V",
      "Program 23: disabled by default", NS]],
    _GW,
    "Growatt's manuals give settable ranges and defaults, not a LiFePO4 voltage: on US2, enter the battery maker's full-charge voltage. "
    "Growatt says the inverter stops charging when the battery reaches that setting. We found no Growatt 12V off-grid model in its English manuals.")

# RV converters. WFCO's site refused our fetches, so its FAQ and auto-detect
# pages were read in the Internet Archive's copy of WFCO's own URLs, and two
# manuals in the copies Forest River hosts; each source line says which.
_W_FAQ = ("WFCO FAQ (wfcotech.com, read in the Internet Archive copy of February 13, 2026)", "https://web.archive.org/web/20260213/https://www.wfcotech.com/support/faq/")
_W_AD = ("WFCO Auto-Detect Lithium Solutions page (Internet Archive copy, 2026)", "https://web.archive.org/web/2026/https://www.wfcotech.com/auto-detect/")
_W_8900 = ("WFCO WF-8900-MBA-AD Series manual, rev 7/24", "https://www.wfcotech.com/wp-content/uploads/2024/08/NEW_8900_MBA_AD_SERIES_Manual_7-24.pdf")
_W_9800 = ("WFCO WF-9800-AD manual, rev 7/24 (Forest River's copy)",
           "https://forestriverinc.com/files/Component-Manuals/Electrical/WFCO%20-%20Power%20Converter%20Model%20WF-9800-AD%20Series%20Operators%20Manual.pdf")
_W_8900AD = ("WFCO WF-8900-AD-MBA operator's manual (Forest River's copy)",
             "https://forestriverinc.com/files/Component-Manuals/Electrical/WFCO%20-%20Power%20Converter%20Model%20WF-8900%20-AD%20Series%20Operator%20Manual.pdf")
_W_LIS = ("WFCO WF-9800LiS manual", "https://www.wfcotech.com/wp-content/uploads/2022/11/WF-9800LiS-Converter-Series-Manual.pdf")
_P_9300 = ("Progressive Dynamics PD9300 manual (last modified 10/27/26)", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/PD9300/PD9300-Manual-English.pdf")
_P_ALV = ("PD91xxALV two-stage lithium converter, rev 01222024", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/Technical-library/Two-stage-lithium.pdf")
_P_9200 = ("PD9100/9200 installation and operation guide", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/PD9100-9200-10953E-owners-manual-english.pdf")
_P_CW = ("PD Charge Wizard page", "https://www.progressivedyn.com/chargewizard/")
_P_FAQ = ("PD frequently asked questions", "https://www.progressivedyn.com/frequently-asked-questions/")
_P_4600 = ("PD4600 additional installation tips", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/Technical-library/Aditional-Tips-PD4600.pdf")
_P_4100 = ("PD4100 installation and operation guide", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/PD4100-English-manual.pdf")
_P_4045 = ("PD4045/PD4060 setting to lithium", "https://www.progressivedyn.com/wp-content/uploads/Support/manuals/Technical-library/PD4045-4060-Setting-to-Lithium.pdf")
_P_TS = ("PD power converter troubleshooting guide", "https://www.progressivedyn.com/service/troubleshooting-guides/power-converters/")
_P_REP = ("PD lithium converter replacement units", "https://www.progressivedyn.com/lithium-converter-replacement-units/")

CONVERTER_COLS = ["Lithium setting", "Charge (absorption)", "After the charge", "Equalization", "Temperature compensation"]
WFCO_CARD = model_card(
    "WFCO converters (12V)", CONVERTER_COLS,
    [["WF-8900-AD, WF-9800-AD, WF-8900-MBA-AD (Auto-Detect)",
      "&quot;Lithium Two-Stage Smart Charging&quot;, picked automatically: no switch. Blue LED = lithium profile, green = lead-acid",
      "14.6V, for one to four hours", "13.6V &quot;power mode&quot;, held until AC power is cycled. A separate lithium float: " + NS, NS, NS],
     ["WF-9800LiS series (discontinued)", "Lithium by a jumper across the two WAGO connectors, or a remote SPST switch (closed = lithium)",
      "About 14.6V, for one to four hours", "13.6V until power is cycled", NS, NS]],
    [_W_8900, _W_9800, _W_FAQ, _W_AD, _W_LIS],
    "WFCO says Auto-Detect is now standard on all its converters and that there is no manual override: asked whether a converter can be forced into bulk, its FAQ answers "
    "&quot;No, there is no means or need to do so.&quot; It lists its LiS models as discontinued.")

PD_CARD = model_card(
    "Progressive Dynamics converters (12V)", CONVERTER_COLS,
    [["PD9300", "Selectable: hold the button 3 seconds or more with the supplied tool until the LED shows blue (lithium). Factory default is green (flooded lead-acid)",
      "14.4V boost", "13.6V storage once current stays under 3A for an hour or 8 hours pass; back to boost below 13.3V; a 14.4V refresh for 1 hour after 21 days in storage",
      "No equalize stage in the lithium profile (the AGM profile has one)", NS],
     ["PD91xxALV (lithium only)", "Fixed lithium model; the optional pendant forces charge mode (press up to 3 seconds) or idle (hold over 3 seconds)",
      "14.4V, at least 1 hour and up to 8", "13.6V idle; charge re-runs every 3 weeks, or when the battery falls below 90% static charge", NS, NS],
     ["PD4600 (LI jumper), PD4100 (output mode switch ON), PD4045 and PD4060 (lithium switch)", "Jumper or switch to the lithium position",
      "Single stage: 14.6V on units built before January 2023, 14.4V after", "Stays at the charge voltage (single stage)", NS, NS],
     ["PD9200 with Charge Wizard (lead-acid charger)", "No lithium mode. PD: &quot;It is not directly compatible. But can be used manually&quot; with the pendant",
      "14.4V boost when the battery is low; the pendant gives 14.4V for 4 hours (PD suggests once a month for lithium)", "13.6V normal; 13.2V storage after 30 hours unused",
      "Automatic in storage mode: 14.4V for 15 minutes every 21 hours. The documents we read give no way to turn it off", NS]],
    [_P_9300, _P_ALV, _P_4600, _P_4100, _P_4045, _P_9200, _P_CW, _P_FAQ],
    "PD explains its move to 14.4V in its PD9300 lithium profile note: 14.6V is the optimum for LFP, but many battery makers now specify less, and PD tested at 14.4V. "
    "If your battery's manual asks for 14.6V, the older single-stage units and WFCO give it; the PD9300 and ALV give 14.4V.")

CONVERTER_DIAG = (
    "<table><thead><tr><th>Symptom</th><th>Test</th><th>Fix</th></tr></thead><tbody>"
    "<tr><td><b>WFCO Auto-Detect converter seems stuck on the lead-acid profile:</b> the lithium battery never sees more than about 13.6V. "
    "<i>Community-reported:</i> RV owners describe it as &quot;13.6V forever&quot; or &quot;charges 10 seconds then standby&quot;.</td>"
    "<td>Read the LED first: on the WF-9800-AD and WF-8900-MBA-AD, blue means the lithium profile, green lead-acid, red bulk charge. "
    "A 13.6V reading alone proves nothing: WFCO's FAQ says 13.6V is the lead-acid absorb voltage <i>and</i> the lithium &quot;power mode&quot; voltage, "
    "and a lithium battery at 13.6V is &quot;usually fully charged&quot;. Then give it a chance to detect: WFCO says to discharge enough capacity for the converter to go into charge mode, "
    "and that Auto-Detect watches the current at the end of every charge cycle. In charge mode a lithium-profile unit goes to 14.6V.</td>"
    "<td>Remove what WFCO says disrupts detection: solar charging with no solar disconnect, high-current loads during bulk, long or thin battery wiring, "
    "and batteries with a higher operating voltage. A misdetection is not permanent; WFCO says the converter detects again on the next charge cycle. "
    "Auto-Detect units have no lithium switch or override. If it keeps choosing lead-acid: (1) replace the converter section with a lithium one: "
    "Progressive Dynamics sells lithium replacement sections for PD and WFCO wall-mount units, no higher in DC amps than the unit you have; "
    "(2) or leave the converter alone and charge the house battery with a separate LiFePO4 charger, such as the Victron Blue Smart Li-ion mode above. "
    "That second route is a general option, not one WFCO or PD documents. WFCO's support line is 574-294-8997.</td></tr>"
    "<tr><td><b>Is the converter working at all?</b> Any converter, before blaming the battery.</td>"
    "<td>Measure the converter output with the battery disconnected and no DC load, with 105 to 130V AC in. "
    "WFCO: disconnect the battery cables and read the converter's output on them: 13.6 to 14.6V on the WF-8900-AD-MBA, 13.6 to 14.4V (&plusmn;0.2) no-load on the WF-9800-AD and WF-8900-MBA-AD. "
    "PD: disconnect the negative battery wire at the converter and read its terminals: 13.6V, or 14.6V on lithium models, &plusmn;0.3V (PD lithium units built after January 2023 run at 14.4V).</td>"
    "<td>Inside the range: the converter is fine, so look at the battery's BMS (for example a cold-weather charge block) and the wiring. "
    "Outside it: the converter or its fuse is faulty; check the reverse-battery fuses, then contact the maker.</td></tr>"
    "<tr><td><b>A big lithium bank never seems to finish charging</b> on a WFCO.</td>"
    "<td>WFCO's lithium bulk stage runs one to four hours, then drops to 13.6V until AC power is cycled.</td>"
    "<td>WFCO: if your bank needs more than four hours (it names banks over 200Ah), &quot;a simple cycling of power will reset the timers.&quot;</td></tr>"
    "<tr><td><b>Voltage reads in the high 12V range while charging.</b></td>"
    "<td>Check what is running. WFCO: &quot;due to the high amperage draw, you may only see voltages in the high 12 VDC range&quot;.</td>"
    "<td>Normal under heavy load. Read the voltage again with loads off.</td></tr>"
    "<tr><td><b>PD9200 with a Charge Wizard and a lithium battery</b> rarely charges past 13.6V.</td>"
    "<td>PD says the PD9200 is not directly compatible with lithium and will not boost it automatically.</td>"
    "<td>Press the pendant button: 14.4V for 4 hours, about once a month (PD). For hands-off lithium charging PD offers the PD9300 (blue profile) and the lithium-only ALV models.</td></tr>"
    "<tr><td><b>PD lithium converter sits at 13.6V</b> on shore power.</td>"
    "<td>PD: a large bank, a high current demand, or another charging source such as an alternator or solar affects the Charge Wizard, and on AC power it stays in idle mode.</td>"
    "<td>Press the pendant for up to 3 seconds to force charge mode (PD91xxALV).</td></tr>"
    "<tr><td><b>Older PD4xxx still charges at lead-acid voltage</b> after a lithium swap.</td>"
    "<td>Look for the lithium jumper or switch (LI position on the PD4600, output mode ON on the PD4100, lithium switch on the PD4045/4060).</td>"
    "<td>Move it to lithium: 14.4V on units built after January 2023, 14.6V before.</td></tr>"
    "</tbody></table>"
    + _src(_W_FAQ, _W_9800, _W_8900, _W_8900AD, _P_TS, _P_FAQ, _P_ALV, _P_4600, _P_4100, _P_4045, _P_REP))

# Alternator / DC-DC. Ratios are the makers' own; bank sizes use Renogy's
# 0.2C to 0.3C rule, labelled as Renogy's rule of thumb wherever it appears.
_V_ORION = ("Victron Orion-Tr Smart DC-DC isolated manual, rev 15 (11/2026)",
            "https://www.victronenergy.com/upload/documents/Orion-Tr_Smart_DC-DC_Charger_-_Isolated/34439-Orion-Tr_Smart_DC-DC_Charger-pdf-en.pdf")
_V_XS = ("Victron Orion XS 12/12-50A manual, rev 12 (09/2026)",
         "https://www.victronenergy.com/upload/documents/Orion_XS_12-12-50A_DC-DC_battery_charger/124067-Orion_XS_DC-DC_battery_charger-pdf-en.pdf")
_R_20 = ("Renogy 12V 20A DC-DC charger FAQ", "https://www.renogy.com/pages/12v-20a-dc-to-dc-on-board-battery-charger-faq")
_R_60 = ("Renogy REGO 12V 60A DC-DC charger FAQ", "https://www.renogy.com/pages/rego-12v-60a-dc-dc-battery-charger-faq")
_R_3050 = ("Renogy 30A/50A DC-DC with MPPT manual, revision B1 (February 2023)", "https://cdn.shopify.com/s/files/1/0631/0137/0483/files/RBC3050D1S-Manual.pdf?v=1752037986")
_R_RULE = ("Renogy, What Is a DC to DC Battery Charger (modified May 27, 2026)", "https://au.renogy.com/blogs/buyers-guide/what-is-dc-to-dc-battery-charger")
_S_1240 = ("Sterling BB1240 handbook", "http://www.sterling-power-usa.com/library/BB1240_manual.pdf")
_S_1270 = ("Sterling BB1270 handbook", "http://www.sterling-power-usa.com/library/BB1270_manual.pdf")
_S_WS = ("Sterling BBWS1225 product page", "https://sterling-power.com/products/bbws1225-25a")

DCDC_TABLE = (
    "<table><thead><tr><th>DC-DC charger</th><th>What it draws from the alternator</th><th>Alternator the maker asks for</th><th>Lithium bank it suits</th></tr></thead><tbody>"
    "<tr><td>Renogy 20A</td><td>300W maximum input; amps not stated</td><td>At least 1.5 times the charger: 30A or more (Renogy FAQ)</td><td>Renogy's example: a 100Ah bank (100Ah &times; 0.2 = 20A)</td></tr>"
    "<tr><td>Renogy 30A with MPPT (RBC30D1S)</td><td>Not stated in amps</td><td>45 to 60A (manual's example, 1.5 to 2 times the charger)</td><td>About 100 to 150Ah by Renogy's 0.2C to 0.3C rule of thumb</td></tr>"
    "<tr><td>Renogy 50A with MPPT (RBC50D1S)</td><td>Up to 50A from one input; 660W maximum from the alternator</td><td>75 to 100A (manual's example)</td><td>About 170 to 250Ah by the same rule of thumb; Renogy's own example puts a 200Ah bank on a 40A or 50A charger</td></tr>"
    "<tr><td>Renogy REGO 60A</td><td>Not stated</td><td>At least 1.5 times the charger: 90A or more (Renogy FAQ)</td><td>" + NS + "</td></tr>"
    "<tr><td>Sterling BB1240</td><td>42A at 13.68V (about 575W)</td><td>50A or more (Sterling)</td><td>" + NS + "</td></tr>"
    "<tr><td>Sterling BBWS1225 (25A or 40A input)</td><td>Up to 26A or up to 42A</td><td>60A or more (Sterling)</td><td>" + NS + "</td></tr>"
    "<tr><td>Sterling BB1270</td><td>70A rated input</td><td>90A or more (Sterling)</td><td>" + NS + "</td></tr>"
    "<tr><td>Victron Orion-Tr Smart 12/12-30</td><td>About 35A at full output (Victron)</td><td>No fixed ratio. Victron: compare the alternator's continuous rating at idle and when hot with the input current of all chargers plus the vehicle's other loads</td><td>" + NS + "</td></tr>"
    "<tr><td>Victron Orion XS 12/12-50A</td><td>Input current limit adjustable from 1 to 50A</td><td>No fixed ratio; set the input limit &quot;to avoid overloading an alternator&quot; (Victron)</td><td>" + NS + "</td></tr>"
    "</tbody></table>"
    + _src(_R_20, _R_3050, _R_60, _R_RULE, _S_1240, _S_WS, _S_1270, _V_ORION, _V_XS))

CHARGE_12V_SECTIONS = [
    ("Settings by device: what to type into your charger (checked Dec 28, 2026)", [
        "<p>The profile above is what the battery wants. This section is what to set on the device that delivers it, read from each device maker's own manual on December 28, 2026. "
        "Where a maker doesn't publish a value, the cell says so; we never fill it from a forum, a retailer listing or another blog. Two rules hold on every device: "
        "<b>equalization off</b> and <b>temperature compensation off</b> for LiFePO4. If your battery maker publishes its own numbers (the maker table above), they win over the device default.</p>",
        VICTRON_MPPT_CARD, VICTRON_BSC_CARD, RENOGY_ROVER_CARD, RENOGY_WANDERER_CARD,
        "<p>Inverter-chargers: EG4 and Growatt are mostly 48V, so their cards are on our sister site's "
        "<a href=\"https://48vlifepo4battery.com/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>, including Growatt's 24V SPF 3000TL LVM-24P.</p>",
    ]),
    ("RV converters: WFCO and Progressive Dynamics", [
        "<p>The converter is the charger most RV owners already have, and the one most likely to be wrong for lithium. Here is what each maker says its lithium mode does.</p>",
        WFCO_CARD, PD_CARD,
    ]),
    ("RV converter not charging your lithium battery? Symptom, test, fix", [
        "<p>Work down the table. Tests and fixes come from WFCO's and Progressive Dynamics' own manuals, FAQs and service pages; the one community report is labelled.</p>",
        CONVERTER_DIAG,
    ]),
    ("Alternator charging: DC-DC charger, alternator and bank size", [
        "<p>Never wire a lithium bank straight to the alternator. Victron's Orion manual says controlled charging &quot;will also protect the alternator in lithium systems where direct charging can overload the alternator "
        "due to the low impedance of the lithium battery.&quot; A DC-DC charger draws a fixed current, so the question is how big a charger your alternator can feed. "
        "Victron adds the number that sizes everything: &quot;At idle speed, alternator output can drop to roughly 50% of the rating, and a hot alternator reduces its output further.&quot; "
        "Here is what each DC-DC maker publishes.</p>",
        DCDC_TABLE,
        "<p><b>How to read it.</b> The alternator column is the makers' own rule: Renogy asks for an alternator at least 1.5 times the charger's rating, Sterling names a minimum per model, "
        "and Victron gives no ratio but tells you to check the alternator's idle and hot output against everything it feeds. The bank column uses Renogy's rule of thumb that "
        "&quot;a safe and effective charging rate is usually between 0.2C and 0.3C&quot;, which is a guide, not a limit: your battery's maximum charge current on its spec sheet is the real ceiling. "
        "The 50% idle figure is why a charger that is fine on the highway can overheat an alternator in traffic. "
        "Owners' rules of thumb (keep the total load under about 70% of the alternator's rating), the input-current math and fuse sizes are worked through on our "
        "<a href=\"/what-size-dc-dc-charger/\">DC-DC charger sizing page</a>.</p>",
    ]),
]

CHARGE_12V_FAQS = [
    ("What setting do I use on a Victron charger for a LiFePO4 battery?",
     "On a SmartSolar MPPT, rotary position 7 (LiFePO4): 14.2V absorption, float 13.5V by the battery table or 13.2V by the manual's lithium section, equalization unavailable, temperature compensation 0. "
     "On a Blue Smart charger, Li-ion mode: 14.2V (28.4V on 24V models), float disabled, storage 13.5V, recondition off. Read from Victron's manuals on December 28, 2026."),
    ("Why does my WFCO converter stay at 13.6V with a lithium battery?",
     "13.6V is the resting voltage of both of WFCO's profiles: lead-acid absorb and the lithium &quot;power mode&quot;. Check the LED (blue is lithium). "
     "If it shows the lead-acid profile, WFCO says to discharge the battery enough to start a charge mode and to remove solar without a disconnect and heavy loads during bulk; "
     "it re-detects on the next charge cycle. Auto-Detect units have no manual override, so if it keeps choosing lead-acid, replace the converter section with a lithium one or add a separate LiFePO4 charger."),
    ("What size alternator do I need for a DC-DC charger?",
     "Renogy asks for an alternator at least 1.5 times the charger's rating, so 30A or more for a 20A unit and 90A or more for its 60A unit. Sterling asks for 50A or more for its BB1240 and 90A or more for its BB1270. "
     "Victron gives no ratio and notes alternator output can drop to about 50% of its rating at idle."),
]

for _g in GUIDES[D12]:
    if _g["slug"] == "12v-lifepo4-charging-guide":
        _g["updated"] = "2026-12-28"
        _g["desc"] = ("How to charge a 12V LiFePO4 battery correctly: 14.2 to 14.6V absorption, no float requirement, no equalization. Device-by-device settings for Victron, Renogy, "
                      "WFCO and Progressive Dynamics from their manuals, an RV converter fix table, and DC-DC sizing.")
        _g["blurb"] = "The settings table, what to type into Victron, Renogy, WFCO and PD devices, the RV converter fix table, and DC-DC sizing from the makers."
        _i = next(i for i, (h, _) in enumerate(_g["sections"]) if h.startswith("Charge times"))
        _g["sections"] = _g["sections"][:_i] + CHARGE_12V_SECTIONS + _g["sections"][_i:]
        _g["faqs"] = list(_g["faqs"]) + CHARGE_12V_FAQS

CONTROLLERS_48V = model_card(
    "Solar charge controllers at 48V", ["LiFePO4 setting", "Absorption", "Float", "Equalization", "Temperature compensation"],
    [["Victron SmartSolar MPPT 150/35 and 150/45", "Rotary position 7, LiFePO4", "56.8V", "54V in the battery table; 52.8V in the manual's lithium section",
      "Not available on the lithium preset", "Off (0 mV/&deg;C)"],
     ["Renogy Rover 60A and 100A", "Battery type Li, 48V set by hand", "57.6V (14.4V times 4, per the manuals)", "None in Li mode", "None in Li mode",
      "Off on the Rover 60A; Rover 100A: " + NS]],
    [_VIC_MPPT[1], _VIC_MPPT[2], _RENOGY_ROVER[1], _RENOGY_ROVER[2]],
    "The 12V and 24V values for the same controllers, plus Victron's Blue Smart chargers and the RV converters, are on our sister site's "
    "<a href=\"https://12vlifepo4battery.com/12v-lifepo4-charging-guide/\">12V charging guide</a>.")

CHARGE_48V_SECTIONS = [
    ("Settings by device: EG4, Growatt and solar controllers (checked Dec 28, 2026)", [
        "<p>The tables above say what the battery wants; these say what to set on the inverter or controller that delivers it, read from each device maker's own manual on December 28, 2026. "
        "Where a maker publishes no value, the cell says so. If your battery talks to the inverter over CAN or RS485, pick the lithium protocol and the BMS sets the numbers; "
        "these settings are for running without comms. Keep <b>equalization off</b> either way. Both inverter brands below give lead-acid-style defaults and ranges, not a LiFePO4 number, "
        "so the value you type in comes from the battery maker's table above.</p>",
        EG4_CARD, GROWATT_CARD, CONTROLLERS_48V,
    ]),
]

CHARGE_48V_FAQS = [
    ("What settings do I use on an EG4 inverter with a non-EG4 lithium battery?",
     "With working comms, choose lithium and the battery's protocol. Without comms, the EG4 3000EHV-48 manual says to set battery type USE, charging voltage to the BMS's maximum charging voltage minus 0.5V, "
     "and float equal to that voltage, with equalization left disabled. The 12000XP and 18kPV run a non-communicating lithium battery in lead-acid mode; the 12000XP manual says to set equalization to 0. "
     "Read from EG4's manuals on December 28, 2026."),
    ("Which Growatt battery type do I choose for LiFePO4?",
     "LI only when the battery communicates with the inverter. Without comms, Growatt's SPF manuals say to choose US2 (User-Defined 2) and set programs 19 and 20 to the battery's full-charge voltage; "
     "equalization (program 43 on the SPF ES and LVM, 23 on the DVM) is disabled by default."),
]

for _g in GUIDES[D48]:
    if _g["slug"] == "how-to-charge-48v-lifepo4-battery":
        _g["updated"] = "2026-12-28"
        _i = next(i for i, (h, _) in enumerate(_g["sections"]) if h.startswith("15 cells or 16"))
        _g["sections"] = _g["sections"][:_i] + CHARGE_48V_SECTIONS + _g["sections"][_i:]
        _g["faqs"] = list(_g["faqs"]) + CHARGE_48V_FAQS

for _g in GUIDES[D24]:
    if _g["slug"] == "charging-24v-lifepo4-battery":
        _g["updated"] = "2026-12-28"
        _i = next(i for i, (h, _) in enumerate(_g["sections"]) if h == "The series-pair trap")
        _g["sections"] = _g["sections"][:_i] + [("What to set on your device", [
            "<p>Device-by-device settings, read from each maker's manual on December 28, 2026, are on our sister sites. The 24V values for Victron's SmartSolar MPPT and Blue Smart chargers "
            "and Renogy's Rover and Wanderer controllers are in the device cards of the <a href=\"https://12vlifepo4battery.com/12v-lifepo4-charging-guide/\">12V charging guide</a>. "
            "Growatt's 24V SPF 3000TL LVM-24P and the EG4 inverter-chargers are in the <a href=\"https://48vlifepo4battery.com/how-to-charge-48v-lifepo4-battery/\">48V charging guide</a>. "
            "Where a maker gives no 24V figure, those cards say so rather than doubling the 12V number for you.</p>"])] + _g["sections"][_i:]

# ---------- Tier 2 decision tables, batch 3 (Dec 28, 2026) ----------
# Items 5 to 10 of the Dec 28 community deep dive, all on the 12V site. Every
# runtime and nights figure is arithmetic on a sourced input and the site's one
# method (content_runtime_matrix: 12.8V nominal, 85% usable, 0.9 through a DC
# converter, 0.85 through an inverter), printed on the page next to the table.
# Maker figures carry their source and the date they were read; rules of thumb
# say so. Battery picks come from the live catalog at build time.
import content_runtime_matrix as RTM

T2_CHECKED = "Dec 29, 2026"


def _t2_src(*docs, label="Source"):
    return (f"<p class='note'>{label}{'s' if len(docs) > 1 else ''}, read {T2_CHECKED}: "
            + "; ".join(f'<a href="{u}" rel="nofollow noopener">{t}</a>' for t, u in docs) + ".</p>")


def _usable(ah_):
    return RTM.VOLTS * ah_ * RTM.USABLE


def _h(x):
    """Hours for a matrix cell: one decimal under 10, whole hours above."""
    return f"{x:.1f} h" if x < 10 else f"{x:,.0f} h"


# Item 7: the runtime matrix (battery-runtime-calculator)
RM_BANKS = [(100, 95, 105), (200, 195, 205), (300, 295, 305), (400, 395, 405)]
RM_LOADS = [  # label, watts, path, how the figure is labelled
    ("Fridge, 45W average draw, on 12V DC", 45, "dc",
     "Duty-cycle average over 24 hours, not the compressor's running watts: an estimate, check your fridge"),
    ("100W load on 12V DC", 100, "dc", "Steady load, wired to the battery"),
    ("100W load through an inverter", 100, "ac", "Steady AC load"),
    ("500W load through an inverter", 500, "ac", "Steady AC load"),
    ("1,500W load through an inverter", 1500, "ac", "Steady AC load"),
]


def _battery_amps(w, path):
    return w / RTM.EFF[path] / RTM.VOLTS


def runtime_matrix():
    head = ["Load", "What the figure is", "Current from a 12V bank"] + [f"{a}Ah bank" for a, _, _ in RM_BANKS]
    body = [["<b>Usable energy</b>", f"Ah × 12.8V × {RTM.USABLE:.2f}", ""]
            + [f"<b>{_usable(a):,.0f} Wh</b>" for a, _, _ in RM_BANKS]]
    for label, w, path, what in RM_LOADS:
        amps = _battery_amps(w, path)
        body.append([label, what, f"{amps:,.0f}A"]
                    + [_h(_usable(a) * RTM.EFF[path] / w) for a, _, _ in RM_BANKS])
    picks = [cheapest("12v", lo, hi) for _, lo, hi in RM_BANKS]
    body.append(["<b>Cheapest single battery open for orders today</b>", "From the live catalog", ""]
                 + [cell(p, "None open for orders; build it from two batteries in parallel") for p in picks])
    cpap = ("<tr><td>CPAP</td><td>The maker's own Wh per night; it swings about 4 times with humidifier settings</td><td></td>"
            f"<td colspan='{len(RM_BANKS)}'><a href=\"/12v-battery-for-cpap/#cpap-nights\">Nights per battery, by machine and setting</a></td></tr>")
    html = table(head, body, (2, 3, 4, 5, 6))
    i = html.index("<tr><td><b>Cheapest")
    return html[:i] + cpap + html[i:]


def runtime_matrix_bms():
    a100 = _battery_amps(1500, "ac")
    return (f"<p><b>The current column is the BMS check.</b> A 1,500W inverter load pulls about {a100:,.0f}A from a 12V bank "
            f"(1,500W ÷ {RTM.EFF['ac']} ÷ 12.8V). The 12V 100Ah batteries whose ratings we read on their makers' pages "
            "(Eco-Worthy, LiTime and Redodo, December 28, 2026) are rated 100A continuous, so a single 100Ah cannot run that row "
            "whatever the hours column says; two in parallel share it at about "
            f"{a100 / 2:,.0f}A each. Check the continuous discharge rating of the exact battery you buy against the current column, "
            "and size the inverter by the <a href=\"/what-size-inverter-for-12v-lifepo4-battery/\">BMS amp rule</a>.</p>")


RUNTIME_MATRIX_SECTION = ("Runtime matrix: five loads on 100Ah to 400Ah banks", [
    "<p>Every cell below is one division, with the same assumptions on every row: <b>usable Wh = Ah × 12.8V × "
    f"{RTM.USABLE:.2f}</b>, then <b>hours = usable Wh × {RTM.EFF['ac']:.2f} ÷ load watts</b> for a load running through an inverter, "
    "or usable Wh ÷ load watts for a load wired to 12V DC. The 0.85 usable fraction leaves a reserve above the BMS cutoff; the 0.85 "
    "inverter figure covers conversion loss and idle draw. Both are this site's planning assumptions, the same ones the calculator "
    "above and every runtime table on the site use.</p>",
    runtime_matrix,
    "<p class='note'>The fridge row is an average-draw estimate, labelled as one: a compressor fridge cycles on and off, so 45W is a "
    "24-hour average, not the watts on its label. A small 12V fridge in a cool room can average far less (this site's "
    "<a href=\"/12v-100ah-lifepo4-battery/#fridge-runtime\">fridge guide</a> works 18W), and a hot day pushes any fridge up. "
    "Cheapest battery prices refresh with the catalog; anything shown as Check stock is left out.</p>",
    runtime_matrix_bms,
])


# Item 5: CPAP nights (12v-battery-for-cpap). ResMed's battery guide gives the
# current at 12V DC into its converter, by setting; Wh per night is our
# arithmetic on it (amps × 12V × 8 hours), labelled as derived. The page stays
# editorial-only (Dec 14, 2026 decision): no battery picks, no buy links.
_RM_GUIDE = ("ResMed, Battery guide (Technical Services, document 198103/4, August 2015), Air10 table, \"ResMed devices powered with converter\"",
             "https://document.resmed.com/en-au/documents/products/serviceandsupport/battery-guide/battery-guide_glo_eng.pdf")
_RM_AIR10 = ("ResMed, Power consumption of Air10 devices (document 1018673/1, March 2015)",
             "https://document.resmed.com/documents/products/machine/air10-lumis-series/Power+consumption+Air10+devices.pdf")
_RM_AS11 = ("ResMed, AirSense 11 user guide (document 398181/1, July 2023), power supply specifications",
            "https://document.resmed.com/documents/products/machine/airsense-11/user-guide/398181_airsense-11_user-guide_anz_multi.pdf")
_RM_MINI = ("ResMed, AirMini device fact sheet (document 10110032/2, December 2020)",
            "https://www.resmed.com.au/hubfs/Resmed-ANZ-2020/AirMini-Device-Fact-Sheet.pdf")
_RM_CONV = ("ResMed, Air10 DC/DC converter 90W user guide (document 3781073/1, December 2022)",
            "https://www.resmed.com/de-de/dam/documents/products/accessory/air-10-s9-90w-dc-converter/user-guide/air10-s9-dc-converter-90w_user-guide_glo_mul.pdf")
_RM_CONV11 = ("ResMed, Air11 DC/DC converter 90W user guide (document 398192/2, January 2024)",
              "https://document.resmed.com/documents/products/accessory/air11-dc-dc-90w-converter/user-guide/398192_air11-dcdc-converter-90W_user-guide_glo_mul.pdf")
_RM_FAQ = ("ResMed FAQ, battery recommendation for Air series devices",
           "https://ap.resmed.com/knowledge/what-is-the-battery-recommendation-do-we-need-to-turn-off-humidification-for-air-series-products")
_PH_DS1 = ("Philips, DreamStation user manual (1120830 R10)",
           "https://www.documents.philips.com/doclib/enc/11405972/DreamStation_CPAP_User_Manual.pdf")
_PH_DS2 = ("Philips, DreamStation 2 user manual (1143583)",
           "https://www.documents.philips.com/assets/Instruction%20for%20Use/20251030/c9c42c8a0ebf4f4d8fddb3860138cc7d.pdf")

CPAP_NIGHT_H = 8
CPAP_VOLTS = 12  # ResMed's table is "current draw at 12 V DC"
# AirSense 10 (CPAP, Elite, AutoSet, AutoSet for Her) at 10 cm H2O, through
# ResMed's DC converter: (setting, amps at 12V, ResMed's 8-hour battery Ah,
# which includes its 50% safety margin).
CPAP_AS10 = [
    ("humidifier off, SlimLine tube", 0.93, 12),
    ("humidifier set to 4", 2.30, 28),
    ("humidifier set to 8 (maximum)", 3.66, 44),
    ("heated tube only (ClimateLineAir at 30°C), humidifier off", 1.52, 19),
    ("heated tube (ClimateLineAir) + humidifier on Auto", 3.77, 46),
    ("heated tube at 30°C + humidifier set to 8", 4.92, 60),
]
CPAP_CLASSES = [(100, 95, 105, "/12v-100ah-lifepo4-battery/"), (200, 195, 205, "/12v-200ah-lifepo4-battery/"),
                (280, 275, 285, None), (314, 310, 320, "/12v-314ah-lifepo4-battery/")]


def cpap_wh(amps):
    return amps * CPAP_VOLTS * CPAP_NIGHT_H


def cpap_nights(ah_, wh_night, path):
    """DC: ResMed's current is measured into its converter, so the converter
    loss is already inside the figure. Inverter: the same night divided by
    the site's 0.85 inverter factor (ResMed publishes no inverter figure)."""
    return _usable(ah_) / (wh_night if path == "dc" else wh_night / RTM.EFF["ac"])


def cpap_wh_table():
    body = [[f"AirSense 10, {s}", f"{a:.2f}A", f"{a:.2f} × 12 × 8 = <b>{cpap_wh(a):,.0f} Wh</b>", f"{ah_}Ah"]
            for s, a, ah_ in CPAP_AS10]
    body += [
        ["AirSense 11, any setting", "Not stated", "Not stated by ResMed per setting. Its user guide gives the power supply's "
         "&quot;typical power consumption 56.1W&quot; with no settings attached, so we don't turn it into a night.", "Not stated"],
        ["AirMini (no heated humidifier)", "Not stated", "Not stated per setting. ResMed's fact sheet gives &quot;typical power consumption: 6.3W&quot; "
         "at the power supply, with no settings attached.", "Not stated"],
        ["Philips DreamStation 1 and 2", "Not stated", "Philips publishes no figure by setting. The DreamStation 1 manual gives only a rating, "
         "&quot;DC Power Consumption: 12 VDC, 6.67 A&quot;, which is the most it is built to draw, not a night's use.", "Not stated"],
    ]
    return table(["Machine and setting (10 cm H2O)", "ResMed's current at 12V DC", "Wh per 8-hour night (our arithmetic)",
                  "ResMed's own battery size for 8 hours"], body, (1, 3))


def _cpap_class_head():
    out = []
    for a, lo, hi, href in CPAP_CLASSES:
        n = len(rows("12v", lo, hi))
        lab = f"<a href=\"{href}\">12V {a}Ah</a>" if href else f"12V {a}Ah"
        out.append(f"{lab}<br><span class='gx'>{_usable(a):,.0f} Wh usable; {n or 'none'} open for orders today</span>")
    return out


def cpap_nights_table(path):
    body = [[f"AirSense 10, {s}", f"{cpap_wh(a) / (1 if path == 'dc' else RTM.EFF['ac']):,.0f} Wh"]
            + [f"{cpap_nights(c, cpap_wh(a), path):.1f}" for c, _, _, _ in CPAP_CLASSES] for s, a, _ in CPAP_AS10]
    return table(["Setting", "From the battery per night"] + _cpap_class_head(), body, (1, 2, 3, 4, 5))


def cpap_swing():
    lo, hi, top = cpap_wh(CPAP_AS10[0][1]), cpap_wh(CPAP_AS10[2][1]), cpap_wh(CPAP_AS10[5][1])
    return (f"<p><b>The same machine, about {hi / lo:.0f} times the energy.</b> On ResMed's own figures an AirSense 10 at 10 cm H2O uses about "
            f"<b>{lo:,.0f} Wh</b> a night with the humidifier off and about <b>{hi:,.0f} Wh</b> with the humidifier at 8, and about {top:,.0f} Wh with the "
            "heated tube on as well. The pump is the small part; heating the water and the tube is most of it. On a 12V 100Ah battery that is "
            f"about {cpap_nights(100, lo, 'dc'):.0f} nights dry against about {cpap_nights(100, hi, 'dc'):.0f} with the humidifier at maximum. ResMed's own FAQ says &quot;We recommended turning the humidifier off via the Options menu when "
            "using a battery&quot;. Humidity is still part of your therapy, so ask your clinician or equipment supplier before you change it for a trip; "
            "don't change it on your own just to stretch a battery.</p>"
            "<p>A second ResMed sheet measured an AirSense 10 AutoSet on a typical breathing pattern (pressure 8 to 15 cm H2O, humidity 6, tube at 28°C) "
            "at 7 Wh per hour with the device alone, 22 with the humidifier and 34 with the heated tube as well: about 56, 176 and 272 Wh over 8 hours, "
            "lower than the battery guide's rows. Different settings and a different test give different numbers, which is why your own machine on "
            "your own settings is the figure to trust.</p>")


CPAP_SECTIONS = [
    ("How much energy a CPAP uses per night, from the maker's figures (checked Dec 29, 2026)", [
        "<p>ResMed is the one CPAP maker we found that publishes current draw by setting. Its battery guide lists the AirSense 10's current at 12V DC "
        "through ResMed's own DC converter, for each humidifier and heated-tube setting. We multiply that by 12V and an 8-hour night. ResMed prints "
        "the amps; the watt-hours are our arithmetic, shown in each cell. The battery-size column is ResMed's own, and it already includes a 50% "
        "safety margin, which is why it is larger than our figures.</p>",
        cpap_wh_table,
        cpap_swing,
    ]),
    ("Nights per battery, worked openly", [
        "<p id='cpap-nights'><b>Nights = usable Wh ÷ Wh per night.</b> Usable Wh = Ah × 12.8V × 0.85, the reserve this site uses everywhere. "
        "Through ResMed's DC converter the Wh per night is the figure above as it is, because ResMed measured the current going into the converter, "
        "so the converter's loss is already counted. Through an inverter we divide the night by 0.85, this site's inverter factor; ResMed publishes "
        "no inverter figure for the AirSense 10 and says &quot;The converter is more efficient than an inverter.&quot; An inverter's own idle draw "
        "can cost more than that on a light load, so the inverter figures are a best case. Battery sizes are the classes we track; the count "
        "under each is the number of models open for orders in the live catalog at the last refresh.</p>",
        "<h3>Through ResMed's 12V DC converter</h3>",
        lambda: cpap_nights_table("dc"),
        "<h3>Through an inverter, on the machine's own AC power supply</h3>",
        lambda: cpap_nights_table("ac"),
        f"<p><b>Worked example:</b> humidifier at 8 on a 12V 100Ah battery through the converter. 100Ah × 12.8V × 0.85 = {_usable(100):,.0f} Wh usable; "
        f"3.66A × 12V × 8 hours = {cpap_wh(3.66):,.0f} Wh a night; {_usable(100):,.0f} ÷ {cpap_wh(3.66):,.0f} = {cpap_nights(100, cpap_wh(3.66), 'dc'):.1f} nights. "
        "Count only whole nights and keep a reserve: a battery that runs out at 4 a.m. is worse than a smaller plan. Cold batteries, higher pressures "
        "and an older battery all cut these figures, and ResMed's table stops at 20 cm H2O.</p>",
        "<p>Not in the table: the AirSense 11 and AirMini, because ResMed gives no figure by setting for them, and the Philips DreamStation 1 and 2, "
        "because Philips publishes no consumption figure by setting at all. For those machines, the honest number is your own: run the machine for "
        "a night from a battery with a monitor or shunt at your usual settings and read the watt-hours used. ResMed's converter guides say the "
        "Air10 and Air11 converters run from a 12V or 24V DC socket, and ResMed recommends a deep-cycle battery behind them.</p>",
        _t2_src(_RM_GUIDE, _RM_AIR10, _RM_AS11, _RM_MINI, _RM_CONV, _RM_CONV11, _RM_FAQ, _PH_DS1, _PH_DS2),
    ]),
]

# Item 10: BMS symptom-to-fix table (lifepo4-battery-wont-charge-bms). Every
# threshold and step is quoted from a battery maker's manual or support page,
# read Dec 29, 2026. One maker's advice to open the case or apply over 15V is
# deliberately not repeated: other makers forbid both.
_BB_MAN = ("Battle Born, BB10012 and BB10012H manual (PMI_BB10012 revision 038, August 12, 2026)",
           "https://cdn.shopify.com/s/files/1/0981/3924/2777/files/BB10012_BB1002H_Manual.pdf")
_REN_MAN = ("Renogy, RBT12100LFP-H 12V 100Ah self-heating battery manual (version A0, November 25, 2024), protection table and troubleshooting",
            "https://eu.renogy.com/cdn/shop/files/12V_100Ah_Self-Heating_Mini_Battery_UM.pdf")
_LT_MAN = ("LiTime, 12.8V 100Ah (100A BMS) product manual",
           "https://cdn.shopify.com/s/files/1/0667/7220/5788/files/LiTime_12.8V_100Ah_Battery_-_User_Manual.pdf")
_LT_FAQ = ("LiTime, FAQ", "https://www.litime.com/pages/faqs")
_RDO_MAN = ("Redodo, 12.8V 100Ah Group 24 Smart Bluetooth product manual",
            "https://cdn.shopify.com/s/files/1/0561/7641/0714/files/Redodo_12V_100Ah_Group24_Bluetooth_battery.pdf")
_EW_MAN = ("Eco-Worthy, 12V 20Ah battery manual (protection table)", "https://m.media-amazon.com/images/I/81sqPxH1eIL.pdf")
_VIC_TS = ("Victron, Lithium Battery Smart manual, troubleshooting (batteries switched by an external Victron BMS)",
           "https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/troubleshooting---support.html")
_SOK_MAN = ("SOK, battery manual (SK12V100 and SK12V206)", "https://cdn.shopify.com/s/files/1/0551/8462/1620/files/SOK_BATTERY_MANUAL_2.pdf")
_PQ_TS = ("Power Queen, troubleshooting steps", "https://www.ipowerqueen.com/pages/troubleshooting-steps")
_EP_PM = ("Epoch, What happens when a LiFePO4 battery goes into protection mode (July 14, 2026)",
          "https://www.epochbatteries.com/pages/what-happens-when-a-lifepo4-battery-goes-into-protection-mode")

BMS_ROWS = [
    ("Low-voltage cutoff (over-discharge)",
     "No output, or 0V to a few volts at the posts; a smart charger, converter or DC-DC charger won't start. LiTime and Redodo list it as "
     "&quot;Can't work / or Can't be charged / or Voltage &lt; 9V&quot;. Battle Born: 10V cutoff, 10.5V recommended low-voltage disconnect for your equipment.",
     "Take every wire off and wait 30 minutes, then measure at the posts. LiTime: &quot;Voltage ≥10V: the battery has not triggered the protection. "
     "Voltage &lt;10V, the battery has triggered the protection and needs to be activated.&quot; If your battery has an app, read the cell voltages: "
     "Victron treats one cell sitting 0.1 to 0.2V below the others as defective, which no wake-up fixes.",
     "LiTime and Redodo: disconnect, leave it 30 minutes, then charge with a charger that has a lithium activation function, or a LiFePO4 solar "
     "controller for 3 to 10 seconds in sun. Renogy: charge at more than 1A as soon as possible; below 10V use a charger or controller with lithium "
     "activation or force charging. Battle Born: it still accepts charge; if the charger won't see it, jump it with a 12V source. SOK: a few seconds "
     "on a 12V LiFePO4 charger brings the BMS out.",
     "Battle Born: jump it &quot;within 24hrs&quot; or risk damage and the warranty. Victron: if any cell's voltage does not rise in the first half hour of "
     "charging, or the battery gets hot or bulges, consider it unrecoverable. Still under 10V after a proper activation attempt: stop and claim."),
    ("High-voltage cutoff (over-charge)",
     "Charging stops early while loads still run. Battle Born: above 14.7V &quot;the BMS will prevent a charge current from continuing. Discharge is "
     "always allowed.&quot; Renogy: a cell at 3.75V or more; Eco-Worthy (12V): 14.5 to 14.6V. Right after the cutoff the terminals can show a spike "
     "from the charger.",
     "Check the charger's absorption setting first: above about 14.6V on a 12V battery, it is the charger, not the battery. LiTime says to disconnect "
     "everything and re-measure after more than 30 minutes. A battery that trips at normal settings, often, is out of balance (Victron, Battle Born).",
     "Renogy: disconnect the charger, &quot;Reduce charge voltage by 0.2V to 0.4V for 6 hours&quot;, then charge fully at the correct setting. "
     "Battle Born: &quot;The batteries will rebalance after several full charges.&quot; Victron: balancing &quot;can take up to 12 hours.&quot;",
     "Swelling, heat or a smell during charging: disconnect and stop (SOK, Victron). A trip that keeps coming back with correct charger settings "
     "and full charges is a cell or balancing fault, a warranty question."),
    ("Over-current (discharge, including start-up surges)",
     "Output cuts off the moment a big load starts or after it runs a while, then comes back. Battle Born: over 100A (±5%) for more than 30 seconds, "
     "or anything larger for 0.5 seconds. Renogy: 110A or more. LiTime and Redodo list surge ratings of 400A and 500A for 1 second.",
     "Compare the load with the battery's continuous rating: amps = watts ÷ 12.8, more through an inverter. If the cutoff only happens with that "
     "load and the battery reads normal voltage after, it is the BMS doing its job, not a dead cell.",
     "Battle Born: reconnects by itself after 5 seconds; disconnecting the loads also resets it. Renogy: remove the load, automatic recovery after "
     "a 32 second delay. SOK: its app has a Recovery control for an over-current shutdown when there is no charger to reset it.",
     "No dead-battery stop line here: the fix is the load. Use a bigger battery, a second one in parallel or a soft start. If it trips with a load "
     "well under the rating, contact the maker."),
    ("Low-temperature charge protection",
     "Voltage looks normal and loads run, but nothing charges near or below freezing (Epoch: it &quot;will continue to power loads but will not accept "
     "charge&quot;). Renogy and Redodo: charging stops at 32°F (0°C) and resumes at 41°F (5°C). Battle Born: no charge under 32°F, discharge down to -4°F.",
     "Measure the battery's own temperature, not the air. Normal voltage and a cold battery point to this protection; a charger that also won't "
     "charge a warm battery points to the charger.",
     "Warm the battery. Renogy: it &quot;recovers from high/low temperature protection automatically&quot;. Self-heating models (SOK, for one) "
     "heat first and re-enable charging above 41°F. Don't try to force a charge past it.",
     "None for the battery: SOK notes low temperature &quot;would not damage the battery's cells&quot;. Charging below the limit is what does harm, "
     "and Victron says charging below 5°C voids its warranty."),
    ("Short circuit",
     "Instant shutdown and 0V at the posts after a short or a reversed or crossed connection. Renogy trips at 1,300A or more, Eco-Worthy at 500A or more.",
     "Battle Born's check: disconnect the cables and measure. Over 10V, the battery is fine and the short is in the wiring.",
     "Find and remove the short first. Battle Born: the battery stays off &quot;until the battery cables are removed&quot;, then reconnect if it reads "
     "over 10V. Renogy: remove the short, then charge at more than 1A. Epoch: &quot;Do not repeatedly reconnect the battery to a circuit that "
     "immediately triggers protection.&quot;",
     "Battle Born: under 10V after a short, &quot;contact our technical support team&quot;. Melted insulation, a burning smell, swelling or a hot "
     "terminal: shut the system down (Epoch)."),
]


def bms_table():
    return table(["Protection", "What you see", "How to confirm it's the BMS, not a dead cell or the charger",
                  "Recovery, in the makers' words", "The stop line: use the warranty instead"],
                 [[f"<b>{p}</b>", a, b_, c_, d] for p, a, b_, c_, d in BMS_ROWS])


BMS_SECTIONS = [
    ("The five BMS protections: symptom, check, fix and stop line (checked Dec 29, 2026)", [
        "<p>Every 12V LiFePO4 battery's BMS can switch it off for five reasons, and from the outside they look alike: no charge, no output, or both. "
        "The table separates them. Thresholds and steps are quoted from the battery makers' own manuals and support pages, read on December 29, 2026; "
        "your own battery's manual wins where it differs, because the numbers vary by model.</p>",
        bms_table,
        "<h3>Brand wake-up notes, only where a maker documents them</h3>"
        "<ul><li><b>Charger with an activation or 0V mode:</b> documented by LiTime and Redodo (&quot;a charger with lithium battery activation "
        "function&quot;), Power Queen (&quot;a 0V charging function LiFePO4 charger&quot;) and Renogy (&quot;lithium battery activation or force "
        "charging&quot;).</li>"
        "<li><b>Solar controller for a few seconds:</b> LiTime and Redodo say a controller that supports 12V LiFePO4 charging, for 3 to 10 seconds "
        "in sun; Power Queen says an 18 to 36V panel and controller for 3 to 10 seconds.</li>"
        "<li><b>Jump from another 12V source:</b> Battle Born's manual, within 24 hours of the cutoff. Its older procedure with a car idling for "
        "15 minutes is in the wake-up steps above.</li>"
        "<li><b>Waking from a parallel battery, or by switching on a load or pressing a button:</b> no maker we checked documents either. The jumper "
        "and app cases earlier on this page are owner reports and are labelled as such.</li>"
        "<li><b>App controls:</b> SOK's app has a Recovery control for an over-current shutdown.</li></ul>"
        "<p>Some troubleshooting advice online, including one maker's page, suggests opening the case or applying more than 15V to force a wake-up. "
        "Renogy says &quot;Do not open, dismantle, repair, tamper with, or modify the battery&quot;, and Battle Born's warranty excludes batteries "
        "that have been opened, so we don't repeat it.</p>",
        _t2_src(_BB_MAN, _REN_MAN, _LT_MAN, _LT_FAQ, _RDO_MAN, _EW_MAN, _VIC_TS, _SOK_MAN, _PQ_TS, _EP_PM),
    ]),
]

# Item 9: the honest SoC chart (12v-lifepo4-voltage-chart, replaced in place).
# Each maker's 12V figures exactly as printed on its own chart page; a band is
# (low, high), a single figure (v, v); None where the maker gives no row. The
# range column is computed from the cells, so it cannot disagree with them.
SOC_SRC = {
    "Renogy": ("Renogy, A Comprehensive LiFePO4 Voltage Chart Guide for Off-Grid Systems (dated November 3, 2026)",
               "https://www.renogy.com/blogs/general-solar/lifepo4-voltage-chart"),
    "Jackery": ("Jackery, Ultimate Guide to Lithium LiFePO4 Voltage Chart (dated December 23, 2026)",
                "https://jackery.com/blogs/knowledge/ultimate-guide-to-lifepo4-voltage-chart"),
    "EcoFlow": ("EcoFlow, Guide to LiFePO4 Voltage Chart (July 31, 2025)", "https://www.ecoflow.com/us/blog/lifepo4-voltage-chart"),
    "Anker SOLIX": ("Anker SOLIX, LiFePO4 Voltage Chart: How to Read LFP Battery Voltage (June 26, 2026)",
                    "https://www.ankersolix.com/blogs/battery/lifepo4-voltage-chart"),
    "Epoch": ("Epoch, LiFePO4 Battery Voltage vs Percentage: Which Should You Trust? (June 30, 2026)",
              "https://www.epochbatteries.com/pages/lifepo4-battery-voltage-vs-percentage-which-should-you-trust"),
    "LiTime": ("LiTime, The Comprehensive Guide to LiFePO4 Voltage Chart (modified February 23, 2026)",
               "https://www.litime.com/blogs/blogs/lithium-battery-voltage-chart"),
    "Redodo": ("Redodo, The Definitive Guide to LiFePO4 Lithium Battery Voltage Charts (updated December 27, 2024)",
               "https://www.redodopower.com/blogs/learn-about-lithium/lifepo4-lithium-battery-voltage-charts"),
    "Power Queen": ("Power Queen, The Ultimate Guide to LiFePO4 Lithium Battery Voltage Charts (July 10, 2024)",
                    "https://ipowerqueen.com/blogs/knowledge/guide-to-lithium-battery-voltage-charts"),
    "Battle Born": ("Battle Born, Battery State of Charge (SOC): What It Really Is and Why It Can Be Misleading (modified May 18, 2026)",
                    "https://battlebornbatteries.com/blogs/articles/battery-state-of-charge-soc"),
    "Victron": ("Victron, Lithium Battery Smart manual, section 3.5",
                "https://www.victronenergy.com/upload/documents/Lithium_Battery_Smart/15958-Manual_Lithium_Smart_Battery-pdf-en.pdf"),
}
SOC_MAKERS = ["Renogy", "Jackery", "EcoFlow", "Anker SOLIX", "Epoch", "LiTime, Redodo and Power Queen"]
# (row label, Renogy, Jackery, EcoFlow, Anker SOLIX, Epoch band, LiTime/Redodo/Power Queen)
SOC_ROWS = [
    ("100%", (13.6, 13.6), (13.6, 13.6), (13.6, 13.6), (13.6, 13.6), (13.4, 13.6), (13.33, None)),
    ("90%", (13.4, 13.4), (13.4, 13.4), (13.4, 13.4), (13.4, 13.4), (13.2, 13.3), None),
    ("80%", (13.3, 13.3), (13.28, 13.28), (13.3, 13.3), (13.3, 13.3), (13.2, 13.3), None),
    ("70%", (13.2, 13.2), (13.2, 13.2), (13.2, 13.2), (13.2, 13.2), (13.0, 13.2), None),
    ("60%", (13.1, 13.1), (13.08, 13.08), (13.1, 13.1), (13.1, 13.1), (13.0, 13.2), None),
    ("50%", (13.0, 13.0), (13.04, 13.04), (13.0, 13.0), (13.0, 13.0), (13.0, 13.2), (13.15, 13.2)),
    ("40%", (13.0, 13.0), (13.0, 13.0), (12.9, 12.9), (12.9, 12.9), (12.8, 13.2), None),
    ("30%", (12.9, 12.9), (12.88, 12.88), (12.8, 12.8), (12.8, 12.8), (12.8, 13.0), None),
    ("20%", (12.8, 12.8), (12.8, 12.8), (12.5, 12.5), (12.6, 12.6), (12.0, 13.0), None),
    ("10%", (12.0, 12.0), (12.0, 12.0), (12.0, 12.0), (12.0, 12.0), (12.0, 12.8), None),
    ("0%", (10.0, 10.0), (10.0, 10.0), (10.0, 10.0), (10.0, 10.0), (None, 10.0), (10.0, 12.0)),
]


def _v(x):
    """13.0, 13.28, 13.33: two decimals only where the maker printed them."""
    s = f"{x:.2f}"
    return s[:-1] if s.endswith("0") else s


def _soc_cell(b):
    if b is None:
        return "No row"
    lo, hi = b
    if hi is None:
        return f"≥{_v(lo)}V"
    if lo is None:
        return f"About {_v(hi)}V or lower"
    return f"{_v(lo)}V" if lo == hi else f"{_v(lo)} to {_v(hi)}V"


def soc_spread(row):
    vals = [x for b in row[1:] if b for x in b if x is not None]
    return min(vals), max(vals)


def soc_table():
    body = []
    for row in SOC_ROWS:
        lo, hi = soc_spread(row)
        body.append([f"<b>{row[0]}</b>"] + [_soc_cell(b) for b in row[1:]]
                    + [f"<b>{_v(lo)} to {_v(hi)}V</b><br><span class='gx'>{hi - lo:.2f}V apart</span>"])
    return table(["State of charge (resting)"] + SOC_MAKERS + ["Range across makers"], body, tuple(range(1, 8)))


SOC_BANNER = ("<div class='caveat'><p><b>Read this before the chart.</b> A voltage reading is a rough estimate of state of charge, and only "
              "when the battery has rested with no load and no charger connected. Between about 90% and 20% a 12V LiFePO4 moves only a few "
              "tenths of a volt, and the makers' own charts disagree by about that much. For an accurate percentage, use a shunt-based battery "
              "monitor, which counts the amp-hours in and out.</p></div>")


def soc_section_intro():
    hundred, twenty = soc_spread(SOC_ROWS[0]), soc_spread(SOC_ROWS[8])
    return (f"<p>We read the published 12V charts of eight battery and power makers on December 29, 2026 and put every row side by side "
            "instead of picking one. The makers' figures are copied as printed; a band means the maker printed a band. The last column is "
            f"the lowest and highest figure in the row. At full, the charts run from {_v(hundred[0])}V to {_v(hundred[1])}V; at 20% they run "
            f"from {_v(twenty[0])}V to {_v(twenty[1])}V. Eight charts are really three sets of numbers: LiTime, Redodo and Power Queen print the "
            "same table word for word, and Renogy, Jackery, EcoFlow and Anker SOLIX follow one pattern, within a few hundredths of a volt above 40% "
            "and apart by up to 0.3V between 20% and 40%.</p>")


SOC_SECTIONS = [
    ("The chart: resting voltage by state of charge, every maker's figures (checked Dec 29, 2026)", [
        SOC_BANNER,
        soc_section_intro,
        soc_table,
        "<p class='note'>No row: the maker's chart has no row at that percentage. LiTime, Redodo and Power Queen also print 75% as 13.3 to 13.33V "
        "and 25% as 13.0 to 13.15V. Epoch prints bands (100%, 80 to 90%, 40 to 70%, 20 to 40%, 0 to 20%), so each of its bands is shown on every "
        "row it covers, and its 0% row reads &quot;Around 10.0V or lower&quot;. Power Queen's separate resting-voltage guide gives 10.8V or lower for "
        "0%, which differs from its own chart.</p>",
        "<h3>Charging, resting and under load are three different readings</h3>"
        "<table><thead><tr><th>Reading</th><th>What it shows</th><th>Makers' figures</th></tr></thead><tbody>"
        "<tr><td>On the charger</td><td>The charger's setting, not the state of charge</td><td>Renogy and EcoFlow: 14.6V at 100% charging; Jackery: "
        "14.40 to 14.60V right after charging; EcoFlow: charging voltage 14.2 to 14.6V</td></tr>"
        "<tr><td>Resting</td><td>The only reading the chart above is for</td><td>Rest time differs: Power Queen says at least 30 minutes, and 2 to 4 hours "
        "after a high current or fast charge; Jackery says 4 hours or more, and notes some makers ask for up to 24</td></tr>"
        "<tr><td>Under load</td><td>Lower than resting; how much lower depends on the current and the cables</td><td>None of the eight makers publishes "
        "an under-load table, so we don't print one</td></tr>"
        "</tbody></table>",
        "<p>The makers don't agree on how much to trust voltage either. LiTime: &quot;Voltage level does not indicate the battery's actual capacity, and "
        "it is difficult to accurately determine the remaining charge based on voltage alone.&quot; Anker SOLIX: &quot;voltage alone should be treated "
        "as an estimate, not a perfect fuel gauge&quot;. Battle Born says a precision shunt &quot;provides far more accurate SOC estimates&quot;, as long "
        "as it is set up correctly and reset at a known full charge, and Victron's own lithium batteries have no state-of-charge gauge built in: "
        "Victron says to add a BMV or SmartShunt monitor. Power Queen and Epoch lean the other way and treat rested voltage as the check on a "
        "battery app's percentage. Our view: a rested voltage is a fair check near full and near empty, and a correctly set shunt is the gauge for "
        "everything in between. If the shunt and the app disagree, the <a href=\"/lifepo4-state-of-charge-wrong/\">state-of-charge guide</a> covers "
        "why.</p>",
        lambda: _t2_src(*SOC_SRC.values()),
    ]),
]


# Item 6: trolling-motor runtime grid (marine-trolling-motor-batteries).
# Max draw is Minn Kota's help-center table (updated Dec 15, 2026), with
# MotorGuide's Xi5 sell sheet where it lists the same thrust. No maker
# publishes part-throttle draw (Minn Kota says it can't), so the half-speed
# column is a labelled planning assumption. Runtime = Ah × 0.85 ÷ amps, the
# formula Minn Kota's own runtime example uses.
_MK_DRAW = ("Minn Kota, Fuse Size, Current Draw and Power Cable Extension Requirements (updated December 15, 2026)",
            "https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/44251283735703-Fuse-Size-Current-Draw-and-Power-Cable-Extension-Requirements")
_MK_LITH = ("Minn Kota, Lithium Battery Selection and Recommendations (updated December 15, 2026)",
            "https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/6477037780631")
_MK_SPEC = ("Minn Kota, Understanding Battery Specifications and Ratings (updated December 4, 2026), runtime example",
            "https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/8732996358423")
_MK_AMPS = ("Minn Kota, Trolling Motor Amp Draw, Circuit Breakers, Fuses, and Extending the Battery Leads (updated December 26, 2026)",
            "https://minnkota-help.johnsonoutdoors.com/hc/en-us/articles/24943541720471")
_MG_XI5 = ("MotorGuide, Xi5 freshwater sell sheet (January 9, 2023)",
           "https://www.motorguide.com/content/dam/motorguide/owners-resources/sell-sheets/MG_SellSheet_Xi5Freshwater_1-9-23.pdf")
_DK_GUIDE = ("Dakota Lithium, Trolling Motor Lithium Battery Selection Guide",
             "https://cdn.shopify.com/s/files/1/2407/4283/files/Trolling-Motor-Lithium-Battery-Selection-Guide-Dakota-Lithium-Batteries.pdf")

TM_HALF = 0.5  # planning assumption, printed on the page
# thrust lb, motor volts, Minn Kota max amps, MotorGuide max amps (Xi5) or None
TM_ROWS = [(30, 12, 30, None), (40, 12, 42, None), (55, 12, 50, 52), (70, 24, 42, None), (80, 24, 56, 56), (112, 36, 52, None)]
TM_AH = [50, 100, 200]


def tm_hours(ah_, amps):
    return ah_ * RTM.USABLE / amps


def _tm_bank(v, ah_):
    n = v // 12
    return f"{ah_}Ah" if n == 1 else f"{n} × {ah_}Ah"


def _bms_check(amps):
    """The motor's max draw against the continuous ratings recorded in _RATED
    (read on the makers' pages Dec 28, 2026); the rule where none is recorded."""
    out = []
    for a_, rated, brands in ((50, 50, _RATED[50]), (100, 100, _RATED[100])):
        gap = rated - amps
        verdict = (f"{gap}A spare" if gap > 0 else "no headroom: equal to the max draw" if gap == 0 else f"{-gap}A short")
        out.append(f"{a_}Ah {' / '.join(brands)}, {rated}A: {verdict}")
    return (f"Each battery needs a continuous rating of at least <b>{amps}A</b>.<br><span class='gx'>Recorded: "
            + "; ".join(out) + ". 200Ah: check the maker's page.</span>")


def trolling_grid():
    head = ["Motor", "Max draw (maker)", f"Half-speed draw (assumption: {TM_HALF:.0%} of max)"]
    head += [f"{a_}Ah per battery: max / half speed" for a_ in TM_AH] + ["BMS check"]
    body = []
    for lb, v, mk, mg in TM_ROWS:
        half = mk * TM_HALF
        draw = f"{mk}A at {v}V (Minn Kota)" + (f"<br>{mg}A (MotorGuide Xi5)" if mg else "")
        cells = [("" if v == 12 else f"{_tm_bank(v, a_)}: ") + f"<b>{_hrs(tm_hours(a_, mk))}</b> / {_hrs(tm_hours(a_, half))}" for a_ in TM_AH]
        body.append([f"<b>{lb} lb</b>, {v}V" + ("" if v == 12 else f"<br><span class='gx'>{v // 12} × 12V in series</span>"),
                     draw, f"{half:g}A"] + cells + [_bms_check(mk)])
    return table(head, body, (2, 3, 4, 5))


TROLLING_SECTION = ("<h2 id='runtime-grid'>Trolling motor runtime grid: thrust, battery and speed (checked Dec 29, 2026)</h2><div class='prose'>"
                    "<p>Each row is one motor class. <b>Hours = battery Ah × 0.85 ÷ amps</b>: the same 85% usable figure this site uses everywhere, "
                    "and the formula Minn Kota uses in its own runtime example (&quot;(110Ah x .85) divided by 52 amps = 1.8 hours&quot;). Voltage "
                    "cancels out because the motor and the battery bank run at the same voltage. A 24V or 36V motor runs from two or three 12V "
                    "batteries in series, and every battery in the string carries the full motor current, so the Ah and the BMS check are per battery.</p>")


def trolling_section():
    a55 = next(r for r in TM_ROWS if r[0] == 55)
    return (TROLLING_SECTION + trolling_grid()
            + "<p class='note'>Max draw: Minn Kota's published figure for each thrust class, and MotorGuide's where its Xi5 sell sheet lists the same "
            "thrust. Minn Kota says maximum draw values &quot;only occur intermittently during select conditions&quot;. Half-speed draw is our "
            "planning assumption, not a maker figure: Minn Kota says &quot;we are unable to specify the amp draw at any speeds other than max "
            "power&quot;, and the MotorGuide sheet we read lists only maximum draw. Your real half-throttle draw can sit above or below half, "
            "with wind, current and boat weight; a clamp meter on the motor lead gives your own number.</p>"
            "<p><b>The BMS check is the column people skip.</b> Minn Kota: &quot;you want to ensure the battery(s) provide(s) enough continuous "
            f"discharge amperage to run the motor at its max amp draw&quot;, and when the motor asks for more, the battery's BMS &quot;will restrict "
            f"power to the motor&quot;. A {a55[0]} lb motor at {a55[2]}A on a 50Ah battery rated {a55[2]}A has nothing in reserve, and MotorGuide's "
            f"{a55[0]} lb Xi5 lists {a55[3]}A, which is over it. That's why the 50Ah column can look fine on hours and still cut out at full "
            "throttle in wind. Minn Kota also says to keep brushed motors at speed 8.5 or lower on lithium.</p>"
            "<p>If your motor isn't listed, a rule of thumb from Dakota Lithium's guide is that a 12V motor's max draw is &quot;roughly equal to the "
            "lbs of thrust&quot;, and that 24V and 36V motors draw less per pound. It's a rule of thumb, not a maker figure: Minn Kota's 40 lb "
            "motor is listed at 42A and its 55 lb at 50A.</p>"
            + _t2_src(_MK_DRAW, _MK_LITH, _MK_SPEC, _MK_AMPS, _MG_XI5, _DK_GUIDE)
            + "<p class='muted'>Recorded ratings are the continuous discharge figures on each battery maker's own page, read December 28, 2026, "
            "the same ones behind the picks above.</p></div>")


# Item 8: lead-acid replacement table (lifepo4-vs-lead-acid-cost). Nominal Ah
# are Trojan's 20-hour ratings from its datasheets; 50% depth of discharge is
# the convention (Trojan recommends 20 to 50%). The "one third" rule is a
# forum rule of thumb we could not trace to a citable post, so it is labelled.
_TJ = {
    "T-105": ("Trojan T-105 datasheet", "https://assets.ctfassets.net/nh2mdhlonj7m/3RwDBLAA3SCrYnhfDrQnKl/01b3929a9ced420254efa6ced4fb9ab4/T105_Trojan_Data_Sheets.pdf"),
    "24TMX": ("Trojan 24TMX datasheet", "https://assets.ctfassets.net/nh2mdhlonj7m/2TDfK5BpCMa3ARA8pBDVmq/ff88d1489d2d310abbe69229f9b561cc/24TMX_Trojan_Data_Sheets.pdf"),
    "27TMX": ("Trojan 27TMX datasheet", "https://assets.ctfassets.net/nh2mdhlonj7m/6Cn4LBr9ORqAQq9rGGqkxv/80e070339e6fb9eb308b89f19b500e8b/27TMX_Trojan_Data_Sheets.pdf"),
    "GR31-AES": ("Trojan GR31-AES datasheet", "https://assets.ctfassets.net/nh2mdhlonj7m/1AeFC2LnisBKfimYTETahY/38e144db8c2ffacc9bb57aaa5f0a3cb3/2023032-GR31-AES-Datasheet-WEB.pdf"),
    "8D-AGM": ("Trojan 8D-AGM datasheet", "https://assets.ctfassets.net/nh2mdhlonj7m/4xAZklmo0JoBVdLAdfyWku/bfa8f56d140d8e2daa5a51b589d57ffd/8DAGM_Trojan_Data_Sheets.pdf"),
}
_TJ_FAQ = ("Trojan, FAQs (depth of discharge)", "https://www.trojanbattery.com/resources/faqs")
LEAD_DOD = 0.5
LEAD_V = 12
# label, reference battery, 20-hour Ah each, in series, strings in parallel, the use the reasoning assumes
LEAD_SETS = [
    ("2 × 6V golf cart (GC2) batteries in series, as an RV house bank", "T-105", 225, 2, 1, "low"),
    ("4 × 6V GC2 (two series pairs in parallel)", "T-105", 225, 2, 2, "low"),
    ("2 × Group 27 in parallel", "27TMX", 105, 1, 2, "mixed"),
    ("2 × Group 31 in parallel", "GR31-AES", 104, 1, 2, "high"),
    ("1 × 8D", "8D-AGM", 230, 1, 1, "high"),
    ("4 × 12V Group 24 house bank in parallel", "24TMX", 85, 1, 4, "low"),
]
LI_CLASSES = [(100, 95, 105, "12V 100Ah"), (200, 195, 205, "12V 200Ah"), (314, 280, 320, "12V 280Ah to 320Ah"), (400, 395, 405, "12V 400Ah")]
_LEAD_WHY = {
    "low": "Low-draw, long-runtime use (fridge, lights, a few days off-grid): energy is what runs out, so match energy and round up. "
           "The one-third figure would leave you about 40% short of what the lead bank delivered.",
    "mixed": "Mixed use: round the energy match up to a real class, then check the battery's continuous rating against your biggest load.",
    "high": "Banks this size often feed an inverter, windlass or trolling motor. Size up past the energy match until the battery's continuous "
            "rating covers your biggest load, and for daily cycling buy enough that you rarely run deep.",
}


def lead_bank_ah(each, series, par):
    return each * par  # series adds volts, not Ah; each string is 12V


def lead_usable_wh(ah_):
    return LEAD_V * ah_ * LEAD_DOD


def lead_energy_match(ah_):
    return lead_usable_wh(ah_) / (RTM.VOLTS * RTM.USABLE)


def _li_class(need):
    for a_, lo, hi, lab in LI_CLASSES:
        if a_ >= need:
            return a_, lo, hi, lab
    n = -(-need // 400)
    return 400 * n, 395, 405, f"{int(n)} × 12V 400Ah, or a mix that adds to {400 * n:.0f}Ah"


def lead_table():
    body = []
    for label, ref, each, ser, par, use in LEAD_SETS:
        bank = lead_bank_ah(each, ser, par)
        third = bank / 3
        match = lead_energy_match(bank)
        a_, lo, hi, lab = _li_class(match)
        p = cheapest("12v", lo, hi) if a_ <= 400 else None
        buy = f"<b>{lab}</b>" + (f"<br><span class='gx'>Cheapest open for orders: </span>{cell(p)}" if p else "")
        body.append([
            f"<b>{label}</b><br><span class='gx'>{ref}, {each}Ah at 20 hours each</span>",
            f"{bank:.0f}Ah at 12V",
            f"{bank:.0f} × 50% = <b>{bank * LEAD_DOD:.0f}Ah</b><br><span class='gx'>{lead_usable_wh(bank):,.0f} Wh</span>",
            f"{bank:.0f} ÷ 3 = <b>{third:.0f}Ah</b><br><span class='gx'>{_usable(third):,.0f} Wh usable</span>",
            f"{lead_usable_wh(bank):,.0f} ÷ ({RTM.VOLTS} × {RTM.USABLE}) = <b>{match:.0f}Ah</b>",
            buy,
            _LEAD_WHY[use],
        ])
    return table(["Old lead-acid set", "Nominal", "Usable at 50% depth of discharge", "One-third rule (rule of thumb)",
                  "Energy match (same usable Wh)", "Recommended buy", "Why, for the set's usual job"], body, (1, 2, 3, 4))


LEAD_SECTION = ("Replacing a lead-acid bank: the one-third rule, the energy match and what to buy", [
    "<p>Forum threads answer &quot;what lithium replaces my lead-acid bank?&quot; two ways, and the gap between them is where the confusion comes "
    "from. The <b>one-third rule</b> says buy lithium amp-hours equal to a third of the lead bank's amp-hours. The <b>energy match</b> says buy "
    "enough lithium to deliver the same usable watt-hours. Here are both, for the common sets, with the arithmetic in every cell.</p>",
    lead_table,
    "<p><b>The assumptions, the same on every row.</b> Lead-acid: Trojan's 20-hour rating for the reference battery named in each row, at 12V, and "
    "<b>50% usable</b>. That 50% is the planning convention for cycle life, not a hard limit: Trojan recommends discharging &quot;20 to 50% of the "
    "batteries rated capacity even though the battery is capable of being cycled to 80%.&quot; Lithium: 12.8V and 85% usable, this site's "
    "figure everywhere. Energy match = lead Ah × 12V × 0.5 ÷ (12.8V × 0.85). Recommended buy = the energy match rounded up to the next class we "
    "track; the cheapest battery open for orders in that class comes from the live catalog.</p>",
    "<p><b>Why the two rules disagree.</b> On these assumptions the energy match is always about 55% of the lead bank's Ah, and the one-third rule "
    "is about 60% of the energy match. The one-third rule makes more sense where lead-acid underdelivers: its rating is for a slow 20-hour "
    "discharge, and it gives less at high current. Trojan's own T-105 sheet lists 225Ah over 20 hours but 185Ah over 5 hours, and 115 minutes "
    "at 75A, about 144Ah. At golf-cart or trolling-motor currents a smaller lithium bank can keep up. For a fridge and lights over a weekend, "
    "lead gets close to its rating and the one-third rule undersizes. For high draws the deciding number is often the "
    "battery's continuous current rating, not its energy, which pushes the buy above the energy match. Dakota Lithium, a battery maker, uses a "
    "simpler half rule (&quot;a 100 Ah battery from Dakota Lithium is equal to 200 Ah in lead acid batteries&quot;), which lands close to the "
    "energy match.</p>",
    "<p class='note'>The one-third rule is a rule of thumb repeated in forum discussion; we could not trace it to one citable post, so it is "
    "labelled, not endorsed. Sizes that look alike can carry different ratings: Trojan's SCS225 is a BCI 30H battery and its 31-AES is a BCI 29, so "
    "check your own battery's label for its Ah.</p>",
    lambda: _t2_src(*_TJ.values(), _TJ_FAQ, _DK_GUIDE),
])


CPAP_FAQS = [
    ("How many watt-hours does a CPAP use per night?",
     f"On ResMed's battery guide an AirSense 10 at 10 cm H2O draws 0.93A at 12V with the humidifier off and 3.66A with it at 8, "
     f"which over 8 hours is about {cpap_wh(0.93):,.0f} Wh and {cpap_wh(3.66):,.0f} Wh, and {cpap_wh(4.92):,.0f} Wh with the heated tube on too. "
     "ResMed prints the amps; the watt-hours are that current times 12V times 8 hours."),
    ("How many nights will a 12V 100Ah battery run an AirSense 10?",
     f"Through ResMed's DC converter, about {cpap_nights(100, cpap_wh(0.93), 'dc'):.0f} nights with the humidifier off and about "
     f"{cpap_nights(100, cpap_wh(3.66), 'dc'):.1f} with it at 8, using 85% of the battery. Test your own setup for a night before relying on it."),
]


def _soc_lede():
    full, half, empty = (soc_spread(r) for r in (SOC_ROWS[0], SOC_ROWS[5], SOC_ROWS[10]))
    return (f"Makers' published charts put a rested 12V LiFePO4 battery at <b>{_v(full[0])}V to {_v(full[1])}V when full</b>, "
            f"<b>{_v(half[0])}V to {_v(half[1])}V at half</b> and <b>about 10V when empty</b>. Those ranges are the honest answer: we put eight "
            "makers' charts side by side below instead of picking one, and they disagree by a tenth of a volt or more at every row. Voltage is a rough "
            "estimate, and only after the battery has rested with no load and no charger; a shunt-based monitor is the accurate gauge. Below: "
            "the chart with every maker's figures, how to read it without fooling yourself, then the cheapest 12V batteries we track per watt-hour.")


def _insert_after(g, heading_start, new):
    i = next(i for i, (h, _) in enumerate(g["sections"]) if h.startswith(heading_start))
    g["sections"] = g["sections"][:i + 1] + list(new) + g["sections"][i + 1:]


def _edit(g, old, new):
    """Swap a sentence in a hand-written section; fail loudly if it moved."""
    for _, blocks in g["sections"]:
        for k, b_ in enumerate(blocks):
            if isinstance(b_, str) and old in b_:
                blocks[k] = b_.replace(old, new)
                return
    raise KeyError(old[:40])


for _g in GUIDES[D12]:
    if _g["slug"] == "battery-runtime-calculator":
        _g["updated"] = "2026-12-29"
        _insert_after(_g, "Worked examples", [RUNTIME_MATRIX_SECTION])
    elif _g["slug"] == "12v-battery-for-cpap":
        _g.update({
            "updated": "2026-12-29",
            "title": "12V Battery for CPAP: Nights per Battery from ResMed's Own Figures",
            "desc": "Watt-hours per night for the ResMed AirSense 10 by humidifier and heated-tube setting, from ResMed's battery guide, and the nights "
                    "that gives on 12V 100Ah to 314Ah batteries through the DC converter or an inverter. Formula shown; confirm your own setup first.",
            "h1": "12V Battery for CPAP: Nights per Battery, from the Maker's Figures",
            "blurb": "ResMed's current draw by setting, turned into watt-hours and nights on 100Ah to 314Ah, with the method shown and the gaps named.",
            "lede": "A battery's voltage and capacity alone do not tell you whether it can safely power your CPAP. Below, ResMed's own battery guide "
                    "gives the AirSense 10's current draw at each humidifier setting, and we turn it into watt-hours and nights openly: about "
                    f"<b>{cpap_wh(0.93):,.0f} Wh</b> a night with the humidifier off and about <b>{cpap_wh(3.66):,.0f} Wh</b> with it at maximum, "
                    "the same machine. We do not recommend a battery here, and these figures are planning arithmetic, not a promise: confirm your "
                    "exact setup with your equipment supplier and test it for a night before relying on it.",
        })
        _insert_after(_g, "Check the exact device", CPAP_SECTIONS)
        _g["faqs"] = list(_g["faqs"]) + CPAP_FAQS
    elif _g["slug"] == "lifepo4-battery-wont-charge-bms":
        _g["updated"] = "2026-12-29"
        _g["lede"] = _g["lede"].replace(
            "Do it soon: Battle Born says to wake a pack <b>within five days</b> of the shutdown.",
            "Do it soon: Battle Born's current manual says to jump a pack <b>within 24 hours</b> of the shutdown (an older Battle Born "
            "article said five days).")
        _insert_after(_g, "How to wake it", BMS_SECTIONS)
        _g["faqs"] = [(q, a.replace("Battle Born says to wake it within five days",
                                    "Battle Born's current manual says to jump it within 24 hours (an older Battle Born article said five days)"))
                      for q, a in _g["faqs"]]
    elif _g["slug"] == "12v-lifepo4-voltage-chart":
        _g["updated"] = "2026-12-29"
        _g["title"] = "12V LiFePO4 Voltage Chart: Every Maker's Figures Side by Side, and Why to Use a Shunt"
        _g["desc"] = ("A 12V LiFePO4 voltage chart with eight makers' published figures side by side, the spread at every 10% of charge, "
                      "charging vs resting vs under load, and why a shunt monitor beats a voltmeter. Prices refreshed {date}.")
        _g["blurb"] = "Eight makers' resting-voltage charts side by side, with the spread shown, and why a voltmeter can't tell 70% from 30%."
        _g["lede"] = _soc_lede
        _i = next(i for i, (h, _) in enumerate(_g["sections"]) if h.startswith("The chart: rested voltage"))
        _g["sections"] = _g["sections"][:_i] + SOC_SECTIONS + _g["sections"][_i + 1:]
        _edit(_g, "On the chart above, 70% reads 13.2V", "On Renogy's chart, 70% reads 13.2V")
        _edit(_g, "Below about 20% the curve drops off a cliff: 12.8V at 20%",
              "Below about 20% the curve drops off a cliff: on Renogy's chart, 12.8V at 20%")
        _g["faqs"] = [(q, "Between 13.0V and 13.2V at rest across the makers' charts we compared, and 40% reads almost the same. That "
                          "flatness is why voltage alone can't pin down a mid-range charge; a shunt monitor or the battery's Bluetooth app counts "
                          "amp-hours and can.") if q.startswith("What voltage is 50%") else (q, a) for q, a in _g["faqs"]]
    elif _g["slug"] == "lifepo4-vs-lead-acid-cost":
        _g["updated"] = "2026-12-29"
        _insert_after(_g, "Making the swap", [LEAD_SECTION])

# ---------- Tier 3 data products, batch 5 (Dec 29, 2026) ----------
# Items 14, 15 and 17 of the Dec 28 community deep dive. Nothing here is
# measured by us. Test results are other people's published tests, each with
# its tester, date and link; warranty terms, cycle ratings and balancer specs
# are the makers' own words. Every source below was read on T3_CHECKED. Prices
# and $/Wh come from the live catalog at build time, as on every table.
T3_CHECKED = "Dec 29, 2026"
T3_NS = f"Not stated in the maker's published guidance (checked {T3_CHECKED})"


def _t3_src(docs, label="Sources"):
    return (f"<p class='note'>{label}, read {T3_CHECKED}: "
            + "; ".join(f'<a href="{u}" rel="nofollow noopener">{t}</a>' for t, u in docs) + ".</p>")


def _by_url(url):
    """The live catalog row for a maker URL, from whichever voltage pool holds it."""
    for seg in ("12v", "24v", "48v", "rack"):
        for p in POOLS.get(seg, []):
            if p["url"].split("?")[0] == url:
                return p
    return None


# Item 14: tested vs rated. A result is listed only when its measured figure
# can be read in text or a published table, and the tested unit maps to one
# listing we track. "wh" is the tester's own Wh figure; when a tester gives
# only Ah, measured Wh is Ah x the pack's nominal voltage (printed on the page).
CAP_TESTS = [
    {"url": "https://www.eco-worthy.com/products/eco-worthy-12v-314ah-metal-case-lifepo4-lithium-battery-with-bluetooth-and-low-temp-protection",
     "rated": 314, "volts": 12.8, "ah": 330, "wh": None, "shown": "330 Ah",
     "tester": "Cleversolarpower (Nick)", "date": "Video published Aug 1, 2026",
     "how": "Discharge current not stated in the description",
     "src": ("YouTube description, \"This 12V 314Ah from Eco-Worthy makes big claims\"", "https://www.youtube.com/watch?v=j2h8yLO9bxc"),
     "quote": "The battery actually delivered 330 amp hours, about 5% more than its rating",
     "match": "Named as the Eco-Worthy 12V 314Ah at $450; the video's battery link opens Eco-Worthy's Bluetooth 314Ah listing, which is the EnergyRock."},
    {"url": "https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery",
     "rated": 100, "volts": 51.2, "ah": 98.6, "wh": 5080, "shown": "98.6 Ah (5,080 Wh)",
     "tester": "Charged Reviews", "date": "Test started Nov 2, 2026",
     "how": "20A discharge (0.2C) to 40V, room set to 75°F",
     "src": ("Charged Reviews battery leaderboard", "https://chargedreviews.com/leaderboard"),
     "quote": "98.6% of 100 Ah ... Measured by Charged Reviews on one unit. Not a certification.",
     "match": "Model recorded by the tester as the Cubix100 48V 100Ah (ECO-LFP4810002)."},
    {"url": "https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery",
     "rated": 100, "volts": 51.2, "ah": 105.989, "wh": None, "shown": "105.99 Ah on the first of ten cycles; 107.71 to 108.29 Ah on cycles 2 to 10",
     "tester": "Will Prowse (willapproved.com)", "date": "Page first published Aug 26, 2026; test date not stated",
     "how": "100A charge and 100A discharge, ten cycles",
     "src": ("Will Prowse, 48V UL certified batteries page, capacity table", "https://willapproved.com/batteries/48v-ul-certified/"),
     "quote": "This test was done at 100A charge and 100A discharge.",
     "match": "Named as the Ecoworthy Cubix 100. We use the lowest of the ten results for the tested $/Wh."},
    {"url": "https://www.vatrerpower.com/products/vatrer-51-2v-100ah-lifepo4-lithium-solar-battery-built-in-100a-bms-max-5120w-load-power",
     "rated": 100, "volts": 51.2, "ah": 104, "wh": None, "shown": "104 Ah",
     "tester": "Cleversolarpower (Nick)", "date": "Review video published Nov 3, 2026",
     "how": "Full capacity test after top balancing the cells; current not stated",
     "src": ("Cleversolarpower, best 48V 100Ah batteries", "https://cleversolarpower.com/best-48v-100ah-batteries/"),
     "quote": "Tested at 104Ah, with Cornex cells, laser-welded busbars and a JBD BMS with 70mA balancing.",
     "match": "The reviewer's store link opens this exact Vatrer listing."},
]

# Every tester source checked for item 14 and why it is not in the table.
CAP_UNUSED = [
    ("Will Prowse, YouTube (LiTime 12V 100Ah, Mini, 460Ah, TM and marine; Eco-Worthy rack; Redodo 165Ah; 12V 300Ah buyers guide; Vatrer and Cubix rack test)",
     "The measured figure is only shown in the video. The descriptions and pinned comments do not state it."),
    ("Will Prowse, budget 100Ah tournament", "Results are posted on a forum thread that refused our request, and the batteries are not models we track."),
    ("Will Prowse, Eco-Worthy 12V 280Ah (290.2Ah measured)", "Not a model we track."),
    ("Charged Reviews, Eco-Worthy Cubix100 Pro (104.5 Ah)", "The tester did not record the version, and the listing we track is the Pro V3, so we cannot say it is the same battery."),
    ("Charged Reviews, Vatrer Classic (102.8 Ah) and Vatrer New (101.8 Ah)", "The tester lists both as \"No confirmed match yet\", with the model not recorded."),
    ("Cleversolarpower, LiTime 12V 100Ah Group 24 Smart and TM, Eco-Worthy 12V 100Ah", "No measured figure in the text. Eco-Worthy also told him the 100Ah unit was an older version."),
    ("Cleversolarpower, Vatrer 12V 300Ah, SOK and others", "Not models we track."),
    ("HOBOTECH, YouTube (LiTime Mini 100Ah and 230Ah Plus, Redodo 100Ah Smart and 200Ah Plus, SunGoldPower heated 100Ah, Eco-Worthy rack)",
     "No measured figure in the description or pinned comment."),
    ("Lithium Solar, YouTube (LiTime 12V 100Ah Smart, SunGoldPower 48V rack)", "No measured figure in the text."),
    ("Off-Grid Garage, YouTube", "No test of a brand we track was found."),
    ("Mortons on the Move, July 2024 (LiTime and Renogy 12V 100Ah at 100A)",
     "The figures are in a chart on a page that now refuses requests, the LiTime model is not named beyond \"12V 100Ah\", and the Renogy tested was an older model we do not track."),
    ("Minute Man Solar, Renogy 12V 300Ah Core Mini", "The description gives only an approximate first-run figure (\"about 280Ah\") and not the result of the repeat tests."),
    ("Panbo, LiTime 12V 200Ah basic (202.4Ah, March 2023)", "An older non-Bluetooth version; we track the Bluetooth and Xtra Mini 200Ah."),
    ("Ruby's Adventures Unplugged, Mikes Solar Garage, Notebookcheck, CleanTechnica and 20 smaller channels (Redodo, BougeRV, BLUETTI B1210/B1232, Renogy Pro, SunGoldPower, LiTime 165Ah and 230Ah)",
     "No measured figure in any text we could read."),
]


def _cap_wh(t):
    return t["wh"] or t["ah"] * t["volts"]


def cap_table():
    body, hand = [], []
    for t in sorted(CAP_TESTS, key=lambda t: (t["volts"], t["url"], t["tester"])):
        p = _by_url(t["url"])
        mwh = _cap_wh(t)
        pct = t["ah"] / t["rated"] * 100
        if p and p.get("available", True):
            hand += [p] if p.get("checked") else []
            price = (f'<span class="pricedata">{m(p["price"])}<br>${H["ppw"](p):.3f}/Wh rated</span>')
            tested = f'<span class="pricedata"><b>${p["price"] / mwh:.3f}/Wh</b></span>'
            who = name(p)
        else:
            price, tested = "Not open for orders today", "Not computed"
            who = H["esc"](p["title"]) if p else "Listing not in today's catalog"
        body.append([who, f'{t["rated"]} Ah', f'{t["shown"]}<br><span class="muted">{pct:.1f}% of rating</span>',
                     f'{t["tester"]}<br>{t["date"]}<br><span class="muted">{t["how"]}</span><br>'
                     f'<a href="{t["src"][1]}" rel="nofollow noopener">{t["src"][0]}</a>',
                     price, tested, "One unit. Your battery may come from a different batch."])
    return (table(["Battery (live listing)", "Rated", "Measured", "Tester, date, method and source", "Price today", "Tested $/Wh", "Caveat"],
                  body, (1, 4, 5))
            + "<p class='note'>Tested $/Wh = today's price ÷ measured watt-hours. Measured watt-hours are the tester's own figure where one is "
              "published (Charged Reviews); otherwise measured Ah × the pack's nominal voltage (12.8V or 51.2V). Rated $/Wh uses the maker's label, "
              "as every other table on this site does. Prices come from the makers' stores and refresh with every table.</p>"
            + H["hand_checked_note"](hand))


def cap_quotes():
    items = "".join(f'<li><b>{t["tester"]}</b>: &quot;{t["quote"]}&quot; {t["match"]}</li>' for t in CAP_TESTS)
    return "<ul>" + items + "</ul>"


def cap_unused():
    return table(["Tester and what we looked for", "Why it is not in the table"], [[a, b] for a, b in CAP_UNUSED])


def _cubix_gap():
    c = [t for t in CAP_TESTS if "Cubix100 48V" in t["match"] or "Cubix 100" in t["match"]]
    lo, hi = min(t["ah"] for t in c), max(t["ah"] for t in c)
    return (f"<p>Two testers measured the same model, Eco-Worthy's Cubix100 48V 100Ah, and got <b>{lo:g} Ah</b> and <b>{hi:.2f} Ah</b> on their first run, "
            f"about {(hi - lo) / lo * 100:.0f}% apart. They were different units, bought at different times, tested different ways: Charged Reviews "
            "discharged at 20A to 40V; Will Prowse charged and discharged at 100A for ten cycles. Neither result is wrong. Together they show why one "
            "sample is one sample, and why a single good or bad test tells you about one battery, not every battery sold under that name.</p>")


CAP_GUIDE = {
    "slug": "lifepo4-tested-vs-rated-capacity",
    "updated": "2026-12-29",
    "title": "Tested vs Rated Capacity: LiFePO4 Batteries Priced on Measured Watt-Hours",
    "desc": "Published capacity tests of LiFePO4 batteries we track: rated Ah, measured Ah, tester, date and link, next to today's price and $/Wh on "
            "measured capacity. One sample per test; we did not test these batteries ourselves.",
    "h1": "Tested vs Rated Capacity: $/Wh on What the Battery Actually Delivered",
    "blurb": "Published capacity tests joined to today's prices, so $/Wh can be read on measured capacity. Every result is one tested unit.",
    "lede": ("<b>We did not test these batteries ourselves. This page collects published capacity tests by named testers and prices the result.</b> "
             "One tested sample is one sample: results vary by batch, by the current the tester used, and by when the battery was made. "
             "Each row below is a battery we track at its maker's store, with the rated amp-hours, what one tester measured, who tested it, when, "
             "and a link to the test, then today's price per rated watt-hour and per measured watt-hour. The table is short on purpose: a result is "
             "listed only when the measured figure can be read in the tester's own text or table and the tested unit matches a listing we price. "
             f"Sources read {T3_CHECKED}."),
    "filter": None,
    "sections": [
        ("Rated vs measured, priced today", [
            "<div class='caveat'><p><b>Read this before the table.</b> Every row is one battery tested by one person. A battery made in another batch, "
            "or tested at another current or temperature, can deliver more or less. A result here is evidence about that unit, not a rating for the model, "
            "and not a promise about the battery you will receive.</p></div>",
            cap_table,
        ]),
        ("Same model, two testers: why one sample is one sample", [_cubix_gap]),
        ("What each tester wrote", [
            "<p>The line each figure comes from, so you can check it against the source:</p>", cap_quotes,
            "<p>Two things to know about the testers. Several earn affiliate commissions on the batteries they review, and Will Prowse's pages link to "
            "Charged Reviews, so the two are not fully independent. Charged Reviews says of its own figures that it has not stated the tester's "
            "accuracy, \"so a small difference may not mean much.\"</p>",
        ]),
        ("Tests we checked and could not use", [
            "<p>Most published capacity tests state the measured figure only inside the video. We list a result only when the number can be read in "
            "text or a published table and the battery matches a listing we track, so these are left out:</p>", cap_unused,
        ]),
        ("How to read any capacity test", [
            "<ul><li><b>The method matters.</b> Note the current, the cutoff voltage and the temperature, and compare tests run the same way. The two Cubix100 results above used 20A and 100A, so they are not a like-for-like pair.</li>"
            "<li><b>The first cycle is not the last.</b> Will Prowse's Cubix100 gave 105.99 Ah on its first cycle and about 108 Ah after that. Cleversolarpower top-balances a pack before testing so that drift in shipping does not lower the result.</li>"
            "<li><b>A listing can change under the same name.</b> Cells and BMS boards can be revised without a new model name, so check the test date against when you buy.</li>"
            "<li><b>Above the label is common here.</b> Three of the four results on this page beat the rating. A result well under the rating on your own battery is worth a warranty question.</li></ul>",
            "<p>A capacity test also says nothing about safety. For what teardowns found inside budget packs, see <a href=\"/are-cheap-lifepo4-batteries-safe/\">are cheap "
            "LiFePO4 batteries safe?</a>. For what a maker owes you if a battery comes up short, see the <a href=\"/lifepo4-battery-warranty/\">LiFePO4 battery warranty guide</a>, "
            "which also prices each battery per warranty year.</p>",
        ]),
    ],
    "faqs": [
        ("Do LiFePO4 batteries deliver their rated capacity?",
         "In the published tests on this page, three of the four results came in above the label and one at 98.6% of it. Those are single units: other "
         "batteries of the same model can test differently, and we did not test any battery ourselves."),
        ("What is tested $/Wh?",
         "Today's price divided by the watt-hours one tester measured, instead of the watt-hours on the label. It shows what a battery cost per unit of "
         "energy that was actually delivered in that test."),
        ("Why are so few batteries listed?",
         "Most testers show the measured figure only inside the video. We list a result only when we can read the number in text or a published table and "
         "the tested battery matches a listing we price; everything else is named in the section on tests we could not use."),
    ],
    "related": ["are-cheap-lifepo4-batteries-safe", "lifepo4-battery-warranty", "cheapest-12v-lifepo4-battery"],
}
GUIDES[D12].append(CAP_GUIDE)


# Item 17: balancer table. The makers' own manuals and product pages only.
# A reviewer's teardown figure is named in the prose as a reviewer's figure.
_BAL = {
    "victron": ("Victron, Lithium Battery Smart manual, appendix: cell balancing", "https://www.victronenergy.com/media/pg/Lithium_Battery_Smart/en/appendix.html"),
    "eg4": ("EG4, LL-S 48V 100Ah user manual, version 2.3.5", "https://eg4electronics.com/wp-content/uploads/2024/04/EG4%C2%AE-LL-S-100AH-User-Manual.pdf"),
    "epoch": ("Epoch, 12V 334Ah MC Essential technical data sheet, Rev 8 (October 1, 2026)", "https://cdn.shopify.com/s/files/1/0251/0484/2798/files/Epoch_12334A-MC_Technical_Data_Sheet_Rev8.pdf"),
    "ew_pro": ("Eco-Worthy, Cubix100 Pro V3 user manual, A-1-V4.01", "https://cdn.shopify.com/s/files/1/0253/9752/6580/files/Cubix_100_Pro_V3_User_Manual_online_A-1-V4.01.pdf"),
    "ew_cubix": ("Eco-Worthy, Cubix100 manual", "https://cdn.shopify.com/s/files/1/0593/1096/4906/files/Eco-Worthy_Cubix_100_Manual_online-26.03.17.pdf"),
    "ew_12": ("Eco-Worthy, 12V 100Ah manual", "https://cdn.shopify.com/s/files/1/0253/9752/6580/files/1100700112_12V_100AH-min.pdf"),
    "bb": ("Battle Born, BB10012 manual, revision 038 (August 12, 2026)", "https://battlebornbatteries.com/cdn/shop/files/BB10012_BB1002H_Manual.pdf"),
    "ren_tm": ("Renogy, 12.8V 100Ah trolling battery manual, A1 (April 21, 2025)", "https://www.renogy.com/cdn/shop/files/12.8V_100Ah_TM_Battery_UM.pdf"),
    "ren_pro": ("Renogy, Pro Series 12.8V 100Ah manual, A1 (October 10, 2024)", "https://www.renogy.com/cdn/shop/files/UM_12V_20100Ah_20Pro_20Series_20Battery_A0_230707.pdf"),
    "wc": ("WattCycle, 12V series battery user manual V2.8 (December 9, 2026)", "https://cdn.shopify.com/s/files/1/0812/7420/8552/files/WattCycle_12V_Series_Battery_User_Manual_-_V2.8_-_2026.12.09_1.pdf"),
    "sg48": ("SunGoldPower, SG48100P 48V 100Ah user manual", "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf"),
    "sg12": ("SunGoldPower, 12V/24V LiFePO4 battery instructions", "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/12V24V_LiFePO4_BatteryInstruction-20261229.pdf"),
    "lt": ("LiTime, 12.8V 100Ah user manual", "https://cdn.shopify.com/s/files/1/0667/7220/5788/files/LiTime_12.8V_100Ah_Battery_-_User_Manual.pdf"),
    "lt_g24": ("LiTime, 12.8V 100Ah Group 24 Smart user manual", "https://cdn.shopify.com/s/files/1/0667/7220/5788/files/LiTime_12.8V_100Ah_Group24_Smart_Battery_-_User_Manual_2504c847-4dae-4d82-b48e-e7f0549cde29.pdf"),
    "rd": ("Redodo, 12V 100Ah product manual", "https://cdn.shopify.com/s/files/1/0561/7641/0714/files/Redodo_12V_100ah_lithium_battery_Product_Manual.pdf"),
    "bg": ("BougeRV, ISE212N 12.8V 100Ah manual", "https://cdn.shopify.com/s/files/1/2672/9544/files/ISE212N.pdf"),
    "bl": ("BLUETTI, B1210 user manual", "https://cdn.shopify.com/s/files/1/0558/1199/7864/files/B1210_User_Manual_EN-FR-ES.pdf"),
    "bl32": ("BLUETTI, B1232 user manual", "https://cdn.shopify.com/s/files/1/0536/3390/8911/files/B1232_User_Manual_EN.pdf"),
    "vt12": ("Vatrer, 12V 100Ah self-heating manual", "https://www.vatrerpower.ca/cdn/shop/files/Vatrer_12V_100Ah_Self-Heating_Battery.pdf"),
    "vt48": ("Vatrer, 48V 100Ah server rack manual", "https://www.vatrerpower.ca/cdn/shop/files/Vatrer_48V_100Ah_Server_Rack_Lithium_Battery.pdf"),
    "sok": ("SOK, battery manual (SK12V100 and SK12V206)", "https://cdn.shopify.com/s/files/1/0551/8462/1620/files/SOK_BATTERY_MANUAL_2.pdf"),
    "dk": ("Dakota Lithium, general user manual", "https://dakotalithium.com/cdn/shop/files/Dakota_Lithium_General_User_Manual.pdf"),
    "ef": ("EcoFlow, LFP battery connection guide for third-party 48V systems", "https://cdn.shopify.com/s/files/1/1996/9707/files/EcoFlow_LFP_Battery_Connection_Guide_for_Third-Party_48V_Power_Systems.pdf"),
}
_NS = "Not stated"
# (brand, model or document, balance current, type, when it balances, source keys)
BAL_ROWS = [
    ("Victron", "Lithium Battery Smart 12.8V and 25.6V", "1.8A (the balancing circuits' maximum rating)", "Both: active and passive",
     "Passive from 3.50V per cell, during absorption only. Active from 3.3V or less, for badly unbalanced packs", ["victron"]),
    ("Epoch", "12V 334Ah MC Essential (not its 12V 100Ah)", "2A", "Active", "\"Across the full state-of-charge range\"; at rest not stated", ["epoch"]),
    ("Eco-Worthy", "Cubix100 Pro V3 48V 100Ah rack", "3A maximum", "Active in the spec table; the same manual also describes a passive balancer from 3.40V at a 30mV gap",
     "Spec table: cell difference of 10mV or more", ["ew_pro"]),
    ("EG4", "LL-S 48V 100Ah rack", "120mA", "Passive", "When cells differ by more than 40mV; \"always done automatically\"", ["eg4"]),
    ("Eco-Worthy", "Cubix100 48V 100Ah rack", _NS, _NS, "\"60mV charging equalization\" (while charging, at a 60mV gap)", ["ew_cubix"]),
    ("SunGoldPower", "SG48100P 48V 100Ah rack", _NS, _NS, "Starts at 3,500mV per cell and a 30mV gap; both adjustable", ["sg48"]),
    ("Battle Born", "BB10012 12V 100Ah", _NS, "Passive", "Top of each charge, above about 14.2V (14.2V to 14.6V)", ["bb"]),
    ("Renogy", "12.8V 100Ah trolling and Pro Series 100Ah", _NS, "Passive (bypass resistor, pulsed)", "Only while charging, from 3.4V per cell; the Pro manual says float keeps balancing", ["ren_tm", "ren_pro"]),
    ("WattCycle", "12V 100Ah models (314Ah and 348Ah are active)", _NS, "Passive on the 100Ah models", _NS, ["wc"]),
    ("LiTime", "12V 100Ah and Group 24 Smart", _NS, _NS, _NS, ["lt", "lt_g24"]),
    ("Redodo", "12V 100Ah", _NS, _NS, _NS, ["rd"]),
    ("Eco-Worthy", "12V 100Ah", _NS, _NS, _NS, ["ew_12"]),
    ("SunGoldPower", "12V 100Ah", _NS, _NS, _NS, ["sg12"]),
    ("BougeRV", "12V 100Ah (ISE212N)", _NS, _NS, _NS, ["bg"]),
    ("BLUETTI", "B1210 and B1232 12V", _NS, _NS, _NS, ["bl", "bl32"]),
    ("Vatrer", "12V 100Ah self-heating and 48V 100Ah rack", _NS, _NS, "The product page says only \"automatic cell balancing\"", ["vt12", "vt48"]),
    ("SOK", "SK12V100 and SK12V206", _NS + " in the manual", _NS, _NS + " in the manual (SOK's support article did not load on Dec 29)", ["sok"]),
    ("Dakota Lithium", "12V batteries", _NS, _NS, _NS, ["dk"]),
    ("EcoFlow", "LFP battery for 48V systems", _NS, _NS, _NS, ["ef"]),
]
BAL_ALSO = ("Also checked, nothing stated: Power Queen's 12V 100Ah product pages and FAQ (it links no manual of its own), and Epoch's 12V 100Ah "
            "data sheet and manual. Ampere Time, LiTime's old name, no longer hosts documents.")


def bal_table():
    body = [[f"<b>{b}</b>", mdl, cur, typ, when, "<br>".join(f'<a href="{_BAL[k][1]}" rel="nofollow noopener">{_BAL[k][0]}</a>' for k in ks)]
            for b, mdl, cur, typ, when, ks in BAL_ROWS]
    stated = sum(1 for r in BAL_ROWS if not r[2].startswith(_NS))
    return (table(["Brand", "Model or document", "Balance current", "Active or passive", "When it balances", "Maker's source"], body)
            + f"<p class='note'>\"Not stated\" means not stated in the maker's published guidance (checked {T3_CHECKED}). {BAL_ALSO} "
              f"{stated} of the {len(BAL_ROWS)} rows give a current.</p>")


BAL_SECTION = ("Balance current by brand: what the makers publish (checked Dec 29, 2026)", [
    "<p><b>The finding is the gap.</b> We read the manuals and product pages of every brand we track, plus the ones owners compare them with, for three "
    "facts: how much current the balancer moves, whether it is active or passive, and whether it balances at rest or only while charging. "
    "Most makers publish none of the three. Four rows give a current: Victron's Lithium Battery Smart line, one large Epoch 12V pack and two 48V rack modules. "
    "None of the brands whose prices we track publishes a balance current for any 12V battery. "
    "Buyers cannot compare what makers will not publish, so the honest table is mostly blank, and the blanks are the result.</p>",
    bal_table,
    "<p>Why the number matters: a passive balancer bleeds the high cell through a resistor, and the published ones work only near full or above a set cell gap. "
    "At 120mA (EG4's published figure), closing a 1Ah gap between cells takes over eight hours at the top of charge; at Victron's 1.8A it takes "
    "about half an hour. That is our arithmetic on the makers' figures, and real packs balance only part of each charge, so expect longer. "
    "A reviewer who opened a Vatrer 48V rack pack reported a JBD BMS with 70mA balancing "
    "(<a href=\"https://cleversolarpower.com/best-48v-100ah-batteries/\" rel=\"nofollow noopener\">Cleversolarpower</a>); that is a teardown figure, not Vatrer's published spec.</p>",
    "<p>What to do without a number: assume balancing happens only near full and only while charging, give the battery long absorption time now and then "
    "(the steps above), and for a series string, which nothing inside the batteries balances, budget for an external balancer. The "
    "<a href=\"https://48vlifepo4battery.com/golf-cart-lithium-battery-calculator/\">48V golf cart calculator</a> prices one into the true cost of a 4 × 12V string.</p>",
])

# Item 15: warranty-adjusted value. Warranty years come from each maker's
# warranty page, or its product page where the warranty page names no length
# for the model; cycle ratings from the maker's product page, with the depth
# of discharge the maker states. A model with no published figure is shown as
# not stated and left out of the computed columns, never estimated.
WV_SRC = {
    "litime": ("LiTime, Warranty Policy", "https://www.litime.com/pages/warranty-policy"),
    "renogy": ("Renogy, Limited Warranty for All, version A9", "https://www.renogy.com/cdn/shop/files/RNG-4-243_Limited_warranty_A9_ALL_1__20260519141306.pdf"),
    "redodo": ("Redodo, Warranty Policy", "https://www.redodopower.com/pages/warranty-policy"),
    "ecoworthy": ("Eco-Worthy, Warranty", "https://www.eco-worthy.com/pages/warranty"),
    "sungold": ("SunGoldPower, Warranty &amp; Return", "https://sungoldpower.com/pages/warranty-return"),
    "bluetti": ("BLUETTI, Product Warranty Period", "https://www.bluettipower.com/pages/product-warranty-period"),
}
_SG = "https://www.sungoldpower.com/products/"
_LTP = "https://www.litime.com/products/"
_BRV = "https://www.bougerv.com/products/"
# url -> (warranty years, the maker's words) where the warranty page leaves the
# length to the product page (SunGoldPower's says "12/36 months for different
# Sungoldpower products" without naming which).
WV_YEARS = {
    _SG + "12v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating": (5, "\"5 years warranty\" (product page)"),
    _SG + "12v-200ah-lithium-iron-phosphate-battery-bluetooth-self-heating-ip65": (5, "\"5 years warranty\" (product page)"),
    _SG + "24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65": (5, "\"5 years warranty\" (product page)"),
    _SG + "48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p": (10, "\"10 years warranty\" (product page)"),
    _SG + "sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating": (10, "\"10-year warranty\" (product page)"),
    _SG + "powerwall-x-lithium-battery-51-2v-200ah-sg48200t": (10, "\"10-year Warranty\" (product page)"),
}
# url -> (rated cycles, depth of discharge as a fraction or None, the maker's
# words). "4000+" is entered as 4000, the figure the maker commits to.
WV_CYCLES = {
    _LTP + "litime-12v-100ah-lithium-lifepo4-battery": (4000, 1.0, "4000+ Cycles at 100% DOD"),
    _LTP + "48v-100ah-lithium-home-storage-battery": (4000, 1.0, "4000+ cycles @100%DOD"),
    _SG + "12v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating": (4000, None, "4000+deep cycles"),
    _SG + "12v-200ah-lithium-iron-phosphate-battery-bluetooth-self-heating-ip65": (4000, None, "4000+deep cycles"),
    _SG + "24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65": (4000, None, "4000+deep cycles"),
    _SG + "48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p": (7000, None, "7000 cycles deep cycle"),
    _SG + "sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating": (7000, None, "over 7000 cycles of deep cycling"),
    _SG + "powermax-51-2v-314ah-outdoor-energy-storage-battery-ul1973-ul9540a": (8000, 0.8, "up to 8,000 cycles at 80% depth of discharge"),
    _SG + "powerwall-x-lithium-battery-51-2v-200ah-sg48200t": (8000, None, "over 8000 deep cycles"),
    _BRV + "100ah-lifepo4-battery": (4000, None, "4,000 cycles"),
    _BRV + "12v-lifepo4-lithium-battery": (4000, None, "4000+ recharge cycles"),
}
# Listings whose own text we read on T3_CHECKED. One that is read and gives no
# cycle figure is "not stated"; one we could not read says so instead.
WV_READ = set(WV_CYCLES) | set(WV_YEARS) | {
    "https://www.bluettipower.com/products/bluetti-b1232-lifepo-battery-12-8-v-314-ah",
    "https://www.bluettipower.com/products/lifepo4-lithium-batteries",
    "https://www.bluettipower.com/products/bluetti-b4810-lifepo-battery-51-2-v-100-ah",
    "https://ecoflow.com/products/lfp-battery-for-48v-system",
    _SG + "corex-5-pro-server-rack-48v-100ah-residential-energy-storage-battery-pack",
    _SG + "corex-5-elite-wall-mounted-48v-100ah-residential-energy-storage-battery-pack",
    _BRV + "12v-100ah-lifepo4-battery",
}
# Brands whose warranty page refused our requests on T3_CHECKED.
WV_UNREAD = {b: "Warranty page not read*" for b in ("BougeRV", "Vatrer", "EcoFlow")}
WV_BLOCKED = "Not read*"


def _wv_years(p):
    """(years, source key, note) or (None, source key or None, why)."""
    b, seg, a = p["brand"], _seg_of(p), ah(p)
    u = p["url"].split("?")[0]
    if u in WV_YEARS:
        y, words = WV_YEARS[u]
        return y, ("renogy" if b == "Renogy" else "sungold"), words
    if b == "LiTime":
        floor = {"12v": 20, "24v": 25}.get(seg, 0)
        return (5, "litime", "5 years") if a >= floor else (None, "litime", f"The warranty table starts at {floor}Ah for this voltage")
    if b == "Redodo":
        return 5, "redodo", "5 years, prorated"
    if b == "Eco-Worthy":
        if seg in ("rack", "48v") and re.search(r"cubix|powermega|wallbank|server rack|314ah", p["title"], re.I):
            return 10, "ecoworthy", "10 years (home energy storage list)"
        return 3, "ecoworthy", "3 years (LFP batteries)"
    if b == "BLUETTI":
        mt = re.search(r"\bB(1210|1232|4810)\b", p["title"])
        return (5, "bluetti", f"60 months (B{mt.group(1)})") if mt else (None, "bluetti", "Model not on the warranty list")
    if b == "Renogy":
        return None, "renogy", "Set by SKU (3 to 8 years); SKU not read*"
    if b == "SunGoldPower":
        return None, "sungold", "The warranty page says 12 or 36 months by product without naming which"
    return None, None, WV_UNREAD.get(b, "No warranty length found on the maker's pages")


def _seg_of(p):
    for seg in ("12v", "24v", "48v", "rack"):
        if any(q is p for q in POOLS.get(seg, [])):
            return seg
    return H["segment"](p)


def _wv_row(p):
    y, sk, words = _wv_years(p)
    cyc = WV_CYCLES.get(p["url"].split("?")[0])
    kwh = p["wh"] / 1000
    ppw_ = H["ppw"](p)
    adj = ppw_ / y if y else None
    life = (p["price"] / (cyc[0] * kwh * (cyc[1] or 1))) if cyc else None
    return {"p": p, "y": y, "words": words, "sk": sk, "cyc": cyc, "adj": adj, "life": life}


def _wv_dedupe(rs):
    """One row per battery: listings of the same brand, size, price and terms are
    the same battery sold for different uses (LiTime's truck and RV pages)."""
    out, seen = [], {}
    for r in rs:
        p = r["p"]
        k = (p["brand"], round(ah(p)), p["price"], r["y"], r["cyc"] and r["cyc"][:2], "heat" in H["_row_feats"](p))
        if k in seen:
            seen[k]["dup"] += 1
            continue
        r["dup"] = 0
        seen[k] = r
        out.append(r)
    return out


def _wv_cells(r):
    p, cyc = r["p"], r["cyc"]
    note = "" if r["words"] == f'{r["y"]} years' else f'<br><span class="muted">{r["words"]}</span>'
    w = f'{r["y"]} years{note}' if r["y"] else f'Not stated<br><span class="muted">{r["words"]}</span>'
    if cyc:
        basis = f"{cyc[1] * 100:.0f}% DoD" if cyc[1] else "DoD basis not stated"
        c = f'{cyc[0]:,}<br><span class="muted">{basis}</span>'
    else:
        c = "Not stated in the listing" if p["url"].split("?")[0] in WV_READ else f'<span class="muted">{WV_BLOCKED}</span>'
    adj = f'<span class="pricedata"><b>${r["adj"]:.4f}</b></span>' if r["adj"] else "Excluded"
    life = f'<span class="pricedata"><b>${r["life"]:.3f}</b></span>' if r["life"] else "Excluded"
    more = f'<br><span class="muted">+{r["dup"]} more listing{"s" if r["dup"] > 1 else ""} of the same battery</span>' if r["dup"] else ""
    return [name(p) + more, pr(p), w, c, adj, life]


WV_CLASSES = [("12v", "12V batteries"), ("24v", "24V batteries"), ("48v", "48V batteries"), ("rack", "Server rack batteries")]


def wv_tables():
    out = []
    for seg, title in WV_CLASSES:
        rs = _wv_dedupe([_wv_row(p) for p in rows(seg)])
        if not rs:
            continue
        rs.sort(key=lambda r: (r["adj"] is None, r["adj"] or 0, r["life"] is None, r["life"] or 0, H["ppw"](r["p"])))
        n_adj = sum(1 for r in rs if r["adj"])
        n_life = sum(1 for r in rs if r["life"])
        t = table(["Battery", "Price today ($/Wh)", "Warranty", "Rated cycles", "Warranty-adjusted $/Wh", "Cost per rated lifetime kWh"],
                  [_wv_cells(r) for r in rs], (1, 4, 5))
        cap = (f"<p class='muted'>{len(rs)} batteries open for orders. We could read a published warranty length for {n_adj} of them and a published "
               f"cycle rating for {n_life}. The rest are left out of the computed columns, never estimated.</p>")
        star = ("<p class='muted'>* Not read: the maker's store refused our requests on Dec 29, 2026. Renogy sets each battery's warranty by SKU "
                "in its warranty table, so a Renogy row needs the listing's SKU. These cells fill in when the pages are read again.</p>")
        body = t + cap + star + H["hand_checked_note"]([r["p"] for r in rs])
        out.append(f"<h3>{title}</h3>" + (body if seg == "12v" else f"<details><summary>Show all {len(rs)} {title[0].lower() + title[1:] if seg == 'rack' else title}</summary>{body}</details>"))
    return "".join(out)


def wv_sources():
    docs = [WV_SRC[k] for k in ("litime", "renogy", "redodo", "ecoworthy", "sungold", "bluetti")]
    unread = ", ".join(WV_UNREAD)
    return (_t3_src(docs, "Warranty sources")
            + "<p class='note'>Cycle ratings: each battery's own product page at its maker's store, read "
              f"{T3_CHECKED}; the row links to it. SunGoldPower's general warranty page says 12 or 36 months by product, while its product pages state "
              "5 years (12V and 24V) or 10 years (48V); the table uses the product page, which names the model. "
              + (f"The {unread} warranty pages refused our requests on Dec 29, so those rows show no warranty length. " if unread else "")
              + "The LiTime, Renogy, Redodo, Eco-Worthy and Vatrer stores refused our requests for most product pages on Dec 29, so those cycle "
                "cells say so and stay out of the cost column until they are read. "
              + "Warranty terms change: the maker's current page and the card in your box govern.</p>")


WV_SECTION = ("Warranty-adjusted value: $/Wh per warranty year and cost per rated lifetime kWh", [
    "<p id='warranty-adjusted'>Sticker $/Wh ignores how long the maker stands behind the battery and how many cycles it is rated for. Two more columns fix that, "
    "computed for every battery we track at its maker's store, with the inputs shown:</p>"
    "<ul><li><b>Warranty-adjusted $/Wh</b> = price per Wh ÷ warranty years. Lower is better: it is what each watt-hour costs per year of cover.</li>"
    "<li><b>Cost per rated lifetime kWh</b> = price ÷ (rated cycles × nominal kWh × the depth of discharge the maker states). Where the maker gives "
    "cycles with no depth of discharge, we use its number as-is and mark the basis \"not stated\".</li></ul>",
    "<div class='caveat'><p><b>These are ratings, not predictions.</b> A cycle rating is the maker's claim under its own test conditions, usually to "
    "70% or 80% of original capacity, and most owners never use every cycle before the calendar ends the battery's life. Warranty years are a promise "
    "about defects, and most are prorated after year one (above). Use the columns to compare makers' own claims side by side, not as a cost you will pay.</p></div>",
    wv_tables,
    wv_sources,
])

for _g in GUIDES[D12]:
    if _g["slug"] == "lifepo4-battery-warranty":
        _g["updated"] = "2026-12-29"
        _insert_after(_g, "How the proration math works", [WV_SECTION])
        _g["faqs"] = list(_g["faqs"]) + [
            ("What is warranty-adjusted $/Wh?",
             "The battery's price per watt-hour divided by its warranty years. A $0.20/Wh battery with a 5-year warranty works out to $0.04 per Wh per "
             "year of cover; the table on this page computes it for every battery whose maker publishes a warranty length."),
        ]
        _g["related"] = list(_g["related"]) + ["lifepo4-tested-vs-rated-capacity"]

def home_links(domain):
    """Under each homepage's main table: the two views of it that go past sticker $/Wh."""
    pre = "" if domain == D12 else "https://12vlifepo4battery.com"
    return (f"<p class='muted'>Two more ways to read this table: <a href=\"{pre}/lifepo4-tested-vs-rated-capacity/\">$/Wh on tested capacity</a>, "
            "from published capacity tests by named testers, and "
            f"<a href=\"{pre}/lifepo4-battery-warranty/\">warranty-adjusted value</a>, $/Wh per warranty year and per rated lifetime kWh.</p>")


for _g in GUIDES[D12]:
    if _g["slug"] == "battle-born-alternatives":
        _edit(_g, "collects more teardowns and a checklist for any listing.</p>",
              "collects more teardowns and a checklist for any listing. Capacity results from other named testers, priced on what each battery "
              "measured, are on the <a href=\"/lifepo4-tested-vs-rated-capacity/\">tested vs rated capacity</a> page.</p>")

for _g in GUIDES[D12]:
    if _g["slug"] == "lifepo4-cell-imbalance":
        _g["updated"] = "2026-12-29"
        _insert_after(_g, "When each maker's BMS actually balances", [BAL_SECTION])
    elif _g["slug"] == "are-cheap-lifepo4-batteries-safe":
        _g["updated"] = "2026-12-29"
        _edit(_g, "That is why a single good review of a no-name battery tells you little about the one you will receive.</p>",
              "That is why a single good review of a no-name battery tells you little about the one you will receive. Published capacity tests of "
              "batteries we track, each priced on what it measured, are collected on the <a href=\"/lifepo4-tested-vs-rated-capacity/\">tested vs rated "
              "capacity</a> page, with the same one-sample caveat.</p>")


# ---------- blocks that give look-alike pages their own answer (Dec 29, 2026) ----------
# Category and brand pages shared three quarters of their words. Each block
# below answers the question that one page is for, from the live catalog.
USE_AC = 0.8 * 0.85  # the bank calculators' own rule: 80% of the battery, less 15% in the inverter
_AC_NOTE = ("<p class='muted'>Hours use 80% of the battery and take off 15% for the inverter, the same rule as our "
            "<a href=\"{}\">{}</a>. Your loads go up and down, so treat them as a guide.</p>")


def _size(p):
    """The amp-hours the maker prints on the listing."""
    said = {int(x) for x in re.findall(r"\b(\d{2,3}) ?Ah\b", p["title"], re.I)}
    return said.pop() if len(said) == 1 else round(ah(p))


def _many(segs, **k):
    out = [p for s in segs for p in rows(s, **k)]
    return sorted(out, key=lambda p: (H["ppw"](p), p["price"], p["title"]))


def _low(ps):
    return min(ps, key=lambda p: (p["price"], H["ppw"](p), _perks(p), p["title"])) if ps else None


def _cost(x):
    return f'<span class="pricedata">{m(x)}</span>'


def _exact(x):
    """A price with its cents whenever it has any, for prices that stand next to each other."""
    x = round(abs(x), 2)
    return f"${x:,.0f}" if x == int(x) else f"${x:,.2f}"


def _costx(x):
    return f'<span class="pricedata">{_exact(x)}</span>'


def _prx(p):
    return f'<span class="pricedata">{_exact(p["price"])} (${H["ppw"](p):.3f}/Wh)</span>'


def _cheaper(d, a, b):
    """Which of two is cheaper and by exactly how much. d: the price of a less that of b."""
    return f'<span class="pricedata">{b if d > 0 else a}, by {_exact(d)}</span>' if abs(d) >= .005 else "Same price"


SITE_SEGS = {D12: ("12v",), D24: ("24v",), D48: ("48v", "rack"), RACK: ("rack",)}


# domain -> makers that have a /brand/ page there, set by build_sites.py once it
# knows which pages it makes
BRAND_PAGES = {}


def _brand(domain, brand, text=None):
    """A link to a maker's page, or plain words where that page doesn't exist."""
    text = text or H["esc"](brand)
    return f'<a href="/brand/{H["brand_slug"](brand)}/">{text}</a>' if brand in BRAND_PAGES.get(domain, ()) else text


def brand_lineup(domain, brand):
    """One maker by size, next to the cheapest other maker at that size."""
    segs = SITE_SEGS[domain]
    mine, every = _many(segs, brand=brand), _many(segs)
    body, won, met, seen = [], 0, 0, []
    kind = format_of if domain == D48 else (lambda p: "")
    names = {"rack": " rack", "wall": " wall mount", "golf": " golf cart"}
    for size, k in sorted({(_size(p), kind(p)) for p in mine}):
        ps = [p for p in mine if (_size(p), kind(p)) == (size, k)]
        a = _low(ps)
        bt = _low([p for p in ps if "bt" in H["_row_feats"](p)])
        ht = _low([p for p in ps if "heat" in H["_row_feats"](p)])
        rival = _low([p for p in every if p["brand"] != brand and kind(p) == k and abs(p["wh"] / a["wh"] - 1) <= .06])
        if rival:
            met += 1
            won += a["price"] <= rival["price"]
            seen.append(rival)
        gap = ""
        if rival and abs(rival["price"] - a["price"]) >= 1:
            gap = f'<br><span class="pricedata">{d0(rival["price"] - a["price"])} {"more" if rival["price"] > a["price"] else "less"}</span>'
        same = lambda q: "Same battery" if q and q["url"] == a["url"] else cell(q, "None in stock")
        body.append([f"<b>{size}Ah</b>{names.get(k, '')}", cell(a), same(bt), same(ht), (cell(rival) + gap) if rival else "No one else in stock"])
    if not body:
        return ""
    b = H["esc"](brand)
    lead = (f"{b} is the cheapest maker in {'both' if met == 2 else f'all {met}'} rows where another maker has something similar {to_order(*seen)}." if met > 1 and won == met else
            f"Another maker is cheaper today in {'both' if met == 2 else f'all {met}'} rows we can compare." if met > 1 and not won else
            f"{b} is the cheapest maker in {won} of the {met} rows where another maker has something similar {to_order(*seen)}." if met > 1 else
            f"{b} is the cheapest maker at this size today." if won else
            f"Another maker is cheaper at this size today." if met else "No other maker we track has anything similar in stock today.")
    return (f"<h2>{b} by size, against the cheapest rival</h2><div class='prose'><p>{lead}</p>"
            + table(["Size", f"Cheapest {b}", "With Bluetooth", "With a heater", "Cheapest from another maker"], body) + rule() + "</div>")


def size_matrix(domain, lo, hi, what):
    """Small packs: the cheapest at each size, plain and with features."""
    ps = _many(SITE_SEGS[domain], lo=lo, hi=hi)
    body = []
    for size in sorted({_size(p) for p in ps}):
        r = [p for p in ps if _size(p) == size]
        a = _low(r)
        bt, ht = (_low([p for p in r if f in H["_row_feats"](p)]) for f in ("bt", "heat"))
        same = lambda q: "Same battery" if q and q["url"] == a["url"] else cell(q, "None in stock")
        body.append([f"<b>{size}Ah</b>", f'{a["wh"]:,.0f}Wh', cell(a), same(bt), same(ht)])
    if len(body) < 2:
        return ""
    return (f"<h2>The cheapest {what} at each size</h2><div class='prose'>"
            "<p>Small packs cost more per watt-hour, because the case and the electronics cost about the same whatever goes inside. "
            "Pick the smallest size that does your job, then check the next size up too, because it sometimes costs less.</p>"
            + table(["Size", "Stores", "Cheapest", "With Bluetooth", "With a heater"], body, (1,)) + rule() + "</div>")


def bluetooth_cost(seg, what):
    """What Bluetooth adds, maker by maker, at the same capacity."""
    body = []
    for b, a in sorted({(p["brand"], _size(p)) for p in rows(seg, feats=("bt",))}, key=lambda k: (k[1], k[0])):
        r = [p for p in rows(seg, brand=b) if _size(p) == a and "heat" not in H["_row_feats"](p)]
        w, n = (_low([p for p in r if ("bt" in H["_row_feats"](p)) == yes]) for yes in (True, False))
        if w and n:
            d = w["price"] - n["price"]
            body.append([f"<b>{H['esc'](b)}</b> {a}Ah", cell(n), cell(w),
                         f'<span class="pricedata">{d0(d) + (" more" if d > 0 else " less") if abs(d) >= 1 else "Same price"}</span>'])
    if not body:
        return ""
    return (f"<h2>What Bluetooth costs on {what}</h2><div class='prose'>"
            "<p>Same maker, same size, with and without. Bluetooth shows charge, voltage and temperature on your phone. "
            "The Bluetooth version can also have a different case or model name, so it sometimes costs less. "
            "Without it, a battery monitor with a shunt does the same job for any battery.</p>"
            + table(["Battery", "Cheapest without", "Cheapest with Bluetooth", "Price difference"], body, (3,)) + rule() + "</div>")


# ----- 48V: battery types -----
def format_of(p):
    t = p.get("title") or ""
    if H["segment"](p) == "rack":
        return "rack"
    if p["wh"] >= 14000:
        return "big"
    if re.search(r"wall", t, re.I):
        return "wall"
    if p["wh"] < 4500:
        return "small"
    return "golf" if re.search(r"golf", t, re.I) else "box"


FORMATS = [
    ("rack", "Server rack", "Home or cabin solar that you'll add to. Needs a rack cabinet and bus bars."),
    ("wall", "Wall mount", "One or two batteries with the floor kept clear. The wall has to carry it."),
    ("big", "One big 16kWh unit", "The most storage with the fewest cables. Too heavy to move by hand, so plan the delivery."),
    ("box", "Standard sealed case", "A cabin, boat or shed where one battery is enough."),
    ("golf", "Golf cart", "Carts, UTVs and mowers. Check its amp rating against your controller."),
    ("small", "Small, under 4.5kWh", "Mowers and light carts, or starting small. One is too little for most golf carts."),
]


def formats_mix(pool):
    """The three cheapest per Wh of each type, for the page's price table."""
    out = []
    for key, _, _ in FORMATS:
        r = [p for p in pool if p.get("wh") and is_single(p) and format_of(p) == key]
        out += sorted(r, key=H["ppw"])[:3]
    hot = [p for p in pool if p.get("available", True) and is_single(p) and "heat" in H["_row_feats"](p)]
    best = min(hot, key=H["ppw"], default=None)
    if best and best["url"] not in {p["url"] for p in out}:
        out.append(best)
    return sorted(out, key=H["ppw"])


def _formats():
    ps, body = _many(SITE_SEGS[D48]), []
    for key, label_, job in FORMATS:
        r = [p for p in ps if format_of(p) == key]
        if r:
            a, v = _low(r), min(r, key=H["ppw"])
            body.append([f"<b>{label_}</b>", cell(a), "Same battery" if v["url"] == a["url"] else cell(v), str(len(r)), job])
    if len(body) < 3:
        return ""
    return ("<h2>Every type of 48V battery, priced today</h2><div class='prose'>"
            + table(["Type", "Lowest price", "Lowest price per Wh", "Listings", "Buy it for"], body, (3,)) + rule()
            + "<h3>Which one fits</h3><ul>"
            "<li><b>Home backup or solar:</b> rack, wall mount or a 16kWh unit. Check that your inverter's maker lists the battery first.</li>"
            "<li><b>Golf cart:</b> only a battery sold for carts. The <a href=\"/golf-cart-batteries/\">golf cart table</a> ranks them, and "
            "<a href=\"/36v-vs-48v-golf-cart-battery/\">36V vs 48V</a> helps if you aren't sure what your cart runs on.</li>"
            "<li><b>One battery for a cabin or boat:</b> a sealed case is simplest. You can still <a href=\"/48v-lifepo4-series-parallel-guide/\">add a second one in parallel</a>.</li></ul>"
            f"<p>Shopping by maker instead? {_brand(D48, 'SunGoldPower', 'SunGoldPower&#x27;s 48V batteries')} come as rack, wall mount and 16kWh units. "
            f"{_brand(D48, 'Eco-Worthy', 'Eco-Worthy&#x27;s 48V range')} has 100Ah rack batteries and a 16kWh unit. "
            f"{_brand(D48, 'LiTime', 'LiTime&#x27;s 48V range')} is mostly golf cart and marine batteries.</p>"
            "<p>Leaning toward a rack? Our server rack site explains <a href=\"https://serverrackbatteries.com/what-is-a-server-rack-battery/\">what a server rack battery is</a>, "
            "compares <a href=\"https://serverrackbatteries.com/server-rack-vs-wall-mount-battery/\">rack against wall mount</a>, and ranks every rack model we track.</p></div>")


def _cheapest_type():
    ps = _many(SITE_SEGS[D48])
    best = {k: min(r, key=H["ppw"]) for k, _, _ in FORMATS if (r := [p for p in ps if format_of(p) == k])}
    order = sorted(best, key=lambda k: H["ppw"](best[k]))
    names = {k: n for k, n, _ in FORMATS}
    a, z = order[0], order[-1]
    return (f"{names[a]}, at ${H['ppw'](best[a]) * 1000:,.0f} per kWh today ({label(best[a])}{later(best[a])}). "
            f"The dearest is {names[z][0].lower() + names[z][1:]}, where the best price is ${H['ppw'](best[z]) * 1000:,.0f} per kWh.")


# ----- 48V: home backup -----
_CUBIX = "https://www.eco-worthy.com/products/eco-worthy-51-2v-100ah-lifepo4-lithium-battery-5-12kwh-capacity-server-rack-battery"
# Limits read on the maker's own page for models without one in COLD_SPECS.
MODEL_PARALLEL = {
    _CUBIX: 32,  # after a software and app update
    "https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973": 32,
    _SGM: 63,
    "https://www.vatrerpower.com/products/vatrer-48v-100ah-self-heating-lifepo4-lithium-solar-battery": 10,
    "https://www.vatrerpower.com/products/vatrer-51-2v-100ah-lifepo4-lithium-solar-battery-built-in-100a-bms-max-5120w-load-power": 10,
}


def _fits(p, n):
    """Whether this model's own maker page or manual says n may run in parallel.
    A brand-wide rule isn't enough, because models differ."""
    import content_data  # it imports this module, so only once both are loaded
    limit = (content_data.cold_spec(p) or {}).get("par") or MODEL_PARALLEL.get(p["url"])
    return n == 1 or bool(limit and n <= limit)


def _need(kwh, p):
    """How many of one battery hold at least this much."""
    return math.ceil(kwh * 1000 / p["wh"] - 1e-9)


def _bank(kwh):
    """Cheapest identical home batteries in stock that hold at least this much,
    in a number the maker allows in parallel. None when there is no such set."""
    ps = [p for p in _many(SITE_SEGS[D48]) if p["wh"] >= 4500 and not re.search(r"golf|marine", p["title"], re.I)]
    opts = [(n, p) for p in ps if _fits(p, n := _need(kwh, p))]
    return min(opts, key=lambda o: (o[0] * o[1]["price"], o[0]), default=None)


_NO_SET = "No set you can order today reaches this"
_ALLOWED = "in a number the maker says can run in parallel"
_AT_BATTERY = ("Use per day is what leaves the battery. If your number comes from a power bill or a plug-in meter, divide it by 0.88 first, "
               "because the inverter loses about 12%.")


def _backup_hours():
    body = []
    for kwh in (5, 10, 16, 30):
        got = _bank(kwh)
        if not got:
            continue
        n, p = got
        wh = n * p["wh"]
        body.append([f"<b>{wh / 1000:.0f}kWh</b>", (f"{n} × " if n > 1 else "") + name(p), _cost(n * p["price"])]
                    + [_hrs(wh * USE_AC / w) for w in (300, 700, 1500)])
    if not body:
        return ""
    return ("<h2>What a home backup battery costs, and how long it runs</h2><div class='prose'>"
            f"<p>Each row is the cheapest set of matching batteries you can order, {_ALLOWED}. The inverter, wiring and installer are extra.</p>"
            + table(["Bank", "Cheapest set today", "Batteries cost", "Hours at 300W", "Hours at 700W", "Hours at 1,500W"], body, (2, 3, 4, 5))
            + "<p><b>Before you buy any of these,</b> check that your inverter's maker lists the battery, or that it can run a lithium battery by voltage alone.</p>"
            + _AC_NOTE.format("/48v-battery-bank-calculator/", "battery bank calculator")
            + "<p>Not sure what your house pulls? 300W is about a fridge, lights and internet. A furnace fan adds roughly 400W while it runs. "
            "The <a href=\"/whole-home-battery-backup/\">whole-home guide</a> adds up bigger loads, and "
            "<a href=\"/home-battery-system/\">DIY vs installed</a> prices the rest of the system.</p>"
            f"<p>Rather stay with one maker? {_brand(D48, 'Eco-Worthy')} and {_brand(D48, 'SunGoldPower')} "
            "each sell both 100Ah rack batteries and a 16kWh unit, and those pages rank every 48V model we track from them by price per watt-hour.</p>"
            + RULE_ORDER + "</div>")


def _solar_fill(seg, sizes, volts_, links):
    """Panels and controller for a one-day refill."""
    body = []
    for lo, hi, n in sizes:
        p = cheapest(seg, lo, hi)
        if not p:
            continue
        wh = p["wh"] * n
        w = -(-wh / (5 * .85) // 50) * 50
        amps = w / volts_
        std = next((s for s in (30, 40, 50, 60, 80, 100, 150, 200) if s >= amps * 1.1), None)
        body.append([cell(p) if n == 1 else f"{n} × {name(p)}<br>{_cost(n * p['price'])}", f"{wh:,.0f}Wh", f"{w:,.0f}W<br>{-(-w // 400):.0f} × 400W", f"{amps:.0f}A",
                     f"{std}A" if std else "More than one"])
    if not body:
        return ""
    return ("<h2>How many solar panels it takes</h2><div class='prose'>"
            "<p>Panels that refill an empty battery in one sunny day, counting 5 hours of full sun and 15% lost along the way. "
            "Winter sun can be half that, so off-grid systems usually go bigger.</p>"
            + table(["Cheapest to order at this size", "Stores", "Solar panels", "Charging current", "Charge controller"], body, (1, 2, 3, 4))
            + f"<p class='muted'>Watts = battery Wh ÷ 5 hours ÷ 0.85, rounded up to the next 50W. Amps = panel watts ÷ {volts_}V, and the controller has at least 10% to spare. "
            "Before you buy, check the battery's own charge limit and the controller's highest panel voltage.</p>" + links + "</div>")


def _heated48():
    ps = _many(SITE_SEGS[D48], feats=("heat",))
    rack = [p for p in ps if format_of(p) == "rack"]
    other = [p for p in ps if format_of(p) != "rack" and not re.search(r"golf", p["title"], re.I)]
    golf = [p for p in ps if re.search(r"golf", p["title"], re.I)]
    sm = _low(other)
    volt = ("A sealed case. Its label says 48.0V, not 51.2V, so it needs a lower charge voltage. Our <a href=\"/how-to-charge-48v-lifepo4-battery/\">charging guide</a> has the number."
            if sm and sm["brand"] == "Renogy" and _size(sm) == 50 else "A sealed case.")
    body = [["<b>Solar bank in a shed, barn or garage</b>", cell(_low(rack)), "Rack batteries. Every one in the bank needs the heater."],
            ["<b>One small battery in a cold spot</b>", cell(sm), volt],
            ["<b>Golf cart in a cold garage</b>", cell(_low(golf), "None names a heater"),
             "Charge it above freezing instead. The <a href=\"/golf-cart-lithium-winter-storage/\">winter storage guide</a> has each maker's advice."]]
    return ("<h2>Which heated 48V battery fits where</h2><div class='prose'>"
            "<p>You need a heater only if the battery has to <b>charge</b> below 32°F (0°C). It can power things in the cold without one.</p>"
            + table(["Where it lives", "Cheapest heated one to order", "Good to know"], body)
            + "<p>Not sure your spot is cold enough? Our rack site has a simple "
            "<a href=\"https://serverrackbatteries.com/rack-battery-winter-heating-guide/\">test by location</a>, and shows what each maker charges for the heater.</p>"
            + RULE_ORDER + "</div>")


# ----- server rack -----
def _bank_by_brand():
    body = []
    for b in sorted({p["brand"] for p in rows("rack")}):
        p = cheapest("rack", brand=b)
        body.append((p["price"], [f"<b>{H['esc'](b)}</b>", cell(p)]
                     + [f'{_cost(n * p["price"])}<br>{n * p["wh"] / 1000:.1f}kWh' if _fits(p, n) else "Ask the maker" for n in (2, 4, 6)]
                     + [f'<span class="pricedata">${H["ppw"](p) * 1000:,.0f}</span>']))
    title = "<h2>What a home battery bank costs, by brand</h2><div class='prose'>"
    if not body:
        return title + NO_STOCK + "</div>"
    body.sort(key=lambda r: r[0])
    p = cheapest("rack")
    hrs = [[f"{n * p['wh'] / 1000:.0f}kWh, {n} batteries"] + [_hrs(n * p["wh"] * USE_AC / w) for w in (500, 1000, 2000)] for n in (1, 2, 4, 6) if _fits(p, n)]
    hrs[0][0] = hrs[0][0].replace("batteries", "battery")
    return (title +
            "<p>Every bank here is one model repeated, because different brands don't share the load evenly. Prices are for the batteries only. "
            "“Ask the maker” means we found no parallel limit for that model that allows this many.</p>"
            + table(["Brand", "Its cheapest rack battery", "Two", "Four", "Six", "Per kWh"], [r for _, r in body], (2, 3, 4, 5))
            + "<h3>How long each size lasts</h3>"
            + table(["Bank", "At 500W", "At 1,000W", "At 2,000W"], hrs, (1, 2, 3))
            + _AC_NOTE.format("/how-many-server-rack-batteries/", "rack battery calculator")
            + "<p>You'll also need a rack or cabinet, bus bars, breakers and a 48V hybrid inverter. "
            "<a href=\"/server-rack-battery-vs-powerwall-cost/\">Rack bank vs Powerwall</a> adds up the whole bill, "
            "and <a href=\"/where-to-install-server-rack-battery/\">where you can install one</a> covers the code limits.</p>" + RULE_ORDER + "</div>")


def _pack_n(p):
    """How many batteries this listing says it holds. 0: it is a pack, and its title doesn't say how many."""
    x = re.search(r"\b([2-9]) ?(?:[x×]|-? ?(?:pack|packs|pcs|units)\b)", p["title"], re.I)
    return (int(x.group(1)) if x else 0) if H["_multipack"](p) else 1


def _model_no(p):
    """The model number in the title, or "" when it names none."""
    x = re.search(r"\bSGH?\d{4,}\w*", p["title"], re.I)
    return x.group(0).upper() if x else ""


def _single_of(pack, ps):
    """The cheapest single battery among these that is the same model as the ones in this pack, or None when no title proves that."""
    return _low([p for p in ps if _model_no(pack) and (p["brand"], _model_no(p)) == (pack["brand"], _model_no(pack))])


def _ten_kwh():
    body = []
    live = [p for p in POOLS["rack"] if p.get("available", True)]
    for b in sorted({p["brand"] for p in rows("rack")}):
        pair = lambda ps: _low([p for p in ps if _fits(p, 2)]) or _low(ps)  # a pair its maker allows, if there is one
        a, h_ = pair(rows("rack", brand=b)), pair(rows("rack", brand=b, feats=("heat",)))
        duo = _low([p for p in live if p["brand"] == b and _pack_n(p) == 2 and "heat" not in H["_row_feats"](p)])
        two = lambda p: (f'{name(p)} × 2<br>{_cost(2 * p["price"])}, {2 * p["wh"] / 1000:.2f}kWh' if _fits(p, 2) else
                         f'{name(p)}<br>{_cost(p["price"])} for one. Ask the maker if two may be paired')
        body.append((2 * a["price"], [f"<b>{H['esc'](b)}</b>", two(a), two(h_) if h_ else "None with a heater",
                                      _cost(duo["price"]) + later(duo) if duo else "None that we track"]))
    title = "<h2>10kWh from two batteries, brand by brand</h2><div class='prose'>"
    if not body:
        return title + NO_STOCK + "</div>"
    body.sort(key=lambda r: r[0])
    return (title +
            "<p>Two 5.12kWh batteries make 10.24kWh. Buy the same model twice, on the same order if you can. We price a pair only where "
            "we found that the maker allows two in parallel.</p>"
            + table(["Brand", "Cheapest pair", "Cheapest pair with heaters", "Its own 2-pack"], [r for _, r in body], (3,))
            + "<p>Would one big case suit you better? Our 48V site compares <a href=\"https://48vlifepo4battery.com/10kwh-battery/\">four ways to build 10kWh</a>.</p>"
            + RULE_PACKS + "</div>")


_NAMED = [("UL1973", r"UL ?1973"), ("UL9540", r"UL ?9540(?!A)"), ("UL9540A", r"UL ?9540A")]


def _rack_features():
    body = []
    for p in sorted(rows("rack"), key=lambda p: (p["price"], p["title"])):
        t = p["title"]
        f = H["_row_feats"](p)
        yes = lambda ok: "Yes" if ok else ""
        ul = ", ".join(n for n, rx in _NAMED if re.search(rx, t, re.I))
        w = re.search(r"(\d+) ?-?years? warranty", t, re.I)
        body.append([name(p), pr(p), yes("heat" in f), yes("bt" in f), yes(re.search(r"wi.?fi", t, re.I)), ul, f"{w.group(1)} years" if w else ""])
    return ("<h2>48V 100Ah rack batteries, feature by feature</h2><div class='prose'>"
            "<p>What each maker puts in the name of its own listing, cheapest first. A blank means the listing's name doesn't say, "
            "so check the maker's page before you count it out.</p>"
            + table(["Battery", "Price", "Heater", "Bluetooth", "WiFi", "UL standards named", "Warranty named"], body)
            + "<p>If you need a permit, your inspector may ask for UL 9540, so see <a href=\"/server-rack-battery-ul-listing/\">what each UL number means</a>. "
            "Then check that <a href=\"/inverter-compatibility/\">your inverter is on the maker's list</a>.</p>" + RULE_ORDER + "</div>")


def _sgp_packs():
    """SunGoldPower sells the same rack battery singly, in twos and in fours."""
    live = [p for p in POOLS["rack"] if p["brand"] == "SunGoldPower" and p.get("available", True)]
    what = {"SG48100P": "Standard", "SGH48100T": "Self-heating", "CoreX 5 Pro": "WiFi and Bluetooth"}
    body = []
    for mod, note in what.items():
        got = {_pack_n(p): p for p in live if mod.lower() in p["title"].lower()}
        if 1 not in got:
            continue
        cells = [_cost(got[1]["price"]) + later(got[1])]
        for n in (2, 4):
            cells.append(f'{_cost(got[n]["price"])}{later(got[n])}<br><span class="pricedata">{m(got[n]["price"] / n)} each</span>' if n in got else "None we can price")
        body.append([f"<b>{mod}</b>", note] + cells)
    if not body:
        return ""
    return ("<h2>SunGoldPower rack models and pack prices</h2><div class='prose'>"
            "<p>All of these are 48V 100Ah, 5.12kWh each. If you need two or four, compare the price of each battery in the packs.</p>"
            + table(["Model", "What's different", "One", "Two", "Four"], body, (2, 3, 4)) + "</div>")


# ----- server rack guides (Dec 29, 2026) -----
# Google crawled these guides in late November and left them out. Each one
# ended in the homepage's full table, and four still carried typed-in prices
# and pack claims that the live table beside them contradicted. The numbers
# below are computed, so they can't drift from the catalog again.
_TRIO = (("Eco-Worthy Cubix100", _CUBIX),
         ("SunGoldPower SG48100P", _SG + "48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p"),
         ("LiTime ComFlex", _LTP + "48v-100ah-lithium-home-storage-battery"))


def _trio():
    """The three batteries on the Cubix100 page, None where one is sold out."""
    found = [(n, _by_url(u)) for n, u in _TRIO]
    return [(n, p if p and p.get("available", True) else None) for n, p in found]


def _trio_lede():
    t = sorted(((n, p) for n, p in _trio() if p), key=lambda x: x[1]["price"])
    tail = "Eco-Worthy and SunGoldPower cover theirs for 10 years, LiTime for 5. All three store 5.12kWh."
    if len(t) < 2:
        return "Price, warranty and paperwork separate these three. " + tail
    low = [(n, p) for n, p in t if abs(p["price"] - t[0][1]["price"]) < .005]
    rest = t[len(low):]
    first = (f"The <b>{low[0][0]}</b>{later(low[0][1])} is the cheapest of the {'three' if len(t) == 3 else 'two you can order'} today at {_prx(low[0][1])}." if len(low) == 1 else
             f"The {' and the '.join(n + later(p) for n, p in low)} cost the same today, {_prx(low[0][1])}.")
    more = " and ".join(f"{'The' if i == 0 else 'the'} {a}{later(q)} is {_costx(q['price'])}" for i, (a, q) in enumerate(rest))
    return f"{first} {more + '. ' if more else ''}{tail}"


def _trio_table():
    t = _trio()
    hot = [cheapest("rack", brand=b, feats=("heat",)) for b in ("Eco-Worthy", "SunGoldPower", "LiTime")]
    show = lambda p: f"{name(p)}<br>{_prx(p)}" if p else "None in stock"
    prices = []
    if any(p for _, p in t) or any(hot):
        prices = [["<b>Price today</b>"] + [show(p) for _, p in t], ["<b>Same maker, with a heater</b>"] + [show(p) for p in hot]]
    else:  # the specs still stand, so only the prices give way to the notice
        print(f"[compare] {_AT['page']}: _trio_table has none of its batteries in stock, so the page says so")
    return ("" if prices else NO_STOCK) + table([""] + [n for n, _ in t], prices + [
        ["<b>Warranty</b>", "10 years", "10 years", "5 years"],
        ["<b>Rated cycles</b>", "6,000 at 80% depth", "7,000 or more at 80% depth", "4,000 or more at full depth"],
        ["<b>UL paperwork the maker names</b>", "UL 1973, UL 9540A, CEC list, and UL 9540 testing", "UL 1973, UL 9540A", "None in the listing's name"],
        ["<b>Nonstop discharge</b>", "100A", "100A", "100A"],
        ["<b>Most in parallel</b>", "32, after an update to its battery software and app", "63", "16"],
        ["<b>Charging in the cold</b>", "Charge it at 32°F (0°C) or above. It lists low-temperature protection. No heater", "Charge it at 32°F (0°C) or above. The manual's default cutoff is lower, 23°F (-5°C). No heater", "Charge it at 32°F (0°C) or above. It lists a low-temperature cutoff that resets itself. No heater"],
        ["<b>Inverter brands it names</b>", "Victron, Deye, Growatt, Lux Power, Sol-Ark, GoodWe, EG4, SRNE", "Victron, Growatt, Deye, Schneider", "Victron, SMA, Deye, GoodWe, Growatt"],
    ]) + RULE_ORDER


def _trio_answer():
    a, _, b = (p for _, p in _trio())
    if not a or not b:
        return "At least one of them is out of stock at the maker's store today, so there's no fair price comparison. Eco-Worthy covers the Cubix100 for 10 years and LiTime covers the ComFlex for 5."
    d = b["price"] - a["price"]
    if abs(d) < .005:
        return f"They cost the same today, {_prx(a)}. The Cubix100 has the longer warranty, 10 years against 5."
    return (f"The {'Cubix100' if d > 0 else 'ComFlex'}, by {_costx(d)} today. The Cubix100 is {_prx(a)} and the ComFlex is {_prx(b)}. "
            "Both store 5.12kWh, and the Cubix100 has the longer warranty, 10 years against 5.")


def _kwh(p):
    return f'<span class="pricedata">${H["ppw"](p) * 1000:,.0f} per kWh</span>'


def _rack_packs(brand=None):
    """Listings that sell the same rack battery two or four at a time."""
    return [p for p in POOLS.get("rack", []) if p.get("available", True) and _pack_n(p) > 1 and (not brand or p["brand"] == brand)]


@priced
def _kwh_by_maker():
    body = []
    for b in sorted({p["brand"] for p in rows("rack")}):
        ps = rows("rack", brand=b)
        plain = next((p for p in ps if "heat" not in H["_row_feats"](p)), None)
        hot = next((p for p in ps if "heat" in H["_row_feats"](p)), None)
        pack = min(_rack_packs(b), key=H["ppw"], default=None)
        body.append((H["ppw"](ps[0]), [
            f"<b>{H['esc'](b)}</b>", f"{name(plain)}<br>{_kwh(plain)}" if plain else "None in stock",
            f"{name(hot)}<br>{_kwh(hot)}" if hot else "None in stock",
            f"{_pack_n(pack)}-pack{later(pack)}, {_kwh(pack)}" if pack else "None that we track"]))
    if not body:
        return ""
    body.sort(key=lambda r: r[0])
    return (table(["Maker", "One battery", "One with a heater", "Its cheapest pack"], [r for _, r in body])
            + "<p class='muted'>Batteries you can order at the makers' own stores, marked when they ship later. A heater counts only when the listing's title names it. "
            "We haven't tested these, and nobody pays for a spot.</p>")


def _kwh_lede():
    ps = rows("rack")
    if not ps:
        return ""
    a, z = ps[0], ps[-1]
    return (f"A server rack battery costs <b><span class=\"pricedata\">${H['ppw'](a) * 1000:,.0f} to ${H['ppw'](z) * 1000:,.0f} per kWh</span></b> today, "
            f"counting single batteries you can order at the makers' own stores. The cheapest is the {name(a)}. "
            f"The dearest costs {100 * (H['ppw'](z) / H['ppw'](a) - 1):.0f}% more for the same stored energy.")


def _pack_answer():
    out = []
    for q in _rack_packs():
        one, n = _single_of(q, rows("rack")), _pack_n(q)
        if one:
            out.append((one["price"] - q["price"] / n, n, _model_no(q), q["brand"]))
    if not out:
        return "No maker we track has a pack you can order today that matches a battery it also sells singly."
    d, n, model, b = max(out)
    if d < .005:
        return "Not today. The packs we track cost at least as much per battery as buying one at a time."
    return (f"Yes. Among the packs we track, the largest saving today is {_costx(d)} a battery, on {H['esc'](b)}'s {model} in a pack of {n}. "
            "Some makers set pack prices inside a single listing, and we don't track those. Another maker's single battery can still be cheaper per kWh, so check the table.")


# Installed Powerwall 3 before incentives, two published estimates (read Dec 29, 2026)
_PW_ES = 13473                            # EnergySage: typical installed cost
_PW_SR = (15300, 16200)                   # SolarReviews: before taxes, about $6,100 of it labor
_PW_BOTH = f"about ${_PW_ES:,} by EnergySage's estimate, or ${_PW_SR[0]:,} to ${_PW_SR[1]:,} by SolarReviews'"
_INV = (900, 2500)                        # our planning figure, labelled as such on the page
_PW_EXTRA = "the rack, bus bars, transfer equipment, breakers, wiring, an electrician and a permit"


def _parts_range(p):
    return tuple(3 * p["price"] + x for x in _INV)


def _pw_rack(**k):
    """The cheapest rack battery that may run three in parallel."""
    return _low([p for p in rows("rack", 95, 110, **k) if _fits(p, 3)])


def _pw_holds(p):
    """What three hold on the label, what comes out of the inverter (about 12% is lost) if they are emptied, and if a fifth stays in reserve."""
    return f'{3 * p["wh"] / 1000:.2f}kWh', f'{3 * p["wh"] * .88 / 1000:.1f}kWh', f'{3 * p["wh"] * .88 * .8 / 1000:.1f}kWh'


def _pw_lede():
    p = _pw_rack()
    if not p:
        return ""
    (lo, hi), (label_, out, kept) = _parts_range(p), _pw_holds(p)
    return (f"Three rack batteries cost {_cost(3 * p['price'])} today. With an inverter, that comes to about "
            f"<b>{_cost(lo)} to {_cost(hi)}</b>, and it leaves out {_PW_EXTRA}. One Powerwall 3 costs <b>{_PW_BOTH}, installed</b>, before incentives. "
            f"The three batteries hold {label_} on the label. That is about {out} of household power if you empty them, or about {kept} if you keep a fifth in reserve. "
            "The Powerwall is rated to deliver 13.5kWh. "
            "So this isn't like for like until you have a quote for the rest of the rack job.")


@priced
def _pw_bill():
    p, hot = _pw_rack(), _pw_rack(feats=("heat",))
    if not p:
        return ""
    (lo, hi), (label_, out, kept) = _parts_range(p), _pw_holds(p)
    note = (f"<p>Need heaters? Three of the {name(hot)} cost {_cost(3 * hot['price'])}.</p>" if hot else "")
    return (table(["", "Three rack batteries", "One Powerwall 3"], [
        ["<b>Batteries</b>", f"3 × {name(p)}<br>{_cost(3 * p['price'])}", "Included"],
        ["<b>Inverter</b>", f"${_INV[0]:,} to ${_INV[1]:,}, our estimate", "Built in"],
        ["<b>These two together</b>", f"<b>{_cost(lo)} to {_cost(hi)}</b>", "Not sold as parts"],
        ["<b>Rack or cabinet, bus bars</b>", "Extra. Not in the figure above", "Not needed"],
        ["<b>Transfer switch or backup panel, breakers, wiring</b>", "Extra. Not in the figure above", "Usually in the quote"],
        ["<b>Electrician and permit</b>", "Extra. Not in the figure above", "Usually in the quote"],
        ["<b>Published installed price</b>", "None. Get a quote",
         f"<b>${_PW_ES:,}</b>, EnergySage's typical price<br><b>${_PW_SR[0]:,} to ${_PW_SR[1]:,}</b>, SolarReviews' estimate, about $6,100 of it labor"],
        ["<b>Stores</b>", f"{label_} on the label. As household power, about {out} if you empty them or {kept} with a fifth in reserve", "13.5kWh usable, as household power"],
        ["<b>Warranty</b>", "Battery and inverter each have their own", "10-year limited warranty on the whole unit"],
    ]) + "<p>Both Powerwall prices are before incentives, and SolarReviews' is before taxes too. The rack column stops at the parts we can price, so don't read the gap "
        f"between the two as a saving.</p>{note}<p>To price a bigger bank by brand, see <a href=\"/home-energy-storage/\">what a home battery bank costs</a>.</p>")


def _pw_answer():
    p = _pw_rack()
    if not p:
        return ""
    lo, hi = _parts_range(p)
    return (f"We can't give one figure, because the two prices cover different things. Three rack batteries and an inverter come to about {_cost(lo)} to {_cost(hi)} today. "
            f"That leaves out {_PW_EXTRA}. An installed Powerwall 3 runs {_PW_BOTH}, before incentives. Get a quote for the missing work, add it to the parts, and then compare.")


def _offgrid_bank(day, **k):
    """Cheapest matching rack batteries for two days without sun, counted from each model's own size."""
    ps = [(math.ceil(day * 2 / .8 * 1000 / p["wh"] - 1e-9), p) for p in rows("rack", 95, 110, **k)]
    return min((o for o in ps if _fits(o[1], o[0])), key=lambda o: (o[0] * o[1]["price"], o[0], o[1]["title"]), default=None)


@priced
def _offgrid_banks():
    show = lambda o: (f'{o[0]} × {name(o[1])}<br>{_cost(o[0] * o[1]["price"])}, stores {o[0] * o[1]["wh"] / 1000:.2f}kWh' if o else "None in stock")
    body = []
    for what, day in (("Small cabin: fridge, lights, devices", 5), ("Full-time home: gas heat and cooking, well pump", 10),
                      ("Homestead: workshop, laundry, freezer, pump", 15)):
        got, hot = _offgrid_bank(day), _offgrid_bank(day, feats=("heat",))
        if got:
            body.append([f"<b>{what}</b>", f"{day}kWh", f"{day * 2 / .8:.1f}kWh", show(got), show(hot)])
    if not body:
        return ""
    return (table(["Who it suits", "Use per day", "Storage for two days", "Cheapest today", "With heaters"], body, (1, 2))
            + f"<p>Each price is for one 48V 100Ah model repeated, {_ALLOWED}. {_AT_BATTERY}</p>")


def _used_lede():
    p = value("rack")
    if not p:
        return ""
    return ("A used server rack battery can be a bargain or a dead module with a nice case, and from the outside they look the same. The risks are unknown cycle history, "
            "no transferable warranty, a BMS that does not talk to your inverter, and cells that have swollen. The price has to cover those risks. The new battery it has to "
            f"beat today is the <b>{name(p)}</b> at <b>{pr(p)}</b>, the lowest price per kWh of the single rack batteries you can order. Our rule of thumb follows, after the checklist.")


def _used_answer():
    p = value("rack")
    if not p:
        return ""
    return ("Our rule of thumb is no more than about 70% of the cheapest new battery's price per watt-hour, measured against tested capacity. The one to beat today is the "
            f"{name(p)} at {pr(p)}, from the maker's own store.")


@priced
def _used_ceiling():
    p = value("rack")
    if not p:
        return ""
    body = [[f"{pct}Ah", f"{51.2 * pct / 1000:.2f}kWh", _cost(.7 * H["ppw"](p) * 51.2 * pct)] for pct in (100, 90, 80, 70)]
    return (table(["A used 48V 100Ah battery that tests at", "Really stores", "Most we'd pay today"], body, (1, 2))
            + f"<p>Based on the {name(p)}, the new one with the lowest price per kWh you can order today, at {pr(p)}.</p>")


@priced
def _maker_prices():
    """Each maker's cheapest rack battery, for guides that aren't price pages."""
    body = []
    for b in sorted({p["brand"] for p in rows("rack")}):
        a, h_ = cheapest("rack", brand=b), cheapest("rack", brand=b, feats=("heat",))
        body.append((a["price"], [f"<b>{H['esc'](b)}</b>", cell(a), "Same battery" if h_ and h_["url"] == a["url"] else cell(h_)]))
    if not body:
        return ""
    body.sort(key=lambda r: r[0])
    return (table(["Maker", "Cheapest rack battery", "Cheapest with a heater"], [r for _, r in body])
            + "<p>Want every model? <a href=\"/\">All rack battery prices</a> are ranked on the homepage.</p>")


_RACK_LEDES = {"eco-worthy-cubix100-vs-litime-comflex": _trio_lede, "server-rack-battery-price-per-kwh": _kwh_lede,
               "server-rack-battery-vs-powerwall-cost": _pw_lede, "used-server-rack-batteries": _used_lede}
# slug -> (start of the section heading, block, where in that section it goes)
_RACK_BLOCKS = {
    "eco-worthy-cubix100-vs-litime-comflex": ("The three side by side", _trio_table, 0),
    "server-rack-battery-price-per-kwh": ("Price per kWh by maker", _kwh_by_maker, 0),
    "server-rack-battery-vs-powerwall-cost": ("The two bills", _pw_bill, 0),
    "server-rack-battery-for-off-grid-solar": ("What each size costs today", _offgrid_banks, 0),
    "used-server-rack-batteries": ("The price rule", _used_ceiling, 1),
}
_RACK_ANSWERS = {
    "Which is cheaper, the Eco-Worthy Cubix100 or the LiTime ComFlex?": _trio_answer,
    "Is a pack of two or four cheaper per kWh?": _pack_answer,
    "How much cheaper is a rack bank than a Powerwall?": _pw_answer,
    "How much should a used server rack battery cost?": _used_answer,
}


def _or_static(fn, text):
    """The computed text, or the hand-written line when the catalog has a gap.
    The hand-written line can't hold {placeholders}: nothing fills them here."""
    return lambda: render(fn) or text


for _g in GUIDES[RACK]:
    if _g["slug"] in _RACK_LEDES:
        _g["lede"] = _or_static(_RACK_LEDES[_g["slug"]], _g["lede"])
    if _g["slug"] in _RACK_BLOCKS:
        _start, _fn, _at = _RACK_BLOCKS[_g["slug"]]
        next(bl for h, bl in _g["sections"] if h.startswith(_start)).insert(_at, _fn)
    _g["faqs"] = [(q, _or_static(_RACK_ANSWERS[q], a) if q in _RACK_ANSWERS else a) for q, a in _g.get("faqs", [])]
    if _g["slug"] in ("what-is-a-server-rack-battery", "where-to-install-server-rack-battery"):
        _g["sections"] = _g["sections"] + [("What one costs today", [_maker_prices])]


# ----- 24V -----
def _solar24():
    return _solar_fill("24v", [(95, 105, 1), (195, 205, 1), (220, 250, 1)], 28.8,
                       "<p>Still choosing a voltage? <a href=\"/12v-vs-24v-vs-48v-solar-system/\">12V vs 24V vs 48V for solar</a> works through the cables and controllers. "
                       "Then <a href=\"/what-size-inverter-for-24v-lifepo4-battery/\">size the inverter</a> to the battery's amp limit.</p>")


def _solar48():
    return _solar_fill("48v", [(95, 110, 1), (95, 110, 2), (300, 320, 1)], 57.6,
                       "<p>Living off-grid? <a href=\"/off-grid-48v-battery-bank/\">Off-grid bank sizing</a> adds the cloudy days, and "
                       "<a href=\"/what-size-inverter-for-48v-battery-bank/\">what size inverter</a> covers the other half.</p>")


def _panels(seg, lo, hi):
    wh = cheapest(seg, lo, hi)["wh"]
    return int(-(-wh / (5 * .85) // 50) * 50), wh


def _rv24():
    body = []
    def best(seg, wh):
        """Cheapest way to store at least this much with one battery or a matching pair."""
        opts = [(n, p) for p in rows(seg) for n in (1, 2) if n * p["wh"] >= wh * .98]
        return min(opts, key=lambda o: (o[0] * o[1]["price"], o[0])) if opts else None

    def show(o):
        n, p = o
        return (f"{n} × " if n > 1 else "") + f'{name(p)}<br><span class="pricedata">{_exact(n * p["price"])} for {n * p["wh"]:,.0f}Wh</span>'
    for lab, wh in (("At least 2.5kWh", 2560), ("At least 5kWh", 5120)):
        x, y = best("12v", wh), best("24v", wh)
        if x and y:
            d = x[0] * x[1]["price"] - y[0] * y[1]["price"]
            body.append([f"<b>{lab}</b>", show(x), show(y), _cheaper(d, "12V", "24V")])
    if not body:
        return ""
    return ("<h2>Should an RV be 12V or 24V?</h2><div class='prose'>"
            "<p>Stay on 12V unless you're building new or running a big inverter. The bigger change is everything wired to the battery, listed under the table.</p>"
            + table(["Storage", "Cheapest 12V", "Cheapest 24V", "Cheaper today"], body)
            + "<h3>Go 24V if</h3><ul><li>Your inverter is 2,000W or more. At 2,000W a 12V battery has to supply about 156A, and a 24V one about 78A, so the cables can be much thinner.</li>"
            "<li>You're starting from an empty shell, so nothing has to be swapped out.</li></ul>"
            "<h3>What else you'd have to buy</h3><ul>"
            "<li><b>A 24V to 12V converter</b> for the lights, water pump, fans and furnace, which are nearly always 12V in an RV.</li>"
            "<li><b>A 12V to 24V charger</b> if you want the alternator to charge the house battery while you drive.</li>"
            "<li><b>A 24V inverter and shore charger</b>, because the 12V ones won't work.</li></ul>"
            "<p>Staying on 12V? Our 12V site picks an <a href=\"https://12vlifepo4battery.com/rv-batteries/\">RV battery by how you camp</a>.</p>" + RULE_ORDER + "</div>")


def _troll24():
    body = []
    for lab, lo, hi, amps in (("50Ah", 48, 52, 50), ("60Ah", 58, 62, 60), ("100Ah", 95, 105, 100), ("200Ah and up", 195, 250, None)):
        p = cheapest("24v", lo, hi, title=r"trolling|marine|\bTM\b") or cheapest("24v", lo, hi)
        if not p:
            continue
        fit = ("Check the maker's page" if amps is None else "70 lb only" if amps < 56 else "Yes, with little to spare" if amps < 70 else "Yes")
        body.append([f"<b>{lab}</b>", cell(p)] + [f"{_hrs(tm_hours(ah(p), a))} / {_hrs(tm_hours(ah(p), a / 2))}" for a in (42, 56)] + [fit])
    return ("<h2>How long each size runs a 70 or 80 lb motor</h2><div class='prose'>"
            "<p>The first number is flat out, the second is at half power. An 80 lb motor can pull 56A, and most 24V 50Ah batteries are rated for 50A, "
            "so they can cut out just when you need full power.</p>"
            + table(["Battery", "Cheapest sold for trolling or marine use", "70 lb motor", "80 lb motor", "Strong enough for 80 lb?"], body, (2, 3))
            + "<p class='muted'>Motor draws are Minn Kota's maximums: 42A for 70 lb and 56A for 80 lb. Hours use 85% of the battery. Half power is our own planning figure, because makers don't publish a draw for slower speeds. A size with nothing sold for trolling shows the cheapest of any kind. "
            "Battery ratings were read on the makers' pages for the <a href=\"/24v-battery-for-80-lb-trolling-motor/\">80 lb motor guide</a>, which lists them model by model.</p>"
            "<p>Got a 112 lb motor? Those run on 36V, so see <a href=\"/24v-vs-36v-trolling-motor-battery/\">24V vs 36V</a>. "
            "Motors of 55 lb and under are usually 12V, and our 12V site has <a href=\"https://12vlifepo4battery.com/marine-trolling-motor-batteries/\">those picks</a>.</p>" + RULE_ORDER + "</div>")


for _g in GUIDES[RACK]:
    if _g["slug"] == "rack-battery-winter-heating-guide":
        # /heated-batteries/ owns the prices; this page answers "do I need one".
        _g.update({
            "updated": "2026-12-29",
            "h1": "Do You Need a Self-Heating Server Rack Battery?",
            "desc": "You need a heated rack battery only if it has to charge below freezing. A test by location, how the heater works, and what it adds to the price from each maker.",
            "blurb": "Only if it has to charge below freezing. A test by location, and what the heater adds to the price.",
            "table_heading": "Every rack battery we track, heated and not",
            "lede": "You need one only if the battery has to <b>charge</b> below 32°F (0°C). That happens when solar panels start up on a cold, bright morning and the "
                    "battery sits in a shed, barn or unheated garage. If yours lives in a heated basement or utility room, skip it. Below: a test by location, "
                    "what the heater does, and what it adds to the price from each maker.",
        })
        for _i, (_head, _blks) in enumerate(_g["sections"]):
            if _head.startswith("What the heater costs"):
                _g["sections"][_i] = ("What the heater adds to the price", [lambda: re.sub(r"^<h2>.*?</h2><div class='prose'>|</div>$", "", heater_cost("rack", "a server rack battery"))
                                      + "<p>For every heated model with its price, see the <a href=\"/heated-batteries/\">heated rack battery table</a>.</p>"] + _blks[1:])
        _g["sections"] = [_s for _s in _g["sections"] if _s[0].startswith("The location test")] + [_s for _s in _g["sections"] if not _s[0].startswith("The location test")]
        _g["faqs"] = [(q, (lambda: "Models from " + ", ".join(sorted({p["brand"] for p in rows("rack", feats=("heat",))}))
                           + " name a built-in heater in the listing today. The table on this page shows what each maker charges for it."))
                      if q.startswith("Which server rack batteries are self-heating") else (q, a) for q, a in _g["faqs"]]
for _g in GUIDES[D48]:
    if _g["slug"] == "48v-lifepo4-voltage-chart":
        _g["updated"] = "2026-12-29"
        _g["h1"] = "48V LiFePO4 Voltage Chart by State of Charge"
        _g["desc"] = "What a resting 48V LiFePO4 battery should read at every 10% of charge: about 54.4V full, 52.2V at half and 40V empty, and why 48V means nearly empty."
    elif _g["slug"] == "how-to-charge-48v-lifepo4-battery":
        _g["updated"] = "2026-12-29"
        _g["h1"] = "48V LiFePO4 Charging Voltage: Absorption, Float and Full Charge"
        _g["desc"] = "48V LiFePO4 charging voltage: 56.8V to 58.4V absorption, 54.0V to 54.4V float, no equalization, and 54V for a 15-cell battery. Five makers' own settings."

# ----- 48V: guides that all ended in the homepage's table (Dec 29, 2026) -----
# Eight guides printed the whole 48V list, the same 39 rows as the homepage,
# under a few hundred words of their own. Google crawled all eight and indexed
# none. Two more repeated a neighbour's table: /5kwh-battery/ had the 100Ah
# page's list and /price-per-watt-hour/ had the buying guide's top 15. Now each
# page prices its own question, and its ranked table (PAGE_PICKS) holds only
# the batteries that question is about. The full list lives on the homepage,
# which every page links to.
def _per_kwh(price, wh):
    return f'<span class="pricedata">${price / wh * 1000:,.0f}</span>'


def _times(n, p):
    return (f"{n} × " if n > 1 else "") + name(p)


def _per_maker(ps):
    return [_low([p for p in ps if p["brand"] == b]) for b in sorted({p["brand"] for p in ps})]


def _home48():
    return [p for p in _many(SITE_SEGS[D48]) if p["wh"] >= 4500 and not re.search(r"golf|marine", p["title"], re.I)]


def _paths():
    """The cheapest of each kind that really reaches 10kWh with batteries its maker lets you pair."""
    def pick(n, ps):
        return n, _low([p for p in ps if n * p["wh"] >= 10000 and _fits(p, n)])
    got = [("One 200Ah battery", *pick(1, rows("48v", 195, 215))), ("Two rack batteries", *pick(2, rows("rack", 95, 110))),
           ("Two wall-mounted batteries", *pick(2, rows("48v", 95, 110, title=r"wall"))),
           ("Two in a plain sealed case", *pick(2, [p for p in _home48() if format_of(p) == "box" and p["wh"] < 7000]))]
    return got


def _own_pack(n, p):
    """The maker's own pack of n of this same model, when it costs less than n bought singly."""
    q = _low([q for s in SITE_SEGS[D48] for q in pool(s) if q.get("available", True) and _pack_n(q) == n and _model_no(p)
              and (q["brand"], _model_no(q)) == (p["brand"], _model_no(p))])
    return q if q and n * p["price"] - q["price"] >= .005 else None


@priced
def _ten_paths():
    every = _paths()
    got = [(lab, n, p) for lab, n, p in every if p]
    if not got:
        return ""
    small = lambda lab: lab[0].lower() + lab[1:]
    cost = [round(n * p["price"], 2) for _, n, p in got]
    best = cost.index(min(cost))
    low = " and ".join(small(lab) for (lab, _, _), x in zip(got, cost) if x == cost[best])
    body = [[f"<b>{lab}</b>", _times(n, p), f'{n * p["wh"] / 1000:.1f}kWh', _costx(n * p["price"]), _per_kwh(p["price"], p["wh"])] for lab, n, p in got]
    none = [small(lab) for lab, _, p in every if not p]
    gone = f" No listing we track qualifies today for {' or '.join(none)}." if none else ""
    packs = [(small(lab), q) for lab, n, p in got if n > 1 and (q := _own_pack(n, p))]
    sold = "".join(f'<p>The {lab} also come as {H["esc"](q["brand"])}\'s own {_pack_n(q)}-pack, <a href="{H["esc"](H["_pref"](q))}" rel="nofollow sponsored noopener">'
                   f'{H["esc"](_model_no(q))}</a>{later(q)}, for {_costx(q["price"])}. '
                   + ("That is less than any row above.</p>" if q["price"] < cost[best] else "That is less than two bought singly.</p>") for lab, q in packs)
    return (f"<p>Each row is the cheapest way to build it from single batteries you can order today. A pair is listed only when its maker says two can run in parallel. "
            f"{'Cheapest right now' if len(got) > 1 else 'The only one you can buy today'}: {low}{', at the same price' if cost.count(cost[best]) > 1 else ''}.{gone}</p>"
            + table(["Build", "Cheapest to order today", "Stores", "Batteries cost", "Per kWh"], body, (2, 3, 4), win=best) + sold
            + "<p>A plain sealed case often has no data link to the inverter, so check that yours can run a lithium battery by voltage alone "
            "before you pick on price.</p>" + (RULE_PACKS if packs else RULE_ORDER))


@priced
def _system_cost():
    body = []
    for kwh in (5, 10, 20):
        got = _bank(kwh)
        if not got:
            continue
        n, p = got
        cost, wh = n * p["price"], n * p["wh"]
        body.append([f"<b>{wh / 1000:.0f}kWh</b>", _times(n, p), _cost(cost), f"{_cost(cost + 900)} to {_cost(cost + 2500)}", _per_kwh(cost, wh)])
    if not body:
        return ""
    return (f"<p>Each row is the cheapest set of matching batteries you can order that reaches the size, {_ALLOWED}. The next column adds the $900 to $2,500 inverter "
            "estimate from the section above.</p>"
            + table(["Storage", "Cheapest set today", "Batteries", "Batteries and inverter", "Batteries per kWh"], body, (2, 3, 4))
            + "<p>Still to add: a rack or shelf, cable, breakers, a transfer switch or sub-panel, the permit, and an electrician if you use one. "
            "Those are the parts an installer's quote already includes.</p>" + RULE_ORDER)


_DAY_LOADS = [("Fridge, lights, internet, phones", 300), ("All that plus a furnace blower", 600),
              ("All that plus a well pump", 800), ("All that plus a mini-split", 1400)]
_DAY_EFF = .88  # the page's own rule: about 12% lost in the inverter


def _day_sets():
    return [(lab, w, *got) for lab, w in _DAY_LOADS if (got := _bank(w * 24 / _DAY_EFF / 1000))]


@priced
def _day_banks():
    got, body = {lab: (n, p) for lab, _, n, p in _day_sets()}, []
    for lab, w in _DAY_LOADS:
        n, p = got.get(lab, (0, None))
        body.append([lab, f"{w:,}W", f"{w * 24 / _DAY_EFF / 1000:.1f}kWh"]
                    + ([_times(n, p), _cost(n * p["price"]), _hrs(n * p["wh"] * _DAY_EFF / w)] if p else [_NO_SET, "-", "-"]))
    if not got:
        return ""
    return ("<p>The table above starts from the battery. This one starts from the house: 24 hours of each set of loads, and the cheapest matching "
            f"batteries you can order that carry it, {_ALLOWED}.</p>"
            + table(["What stays on", "Average draw", "Needed for 24h", "Cheapest set today", "Batteries cost", "Lasts"], body, (1, 2, 4, 5))
            + "<p>These figures run the bank from full to empty. To keep a fifth in reserve, divide the energy needed by 0.8 and look for a set that holds that much. The inverter, "
            "rack and electrician are extra.</p>" + RULE_ORDER)


_OFFGRID = [("Weekend cabin", 3), ("Frugal full-time", 8), ("Typical homestead", 15), ("Comfort off-grid", 25)]


def _offgrid_sets():
    return [(lab, d, *got) for lab, d in _OFFGRID if (got := _bank(d * 2 / .8))]


@priced
def _offgrid_cost():
    got, body = {lab: (n, p) for lab, _, n, p in _offgrid_sets()}, []
    for lab, d in _OFFGRID:
        n, p = got.get(lab, (0, None))
        body.append([f"<b>{lab}</b>", f"{d}kWh", f"{d * 2 / .8:.1f}kWh"]
                    + ([_times(n, p), f'{n * p["wh"] / 1000:.1f}kWh', _cost(n * p["price"])] if p else [_NO_SET, "-", "-"]))
    if not got:
        return ""
    return (f"<p>The same four homes, priced with the cheapest matching batteries you can order. Each bank covers two days without sun and keeps 20% in reserve. {_AT_BATTERY}</p>"
            + table(["Home", "Uses per day", "Bank needed", "Cheapest set today", "Stores", "Batteries cost"], body, (1, 2, 4, 5))
            + "<p>Every set stays within the number its maker says can run in parallel. If the bank sits in an unheated shed or cabin, it also "
            "has to charge on freezing mornings, so compare the <a href=\"/heated-batteries/\">heated 48V batteries</a>. Panels, charge controller and "
            "inverter are extra.</p>" + RULE_ORDER)


def _reach(ps, wh):
    """Cheapest one to four of the same battery that store at least this much,
    in a number the maker allows in parallel."""
    opts = [(n, p) for p in ps for n in (1, 2, 3, 4) if n * p["wh"] >= wh and _fits(p, n)]
    return min(opts, key=lambda o: (o[0] * o[1]["price"], o[0])) if opts else None


@priced
def _v12_v48():
    body, a12, a48 = [], rows("12v"), [p for p in _many(SITE_SEGS[D48]) if not re.search(r"golf", p["title"], re.I)]
    show = lambda o: (f'{_times(*o)}<br>{_costx(o[0] * o[1]["price"])}, stores {o[0] * o[1]["wh"]:,.0f}Wh'
                      if o else "No option you can order within four batteries")
    for lab, wh in (("5kWh", 5120), ("10kWh", 10240), ("16kWh", 16000)):
        x, y = _reach(a12, wh), _reach(a48, wh)
        if not x and not y:
            continue
        d = x[0] * x[1]["price"] - y[0] * y[1]["price"] if x and y else 0
        res = _cheaper(d, "12V", "48V") if x and y else "Only one of the two can be bought today"
        body.append([f"<b>{lab}</b>", show(x), show(y), res])
    if not body:
        return ""
    return (f"<p>The cheapest matching batteries you can order that store at least this much: one to four of them, {_ALLOWED}.</p>"
            + table(["Storage", "Cheapest at 12V", "Cheapest at 48V", "Cheaper today"], body)
            + "<p>So price alone doesn't settle it. A 12V bank this size still has to push four times the current, which means thicker cable, "
            "bigger fuses and a smaller choice of inverters. Add those to the 12V column before you compare.</p>" + RULE_ORDER)


def _packs():
    """Multi-pack listings next to the same maker's same battery sold singly."""
    out = []
    for p in [q for s in SITE_SEGS[D48] for q in pool(s)]:
        n, one = _pack_n(p), _single_of(p, _many(SITE_SEGS[D48]))
        if n > 1 and one and p.get("available", True):
            out.append((n, p, one))
    return sorted(out, key=lambda o: (o[2]["price"], o[0], o[1]["price"]))


@priced
def _pack_prices():
    got = _packs()
    if not got:
        return ""
    body, cut = [], []
    for n, p, one in got:
        each = p["price"] / n
        d = one["price"] - each
        cut.append(100 * d / one["price"] if abs(d) >= .005 else 0)
        body.append([f'<a href="{H["esc"](H["_pref"](p))}">{n} × {H["esc"](label(one))}</a>{later(p)}', _costx(p["price"]), _costx(each), _costx(one["price"]),
                     f'<span class="pricedata">{_exact(d)} {"less" if d > 0 else "more"}</span>' if abs(d) >= .005 else "Same price"])
    top = max(cut)
    lead = ("Not today, among the packs we track. None costs less per battery than buying singles." if top <= 0 else
            f'{"Hardly" if top < 3 else "A little" if top < 10 else "Yes"}. Among the matching listings we track, the largest saving today is <span class="pricedata">{"under 0.1" if top < .1 else f"{top:.1f}"}%</span> per battery.')
    return (f"<p>{lead} Each pack is next to the same model bought singly from the same store. Some makers set pack prices inside a single listing, and we don't track those.</p>"
            + table(["Pack", "Pack price", "Each", "Bought singly", "Each one costs"], body, (1, 2, 3, 4))
            + "<p>That's a useful check on any bulk quote. If a reseller offers a big quantity discount on a battery whose maker barely gives one, "
            "ask what is different about it.</p>")


def _band5(key):
    return sorted((p for p in _many(SITE_SEGS[D48]) if 4800 <= p["wh"] <= 5600 and format_of(p) == key), key=lambda p: (p["price"], H["ppw"](p), p["title"]))


_CASES5 = [("rack", "Server rack", "You'll add more later, or your inverter needs a data link to the battery."),
           ("wall", "Wall mount", "You want the floor clear and one or two batteries is the plan."),
           ("box", "Plain sealed case", "One battery for a cabin, boat or shed, running by voltage alone."),
           ("golf", "Golf cart", "It's going in a cart. Check its amp rating against the controller.")]


@priced
def _five_cases():
    body = []
    for key, lab, why in _CASES5:
        r = _band5(key)
        if r:
            body.append([f"<b>{lab}</b>", cell(r[0]), str(len(r)), why])
    if len(body) < 2:
        return ""
    return ("<p>The energy is the same in every row. What changes is where the battery can go and what it can talk to.</p>"
            + table(["Type", "Cheapest to order today", "Listings", "Pick it if"], body, (2,)) + RULE_ORDER)


@priced
def _stickers():
    got = [(lab, p) for lab, p in (("12V 100Ah", cheapest("12v", 95, 105)), ("12V 300Ah class", cheapest("12v", 280, 330)),
                                   ("48V 100Ah", _low(_many(SITE_SEGS[D48], lo=95, hi=110))), ("48V 300Ah class", cheapest("48v", 280, 330))) if p]
    if len(got) < 3:
        return ""
    small, best = min(got, key=lambda g: g[1]["price"]), min(got, key=lambda g: H["ppw"](g[1]))
    body = [[f"<b>{lab}</b>", name(p), _cost(p["price"]), f'{p["wh"]:,.0f}Wh', f'<span class="pricedata">${H["ppw"](p):.3f}</span>'] for lab, p in got]
    lead = (f"The {small[0]} has the smallest price tag today, but the {best[0]} is the cheapest per watt-hour." if small[0] != best[0] else
            f"Today the {best[0]} wins on both the price tag and the price per watt-hour, which is unusual.")
    return (f"<p>{lead} These are the cheapest ones you can order at four common sizes.</p>"
            + table(["Size", "Cheapest to order today", "Price tag", "Stores", "Price per Wh"], body, (2, 3, 4)) + RULE_ORDER)


# slug -> the batteries that page's ranked table lists.
PAGE_PICKS = {
    "series-vs-native-24v": lambda: rows("24v", 90, 115),
    "home-battery-system": lambda: _per_maker(_home48()),
    "10kwh-battery": lambda: [p for _, _, p in _paths() if p] + _per_maker(rows("rack", 95, 110)),
    "5kwh-battery": lambda: [p for key, _, _ in _CASES5 for p in _band5(key)[:2]],
    "price-per-watt-hour": lambda: [r[0] for lo, hi in ((25, 45), (46, 70), (95, 110), (140, 170), (195, 215), (280, 330))
                                    if (r := _many(SITE_SEGS[D48], lo=lo, hi=hi))],
    "whole-home-battery-backup": lambda: [p for p in _home48() if p["wh"] >= 9500] + [p for _, _, _, p in _day_sets()],
    "off-grid-48v-battery-bank": lambda: [p for _, _, _, p in _offgrid_sets()] + _per_maker(rows("rack", feats=("heat",))),
    "48v-vs-12v-for-solar": lambda: _per_maker([p for p in _home48() if re.search(r"solar|off[- ]?grid|energy storage", p["title"], re.I)]),
    "48v-lifepo4-voltage-chart": lambda: _per_maker(_many(SITE_SEGS[D48], feats=("bt",))),
    "what-size-inverter-for-48v-battery-bank": lambda: _per_maker(rows("rack", 95, 110)),
    "wholesale-48v-lifepo4-batteries": lambda: _per_maker(_home48()) + [p for _, p, _ in _packs()],
}


def page_rows(slug, listed):
    try:
        want = {p["url"] for p in PAGE_PICKS[slug]() if p}
    except (TypeError, IndexError, KeyError, ValueError) as e:
        print(f"[compare] no picks for {slug}: {type(e).__name__}: {e}")
        want = set()
    here = {p["url"] for p in listed}
    return [p for p in listed if p["url"] in want] + [p for p in EXTRA if p["url"] in want - here and not frozen()]


# slug -> (heading it follows, or None for first; the new section)
PAGE_SECTIONS = {
    "home-battery-system": ("The two ways to buy", ("What a 5, 10 and 20kWh DIY system costs today", [_system_cost])),
    "10kwh-battery": (None, ("The ways to build 10kWh, priced today", [_ten_paths])),
    "5kwh-battery": ("The ladder", ("Rack, wall, sealed case or golf cart: 5kWh by type", [_five_cases])),
    "price-per-watt-hour": ("Why amp-hours mislead", ("Four batteries, two ways to call one cheap", [_stickers])),
    "whole-home-battery-backup": ("The load table", ("Batteries for a full day, by what stays on", [_day_banks])),
    "off-grid-48v-battery-bank": ("The sizing table", ("What each off-grid bank costs today", [_offgrid_cost])),
    "48v-vs-12v-for-solar": ("The current table", ("The same storage target at 12V and 48V, priced today", [_v12_v48])),
    "wholesale-48v-lifepo4-batteries": ("The bulk ladder", ("Do makers give a discount for buying more?", [_pack_prices])),
}
for _g in GUIDES[D48]:
    if _g["slug"] in PAGE_SECTIONS:
        _after, _sec = PAGE_SECTIONS[_g["slug"]]
        if _after:
            _insert_after(_g, _after, [_sec])
        else:
            _g["sections"] = [_sec] + list(_g["sections"])

# Questions with an answer only that page has. Each answer is computed, so a
# gap in the catalog drops the question instead of stopping the build.
def _q_bank(n):
    p = _low([p for p in rows("rack", 95, 110) if _fits(p, n)])
    return (f"The batteries cost about {m(n * p['price'])} at today's lowest price: {n} of the {label(p)}{later(p)} at {m(p['price'])} each. "
            "The inverter, rack, breakers and any installer are on top.")


EXTRA_FAQS = {
    (RACK, "home-energy-storage"): [
        ("How much does a 20kWh server rack battery bank cost?", lambda: _q_bank(4)),
        ("Can I start with one rack battery and add more later?",
         lambda: "Yes. Rack batteries are made to be wired in parallel. Add the same model, charge both to a similar level before you join them, and check the maker's limit on how many can run together."),
    ],
    (RACK, "10kwh-battery-bank"): [
        ("How many server rack batteries make 10kWh?", lambda: "Two. A 48V 100Ah rack battery stores 5.12kWh, so a pair stores 10.24kWh."),
        ("How long will a 10kWh battery bank run a house?",
         lambda: f"About {_hrs(10240 * USE_AC / 500)} at 500W, {_hrs(10240 * USE_AC / 1000)} at 1,000W and {_hrs(10240 * USE_AC / 2000)} at 2,000W, using 80% of the bank and allowing 15% for the inverter."),
    ],
    (D48, "server-rack-batteries"): [
        ("Which type of 48V battery is cheapest per kWh?", _cheapest_type),
        ("Are 48V and 51.2V batteries the same thing?",
         lambda: "Nearly always. Most batteries sold as 48V have 16 cells at 3.2V each, which is 51.2V. A few have 15 cells and are 48.0V, and they need a lower charge voltage, so read the label."),
    ],
    (D48, "home-battery-backup"): [
        ("How much does a 10kWh home backup battery cost?",
         lambda: (lambda n, p: f"About {m(n * p['price'])} for the batteries at today's prices: {n} of the {label(p)}{later(p)}. An inverter, wiring and an installer cost extra.")(*_bank(10))),
    ],
    (D24, "solar-batteries"): [
        ("How many watts of solar panels charge a 24V 100Ah battery?",
         lambda: "About {:,}W to go from empty to full in one sunny day. That's {:,.0f}Wh, divided by 5 hours of full sun and 0.85 for losses.".format(*_panels("24v", 95, 105))),
    ],
    (D24, "rv-batteries"): [
        ("Can I run 12V appliances from a 24V RV battery?",
         lambda: "Yes, through a 24V to 12V converter. Add up the amps of everything that can run at once and buy a converter rated above that. Don't tap 12V from one half of a 24V battery bank, because it leaves the two halves unevenly charged."),
    ],
    (D24, "trolling-motor-batteries"): [
        ("How long will a 24V 100Ah battery run an 80 lb trolling motor?",
         lambda: f"About {_hrs(tm_hours(100, 56))} flat out at 56A, or about {_hrs(tm_hours(100, 28))} at half that draw. Slow trolling lasts longer still."),
        ("Is a 24V 50Ah battery enough for an 80 lb motor?",
         lambda: "Not at full throttle for long. The motor can pull 56A, and the 24V 50Ah batteries we checked are rated for 50A nonstop. A 60Ah covers it with little to spare, and a 100Ah covers it easily."),
    ],
}


def extra_faqs(domain, slug):
    out = []
    for q, fn in EXTRA_FAQS.get((domain, slug), []):
        a = render(fn)
        if a:
            out.append((q, a))
    return out


# Descriptions that read badly once they're cut to fit a search result.
DESC_META = {
    (D12, "kayak-fish-finder-battery"): "What size lithium battery a kayak needs: hours for each kind of sonar, amps for 30, 45 and 55 lb motors, weight, and today's cheapest at each size.",
    (D12, "starlink-mini-12v-battery"): "Starlink Mini keeps rebooting on a 12V battery? The long cable loses too much voltage. How to check yours, the converter that fixes it, and how long a battery lasts.",
    (D12, "lifepo4-storage-voltage"): "How full to leave a LiFePO4 battery in storage, whether to float it, and at what voltage, with each battery maker's own advice side by side.",
    (D12, "12v-lifepo4-charging-guide"): "How to charge a 12V LiFePO4 battery: 14.2V to 14.6V absorption, float optional, no equalization, charge times by charger size, and the cold limits.",
    (D12, "lifepo4-state-of-charge-wrong"): "Your battery app says 100% and the shunt says 84%? Why they disagree, which one to trust, and how to reset them so the number means something.",
    (D12, "cheapest-12v-lifepo4-battery"): "The cheapest 12V LiFePO4 battery per watt-hour right now, and the lowest price at each size, read from the makers' own stores several times a day.",
    (D24, "charging-24v-lifepo4-battery"): "How to charge a 24V LiFePO4 battery: 29.2V absorption, no equalization, how many amps, and which kind of charger does it, from the wall, solar or an alternator.",
    (D24, "24v-lifepo4-voltage-chart"): "24V LiFePO4 voltage chart: what a resting battery should read at every 10% of charge, from 27.2V full to 20V empty, and how to read two 12V in series.",
    (D48, "48v-battery-bank-calculator"): "Free 48V battery bank calculator. Enter your daily kWh and the days the bank has to last, and get the size in kWh and how many 48V 100Ah batteries that takes.",
    (D48, "golf-cart-lithium-conversion-mistakes"): "Seven mistakes that make 48V golf cart lithium conversions fail, from the wrong charger to a controller that pulls more amps than the battery allows.",
    (D48, "golf-cart-lithium-battery-calculator"): "Free golf cart lithium calculator. Enter your lead-acid set, controller amps and daily miles to get the 48V lithium Ah to buy and the range to expect.",
    (D48, "48v-200ah-lifepo4-battery"): "48V 200Ah LiFePO4 batteries store about 10kWh in one case. Live prices, and when two 100Ah batteries in parallel cost less.",
    (D48, "home-battery-system"): "What a home battery system costs: a DIY 48V LiFePO4 build priced live per kWh from the makers' stores, against typical installed quotes.",
    (D48, "off-grid-48v-battery-bank"): "How big an off-grid 48V battery bank should be: daily use times the cloudy days you need to cover, with battery counts and what each size costs today.",
    (D48, "48v-vs-12v-for-solar"): "48V or 12V for solar? A 3,000W load pulls about 234A at 12.8V and 59A at 51.2V before losses. What that means for cables, fuses and inverters.",
    (RACK, "eg4-ll-s-alternatives"): "The EG4 LL-S sells through dealers. Here are the server rack batteries you can buy straight from the maker instead, with live prices per kWh.",
    (RACK, "server-rack-battery-for-off-grid-solar"): "How many server rack batteries an off-grid home needs, sized from daily use, cloudy days and the worst month's sun, with today's prices.",
    (RACK, "how-many-server-rack-batteries"): "Free server rack battery calculator. Tick what you want to keep on and for how long, and get the number of 48V 100Ah batteries and what they cost today.",
    (RACK, "used-server-rack-batteries"): "Buying a used server rack battery: the risks, like unknown cycles and no warranty, a checklist to run before you pay, and a rule for what a fair price is.",
}


# Titles that were cut off in search results, or that told Google the wrong
# page was the one for a search. Addresses never change.
TITLE_META = {
    # 12V
    (D12, "12v-lifepo4-series-parallel-guide"): "12V LiFePO4 Series and Parallel Wiring: Limits and Rules",
    (D12, "add-different-capacity-lifepo4-battery"): "Can You Mix Different Capacity LiFePO4 Batteries in One Bank?",
    (D12, "ice-fishing-battery-guide"): "Ice Fishing Battery: Lithium Sizes, Cold Rules, Sonar Runtime",
    (D12, "van-life-battery-sizing"): "Van Life Battery Sizing: A Load Worksheet in Amp-Hours",
    (D12, "12v-lifepo4-voltage-chart"): "12V LiFePO4 Voltage Chart: Makers' Figures Side by Side",
    (D12, "inverter-low-voltage-cutoff-lifepo4"): "Inverter Low Voltage Cutoff for 12V LiFePO4: What to Set",
    (D12, "battle-born-alternatives"): "Battle Born Alternatives: 12V LiFePO4 Batteries for Less",
    (D12, "battery-runtime-calculator"): "LiFePO4 Battery Runtime Calculator: 12V, 24V and 48V",
    (D12, "lifepo4-cold-weather-charging"): "Can You Charge a LiFePO4 Battery Below Freezing? Cold Limits",
    (D12, "how-to-fuse-parallel-lifepo4-batteries"): "How to Fuse Parallel LiFePO4 Batteries: MRBF vs Class T",
    (D12, "lifepo4-battery-wont-charge-bms"): "LiFePO4 Battery Won't Charge or Reads 0V? Wake the BMS",
    (D12, "lifepo4-cell-imbalance"): "LiFePO4 Cell Imbalance: Why Charging Stops Early, and the Fix",
    (D12, "starlink-mini-12v-battery"): "Starlink Mini on a 12V Battery: Why It Drops Out, and the Fix",
    (D12, "lifepo4-state-of-charge-wrong"): "LiFePO4 Battery Percentage Wrong? App vs Shunt Explained",
    (D12, "what-size-dc-dc-charger"): "What Size DC-DC Charger for a LiFePO4 Battery? 20A to 50A",
    (D12, "eco-worthy-vs-litime-12v"): "Eco-Worthy vs LiTime 12V LiFePO4 Batteries: Live Prices",
    (D12, "12v-lifepo4-battery-for-solar"): "12V LiFePO4 Batteries for Solar: Panel Sizes and Live Prices",
    (D12, "12v-lifepo4-charging-guide"): "12V LiFePO4 Charging Guide: 14.4V Settings and Charge Times",
    (D12, "how-to-choose"): "How to Choose a 12V LiFePO4 Battery: Five Checks",
    # 24V
    (D24, "price-per-watt-hour"): "24V Battery Price per Watt-Hour: How to Compare Fairly",
    (D24, "charging-24v-lifepo4-battery"): "24V Lithium Battery Charger Guide: Voltage, Amps and Settings",
    (D24, "24v-lifepo4-voltage-chart"): "24V LiFePO4 Voltage Chart: 27.2V Full to 20V Empty",
    (D24, "what-size-inverter-for-24v-lifepo4-battery"): "What Size Inverter for a 24V LiFePO4 Battery? The Amp Rule",
    (D24, "24v-trolling-motor-battery-runtime-calculator"): "24V Trolling Motor Battery Runtime Calculator",
    (D24, "24v-battery-for-80-lb-trolling-motor"): "24V Battery for an 80 lb Trolling Motor: Which Can Run It",
    (D24, "trolling-motor-batteries"): f"24V Lithium Trolling Motor Batteries: Run Time and Prices ({_Y})",
    (D24, "rv-batteries"): "24V Lithium RV Batteries: Prices, and When 24V Makes Sense",
    (D24, "solar-batteries"): "24V Lithium Batteries for Solar: Panel Sizes and Live Prices",
    # 48V
    (D48, "server-rack-batteries"): "48V Battery Types: Rack, Wall Mount, Golf Cart and 16kWh",
    (D48, "home-battery-backup"): "48V Home Backup Battery: Cost and Hours of Runtime by Size",
    (D48, "solar-storage-batteries"): "48V Solar Batteries: Live Prices and Panels Needed by Size",
    (D48, "how-to-charge-48v-lifepo4-battery"): "48V LiFePO4 Charging Voltage: Absorption, Float, Full Charge",
    (D48, "48v-lifepo4-voltage-chart"): f"48V LiFePO4 Voltage Chart by State of Charge ({_Y})",
    (D48, "48v-vs-12v-for-solar"): "48V vs 12V for Solar: Current, Cable and Inverter Size",
    (D48, "48v-200ah-lifepo4-battery"): "48V 200Ah LiFePO4 Battery Prices: The 10kWh Class",
    (D48, "5kwh-battery"): "5kWh Battery Cost: Live Prices for the First Step Up",
    (D48, "off-grid-48v-battery-bank"): "Off-Grid 48V Battery Bank Sizing: Cloudy Days and Live Cost",
    (D48, "eco-worthy-vs-litime-48v"): "Eco-Worthy vs LiTime 48V LiFePO4 Batteries: Live Prices",
    (D48, "what-size-inverter-for-48v-battery-bank"): "What Size Inverter for a 48V Battery Bank? kW per Battery",
    (D48, "eg4-lifepower4-alternatives"): "EG4 LifePower4 Alternatives: 48V Batteries Priced Live",
    (D48, "48v-battery-bank-calculator"): "How Many 48V Batteries Do I Need? Battery Bank Calculator",
    (D48, "golf-cart-lithium-battery-calculator"): "Golf Cart Lithium Battery Calculator: How Many Ah You Need",
    (D48, "repairable-48v-lifepo4-battery"): "Repairable 48V LiFePO4 Batteries: Replaceable Cells and BMS",
    (D48, "how-to-choose"): "How to Choose a 48V LiFePO4 Battery: Five Checks",
    # server rack
    (RACK, "48v-100ah-server-rack-battery"): "48V 100Ah Server Rack Batteries: Features and Prices Compared",
    (RACK, "home-energy-storage"): "Home Battery Storage with Server Rack Batteries: Cost by Size",
    (RACK, "10kwh-battery-bank"): "10kWh Battery Bank: Two Rack Batteries, Priced by Brand",
    (RACK, "eco-worthy-cubix100-vs-litime-comflex"): "Eco-Worthy Cubix100 vs LiTime ComFlex vs SunGoldPower Rack",
    (RACK, "server-rack-battery-for-off-grid-solar"): "Server Rack Batteries for Off-Grid Solar: Sizing for Winter",
    (RACK, "rack-battery-winter-heating-guide"): "Do You Need a Self-Heating Server Rack Battery?",
    (RACK, "server-rack-battery-setup-guide"): "How to Set Up Server Rack Batteries: Addresses and Cables",
    (RACK, "server-rack-battery-ul-listing"): "UL1973, UL9540 and UL9540A for Server Rack Batteries",
    (RACK, "eg4-ll-s-alternatives"): "EG4 LL-S Alternatives: Server Rack Batteries Priced Live",
    (RACK, "what-is-a-server-rack-battery"): "What Is a Server Rack Battery? 48V Rack Modules Explained",
    (RACK, "used-server-rack-batteries"): "Used Server Rack Batteries: Risks, Checks and a Fair Price",
    (RACK, "where-to-install-server-rack-battery"): "Where Can You Install a Server Rack Battery? Code Limits",
    (RACK, "inverter-compatibility"): "Server Rack Battery Not Communicating With Inverter? Fixes",
    (RACK, "how-many-server-rack-batteries"): "How Many Server Rack Batteries Do I Need? Backup Calculator",
}


# (domain, slug) -> [callables]. Rendered right after the page's ranked table,
# or before the picks when the page is itself a budget question.
EXTRA_TABLES = {
    (D12, "marine-trolling-motor-batteries"): [_marine_by_motor, trolling_section],
    (D12, "rv-batteries"): [_rv_by_use],
    (D12, "12v-100ah-lifepo4-battery"): [lambda: brand_matrix("12v", 90, 115, "12V 100Ah")],
    (D12, "12v-200ah-lifepo4-battery"): [_two_vs_one, lambda: brand_matrix("12v", 180, 235, "12V 200Ah")],
    (D12, "heated-batteries"): [lambda: heater_cost("12v", "a 12V battery")],
    (D24, "24v-100ah-lifepo4-battery"): [lambda: brand_matrix("24v", 90, 115, "24V 100Ah")],
    (D24, "heated-batteries"): [lambda: heater_cost("24v", "a 24V battery")],
    (D24, "solar-batteries"): [_solar24],
    (D24, "rv-batteries"): [_rv24],
    (D24, "trolling-motor-batteries"): [_troll24],
    (D24, "compact-batteries"): [lambda: size_matrix(D24, 5, 62, "24V battery")],
    (D12, "compact-batteries"): [lambda: size_matrix(D12, 5, 62, "12V battery")],
    (D12, "bluetooth-batteries"): [lambda: bluetooth_cost("12v", "a 12V battery")],
    (D24, "bluetooth-batteries"): [lambda: bluetooth_cost("24v", "a 24V battery")],
    (D48, "compact-batteries"): [lambda: size_matrix(D48, 5, 62, "48V battery")],
    (D48, "server-rack-batteries"): [_formats],
    (D48, "home-battery-backup"): [_backup_hours],
    (D48, "solar-storage-batteries"): [_solar48],
    (D48, "heated-batteries"): [_heated48],
    (RACK, "home-energy-storage"): [_bank_by_brand],
    (RACK, "10kwh-battery-bank"): [_ten_kwh],
    (RACK, "48v-100ah-server-rack-battery"): [_rack_features],
    (RACK, "brand/sungoldpower"): [_sgp_packs],
    (D48, "48v-100ah-lifepo4-battery"): [lambda: brand_matrix("48v", 90, 115, "48V 100Ah")],
    (RACK, "heated-batteries"): [lambda: heater_cost("rack", "a server rack battery")],
    (RACK, "cheapest-server-rack-battery"): [lambda: brand_matrix("rack", 90, 115, "Server rack batteries")],
}
LEAD_TABLES = {
    (D12, "under-500"): [lambda: budget_ladder("12v", (100, 250, 300, 400, 500, 700, 1000), "12V battery")],
    (D24, "under-500"): [lambda: budget_ladder("24v", (300, 400, 500, 600, 900, 1200), "24V battery")],
    (D48, "under-1000"): [lambda: budget_ladder("48v", (500, 750, 1000, 1500, 2000, 2500), "48V battery")],
    (RACK, "500-to-1000"): [lambda: budget_ladder("rack", (900, 1000, 1200), "server rack battery"),
                            lambda: brand_matrix("rack", 90, 115, "", head="Server rack batteries under $1,000, brand by brand", cap=1000)],
}
DEALS_SEG = {D12: ("12v", "12V LiFePO4 batteries"), D24: ("24v", "24V LiFePO4 batteries"),
             D48: ("48v", "48V LiFePO4 batteries"), RACK: ("rack", "Server rack batteries")}

# Price pages retitled for the search they answer. The address never changes.
HUB_META = {
    (D12, "under-500"): {"h1": "Best 12V LiFePO4 Battery Under $500", "noun": "12V LiFePO4 batteries under $500",
                         "title": f"Best 12V LiFePO4 Battery Under $500, $300 and $250 ({_Y})",
                         "blurb": "The battery that stores the most energy at each budget from $100 to $1,000."},
    (D24, "under-500"): {"h1": "Best 24V LiFePO4 Battery Under $500", "noun": "24V LiFePO4 batteries under $500",
                         "title": f"Best 24V LiFePO4 Battery Under $500 and $300 ({_Y})",
                         "blurb": "The battery that stores the most energy at each budget from $300 to $1,200."},
    (D48, "under-1000"): {"h1": "Best 48V LiFePO4 Battery Under $1,000", "noun": "48V LiFePO4 batteries under $1,000",
                          "title": f"Best 48V LiFePO4 Battery Under $1,000 and $500 ({_Y})",
                          "blurb": "The battery that stores the most energy at each budget from $500 to $2,500."},
    (RACK, "500-to-1000"): {"h1": "Best Server Rack Battery Under $1,000", "noun": "server rack batteries under $1,000",
                            "title": f"Best Server Rack Battery Under $1,000 ({_Y}): 48V 100Ah Picks",
                            "blurb": "The best 48V rack battery for under $900 and under $1,000, plus each brand's cheapest."},
}
CLUSTER_META = {
    (D12, "rv-batteries"): f"Best 12V Lithium Battery for RV: Picks by How You Camp ({_Y})",
    (D12, "marine-trolling-motor-batteries"): f"Best 12V Lithium Trolling Motor Battery by Thrust ({_Y})",
}


def extra(domain, slug, lead=False):
    fns = list((LEAD_TABLES if lead else EXTRA_TABLES).get((domain, slug), []))
    if slug.startswith("brand/") and not lead:
        b = next((p["brand"] for s in SITE_SEGS[domain] for p in POOLS[s] if H["brand_slug"](p["brand"]) == slug[6:]), None)
        fns += [lambda: brand_lineup(domain, b)] if b else []
    return "".join(render(f) for f in fns)


# ---------- one size, several listings (24V product pages, Dec 29, 2026) ----------
# Google crawled seven 24V product pages and left them out. Each is one of
# several near-identical listings from the same maker, and no page said what set
# it apart. This block does, from the makers' titles and our recorded prices.
# The product template in build_sites.py shows it right after the verdict.
_TITLE_SPECS = [("ComFlex", r"comflex"), ("Victron communication", r"victron"), ("Bluetooth", r"bluetooth"),
                ("self-heating", r"self[- ]?heat|liheat"), ("low-temperature cut-off", r"low[- ]?temp"), ("IP65", r"\bIP65\b")]
_TITLE_USES = [("trolling motors", r"trolling|\bTM\b"), ("RV", r"\brvs?\b"), ("truck", r"\btruck"), ("marine", r"\bmarine\b"),
               ("off-grid", r"\boff[- ]?grid"), ("solar", r"\bsolar\b")]


def _title_bits(p):
    """What the maker's title names: case size, features, uses, pack size."""
    t = p["title"]
    group = re.search(r"\bGroup ?(\d+\w*)", t, re.I)
    return (([f"Group {group.group(1).upper()}"] if group else [])
            + [n for n, rx in _TITLE_SPECS + _TITLE_USES if re.search(rx, t, re.I)]
            + ([f"pack of {_pack_n(p)}"] if _pack_n(p) > 1 else []))


def _each(p):
    return p["price"] / _pack_n(p)


def same_battery_listings(domain, p):
    """This listing next to the same maker's other listings of the same size."""
    if domain != D24:
        return ""
    group = [q for q in POOLS.get("24v", []) if q["brand"] == p["brand"] and _size(q) == _size(p)
             and (is_single(q) or _pack_n(q) > 1) and not re.search(r"\bkits?\b|inverter", q["title"], re.I)]
    others = [q for q in group if q["url"] != p["url"]]
    if not others or len(others) == len(group):
        return ""
    esc, brand, size = H["esc"], H["esc"](p["brand"]), f"24V {_size(p)}Ah"
    title = lambda q: esc(H["PROD_TITLE"].get(("24v", q["url"])) or label(q))
    link = lambda q: f'<a href="{esc(H["_pref"](q))}">{title(q)}</a>'
    bits = {q["url"]: _title_bits(q) for q in group}
    mine = bits[p["url"]]
    packs = any(_pack_n(q) > 1 for q in group)
    each = " per battery" if packs else ""
    only = [x for x in mine if not any(x in bits[q["url"]] for q in others)]
    first = (f"Of the {len(group)}, only this title names {' and '.join([', '.join(only[:-1]), only[-1]] if len(only) > 1 else only)}." if only else
             "Everything this title names also appears in at least one of the others.")
    case = lambda q: next((x for x in bits[q["url"]] if x.startswith("Group ")), None)
    twin = min(others, key=lambda q: (not (case(p) and case(q) == case(p)), -len(set(mine) & set(bits[q["url"]])), len(set(mine) ^ set(bits[q["url"]])),
                                      abs(_each(q) - _each(p)), q["title"]))
    gap = _each(p) - _each(twin)
    when = "today" if p.get("available", True) and twin.get("available", True) else "at the last recorded prices"
    today = (f"The two cost the same{each} {when}." if abs(gap) < .005 else
             f'This one costs {_costx(gap)} {"more" if gap > 0 else "less"}{each} {when}.')
    notes = [f"<b>Most similar listing title:</b> {link(twin)}. {today}"]
    live = [q for q in group if q.get("available", True)]
    if live:
        low = min(live, key=lambda q: (_each(q), _pack_n(q), q["title"]))
        save = _each(p) - _each(low)
        if save >= .005:
            notes.append(f'<b>Cheapest {"to order" if ships_later(low) else "in stock"}:</b> {link(low)}{later(low)}, {_costx(save)} less{each} than this one. '
                         "Pay the difference only if you need something this title names and that one doesn't.")
        elif p in live:
            notes.append(f"<b>Cheapest {'to order' if to_order(*live) != 'in stock' else 'in stock'}:</b> none of the others {to_order(*live)} costs less{each} today.")
    body = []
    for q in sorted(group, key=lambda q: (_each(q), _pack_n(q), q["title"])):
        cost = _costx(q["price"])
        if _pack_n(q) > 1:
            cost += f'<br><span class="pricedata">{_exact(_each(q))} each</span>'
        if not q.get("available", True):
            cost = "Last recorded: " + cost
        body.append([f"<b>{title(q)}</b> (this page)" if q["url"] == p["url"] else link(q),
                     ", ".join(bits[q["url"]]) or "Size only", cost,
                     f'<span class="pricedata">${H["ppw"](q):.3f}</span>', (ships_later(q).capitalize() or "In stock") if q.get("available", True) else "Check stock"])
    return (f"<h2>How this differs from {brand}'s other {size} listings</h2><div class='prose'>"
            f"<p>{brand} has {len(group)} separate listings at this size. {first}</p>"
            + table(["Listing", "What its title names", "Price", "$/Wh", "Last stock check"], body, (2, 3))
            + "<ul>" + "".join(f"<li>{n}</li>" for n in notes) + "</ul>"
            "<p class='muted'>We compare listings, not hardware. A feature missing from a title may still be on the battery, so check the "
            "dimensions, terminals and BMS rating on the maker's page before you order.</p></div>")


# ---------- sitemaps ----------
# Dec 28, 2026: thin and near-duplicate pages leave the sitemaps. They keep
# their address, their links and their place in /guides/; nothing is deleted
# or blocked. The rules read stable facts (brand, capacity, page type), never
# a price, so an hourly refresh can't put a page back. A page with any Google
# impressions on record stays listed whatever the rules say.
SITEMAP_KEEP = {
    D12: {"/ice-fishing-battery-guide/", "/battle-born-alternatives/"},
    D24: {"/solar-batteries/", "/litime-vs-eco-worthy-24v/", "/product/litime-24v-100ah-bluetooth-smart/"},
    D48: {"/product/litime-48v-60ah-trolling-golf/", "/eg4-lifepower4-alternatives/", "/deals/", "/brand/renogy/",
          "/heated-batteries/", "/compact-batteries/"},
    RACK: {"/over-2000/", "/500-to-1000/", "/heated-batteries/", "/brand/vatrer/", "/brand/sungoldpower/",
           "/eg4-ll-s-alternatives/"},
}
SITEMAP_DROP = {
    D12: {"/500-to-1000/", "/over-1000/", "/deals/", "/group-size-batteries/", "/brand/bluetti/"},
    D24: {"/500-to-1000/", "/over-1000/", "/deals/", "/bluetooth-batteries/", "/24v-battery-for-cpap/"},
    D48: {"/1000-to-2000/", "/over-2000/", "/bluetooth-batteries/", "/brand/vatrer/"},
    RACK: {"/1000-to-2000/", "/deals/", "/bluetooth-batteries/"},
}


def product_keepers(domain, items):
    """One product page per distinct battery: (brand, capacity, heated or not).

    `items` is [(path, product)]. Bundles never represent a battery. Among
    near-identical listings the one whose title names the most features wins
    (that's the one the picks name when prices tie), then the shortest address.
    Both only change when a listing itself changes."""
    best, rank = {}, {}
    kept = SITEMAP_KEEP.get(domain, ())
    for path, p in items:
        if path in kept:  # it already represents its battery
            best[(p["brand"], round(ah(p)), "heat" in H["_row_feats"](p))] = path
    for path, p in items:
        if not is_single(p) or re.search(r"\bpackage\b", p.get("title") or "", re.I):
            continue
        k = (p["brand"], round(ah(p)), "heat" in H["_row_feats"](p))
        if best.get(k) in kept:
            continue
        score = (_perks(p), len(path), path)
        if k not in rank or score < rank[k]:
            best[k], rank[k] = path, score
    return set(best.values())


def sitemap_reason(domain, path, keepers=None):
    """Why a page is left out of its sitemap, or '' when it belongs there."""
    if path in SITEMAP_KEEP.get(domain, ()):
        return ""
    if path in SITEMAP_DROP.get(domain, ()):
        return "near-copy of another page"
    if re.fullmatch(r"/[a-z0-9-]+-alternatives/", path):
        return "template brand page"
    if path.startswith("/product/") and domain != RACK and keepers is not None and path not in keepers:
        return "duplicate, bundle or sold under another listing"
    return ""
