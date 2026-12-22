# content_runtime_matrix.py: templated "how long will a 12V <capacity> battery
# run a <appliance>" pages for 12vlifepo4battery.com (growth experiment,
# 2026-12-13, test site). Each page is generated from one load definition and
# one capacity class, using the single method of the fridge, CPAP and
# calculator pages: delivered Wh = 12.8V x Ah x 0.85 usable x conversion
# factor (1.0 DC, 0.9 DC converter, 0.85 inverter); runtime = delivered Wh /
# average watts. Every wattage is a typical figure labelled as such.
#
# The 100Ah fridge combination is skipped on purpose: the hand-written
# /how-long-will-12v-100ah-run-a-fridge/ page already answers it, and the
# hub and sibling pages link there instead.
#
# Output strings are passed through build_sites.fmt() (str.format), so they
# must not contain literal curly braces other than real placeholders.

VOLTS = 12.8
USABLE = 0.85
EFF = {"dc": 1.0, "conv": 0.9, "ac": 0.85}
PATH_LABEL = {
    "dc": "12V DC, no conversion loss",
    "conv": "DC converter, about 10% loss",
    "ac": "inverter, about 15% loss",
}
CAPS = [
    (100, "12v-100ah-lifepo4-battery", "ah90_115"),
    (200, "12v-200ah-lifepo4-battery", "ah180_230"),
    (314, "12v-314ah-lifepo4-battery", "ah280_330"),
]
HUB_SLUG = "how-long-will-a-12v-lifepo4-battery-run"
EXISTING = {("fridge", 100): "how-long-will-12v-100ah-run-a-fridge"}
UPDATED = "2026-12-18"  # per-model runtime table added (was 2026-12-13)


def delivered(ah, path):
    return VOLTS * ah * USABLE * EFF[path]


def hours(ah, watts, path):
    return delivered(ah, path) / watts


def nameplate(ah):
    return VOLTS * ah


def wh(x):
    return f"{x:,.0f}Wh"


def say(h, per=None, unit=None):
    """Human runtime: hours, days, or uses (nights/evenings) at `per` hours each."""
    if per and unit:
        return f"about {h / per:.1f} {unit} ({h:.0f} hours)"
    if h >= 48:
        return f"about {h / 24:.1f} days ({h:.0f} hours)"
    return f"about {h:.1f} hours"


def short(h, per=None, unit=None):
    if per and unit:
        return f"{h / per:.1f} {unit}"
    if h >= 48:
        return f"{h / 24:.1f} days"
    return f"{h:.1f} hrs"


# Each load: key, slug tail, names, scenarios [(label, watts, path)], an
# optional "per use" unit (nights at 8 hours, etc.), a unique intro, a
# capacity-specific sentence per class, a "what changes the answer" note, and
# one load-specific FAQ.
LOADS = [
    {
        "key": "fridge",
        "tail": "run-a-fridge",
        "name": "a fridge",
        "short": "fridge", "title": "a Fridge", "a": ("for a 12V compressor fridge in a cool room", "for a full-size home fridge through an inverter"),
        "scen": [("12V compressor fridge, cool day (45W compressor, about 40% duty)", 18, "dc"),
                 ("12V compressor fridge, hot day (about 65% duty)", 29, "dc"),
                 ("Full-size home fridge through an inverter", 53, "ac")],
        "per": None, "unit": None,
        "intro": "A fridge never switches off, so it is the load that sets the size of most off-grid banks. What matters is its average draw: a 45W 12V compressor fridge cycles on and off and averages about 18W in a cool room, while a home fridge needs an inverter and averages about 53W.",
        "cap": {200: "At 2,560Wh nameplate the 200Ah class is where a 12V fridge stops being a daily worry and becomes a multi-day one.",
                314: "The 314Ah class, 4,019Wh in one case, carries a 12V fridge for about a week in mild weather, which is why full-time van and cabin setups lean toward it."},
        "notes": "Heat is the biggest lever: the same 12V fridge goes from about 40% duty in a 21°C room to about 65% on a 32°C day, and that alone cuts runtime by more than a third. Keep the fridge out of direct sun, leave a gap for airflow behind the compressor, and open the lid less. A DC compressor fridge skips the inverter's 15% loss, which is why it laps a home fridge on the same battery. The full duty-cycle math by fridge class is on the <a href='/how-long-will-12v-100ah-run-a-fridge/'>100Ah fridge guide</a>.",
        "faq": ("Is a 12V fridge or a home fridge better on a battery?",
                "On the same battery a 12V compressor fridge runs about three times longer than a home fridge through an inverter: about 18W average on DC against about 53W through an inverter that loses another 15%."),
    },
    {
        "key": "cpap",
        "tail": "run-a-cpap",
        "name": "a CPAP",
        "short": "CPAP", "title": "a CPAP", "a": ("for therapy only", "with the heated humidifier and tube on"),
        "scen": [("CPAP, therapy only, no humidifier", 20, "conv"),
                 ("CPAP with heated humidifier and heated tube", 75, "conv")],
        "per": 8, "unit": "nights",
        "intro": "For a CPAP the useful answer is nights, not hours, and the humidifier decides it. Therapy alone draws about 20W through the machine's DC converter; switch on the heated humidifier and heated tube and the same machine can pull about 75W. Figures are typical, so check the power-supply label on yours.",
        "cap": {100: "A single 12V 100Ah pack (1,280Wh) is the classic weekend CPAP battery: plenty with the humidifier off, tight with it on.",
                200: "Doubling to 200Ah (2,560Wh) is what makes a heated humidifier practical for a long weekend without recharging.",
                314: "A 314Ah pack (4,019Wh) covers about five nights of humidified therapy, or close to three weeks without the humidifier."},
        "notes": "Turning the humidifier and heated tube off, or down, is worth more than any battery upgrade: it is the difference between roughly 6 nights and under 2 on a 100Ah pack. Use the machine's own DC cord rather than its AC brick on an inverter, which adds loss and the inverter's idle draw. If therapy is not optional, size for the worst night you might actually run, not the best. Nights-per-charge by humidifier setting are worked in the <a href='/12v-battery-for-cpap/'>CPAP battery guide</a>.",
        "faq": ("Should I run my CPAP humidifier on battery?",
                "Only if the battery is sized for it. The heated humidifier and tube can roughly quadruple the draw, from about 20W to about 75W, so the same battery lasts about a quarter as many nights."),
    },
    {
        "key": "starlink",
        "tail": "run-starlink-mini",
        "name": "Starlink Mini",
        "short": "Starlink Mini", "title": "Starlink Mini", "a": ("with light use on 12V DC", "on its AC adapter through an inverter"),
        "scen": [("Starlink Mini on 12V DC, light use", 25, "dc"),
                 ("Starlink Mini on 12V DC, heavy use", 40, "dc"),
                 ("Starlink Mini on its AC adapter through an inverter", 40, "ac")],
        "per": None, "unit": None,
        "intro": "Starlink Mini is the remote-work load: small, but on all day. Starlink's <a href='https://starlink.com/specifications?spec=5' rel='nofollow'>published specifications</a> give an average draw of 25 to 40W, and the Mini accepts 12V DC directly, so it can skip the inverter entirely.",
        "cap": {100: "On a 12V 100Ah pack (1,280Wh) the Mini alone runs for a day or more, but a fridge sharing the same battery halves that.",
                200: "A 200Ah pack (2,560Wh) gives the Mini two to four days on its own, or a full workday plus a fridge with room to spare.",
                314: "A 314Ah pack (4,019Wh) is a remote-work battery: several days of Mini on its own, or the Mini, a laptop and a fridge together through a cloudy stretch."},
        "notes": "Power it from 12V DC where you can: the AC adapter on an inverter costs about 15% plus the inverter's idle draw, which on a 40W load is a bigger share than on a heavy load. Snow melt, heavy traffic and a hot dish all push draw toward the top of the range. If you only need it for work hours, switching it off overnight is the single biggest saving. If it reboots on 12V with the 15 m cable, that is voltage drop in the cable: the <a href='/starlink-mini-12v-battery/'>Starlink Mini on 12V guide</a> covers the short-cable, USB-C PD and boost-converter fixes. Combine it with your other loads in the <a href='/van-life-battery-sizing/'>van-life sizing worksheet</a>.",
        "faq": ("Can Starlink Mini run directly off a 12V battery?",
                "Starlink lists a 12 to 48V DC input for the Mini, so it can run from a 12V LiFePO4 battery with the right DC cable, without an inverter. That avoids roughly 15% conversion loss."),
    },
    {
        "key": "laptop",
        "tail": "run-a-laptop",
        "name": "a laptop",
        "short": "laptop", "title": "a Laptop", "a": ("for light use on a 12V USB-C charger", "working hard on its AC brick through an inverter"),
        "scen": [("Laptop, light use, 12V USB-C charger", 30, "conv"),
                 ("Laptop, working hard, 12V USB-C charger", 60, "conv"),
                 ("Laptop on its AC brick through an inverter", 60, "ac")],
        "per": 8, "unit": "workdays",
        "intro": "A laptop is easy to underestimate in both directions: it sips power browsing and pulls hard when compiling, rendering or charging from flat. A typical 60W draw while working and about 30W for light use are planning figures; your charger's wattage rating is the ceiling.",
        "cap": {100: "A 12V 100Ah battery (1,280Wh) is roughly two workdays of steady laptop use, more if the work is light.",
                200: "A 200Ah pack (2,560Wh) turns that into most of a working week on the laptop alone.",
                314: "On a 314Ah pack (4,019Wh) the laptop stops being a battery question at all; the fridge and heater around it will decide your sizing."},
        "notes": "Charge with a 12V USB-C PD car charger instead of the laptop's AC brick on an inverter: the DC route loses about 10% against the inverter's 15%, and the inverter's own idle draw disappears. Screen brightness and heavy CPU work move the draw more than anything else. If several devices share an inverter, run them in one block and switch the inverter off between. Work your own wattage in the <a href='/battery-runtime-calculator/'>runtime calculator</a>.",
        "faq": ("Is it better to charge a laptop from 12V or through an inverter?",
                "From 12V where your laptop supports USB-C PD car charging. On this site's method that loses about 10% against about 15% through an inverter, and you avoid the inverter's idle draw."),
    },
    {
        "key": "heater",
        "tail": "run-a-diesel-heater",
        "name": "a diesel heater",
        "short": "diesel heater", "title": "a Diesel Heater", "a": ("on its low setting", "on its high setting"),
        "scen": [("Diesel heater, low setting, running", 15, "dc"),
                 ("Diesel heater, high setting, running", 40, "dc")],
        "per": 10, "unit": "nights",
        "intro": "A diesel heater burns fuel for heat, so the battery only runs its fan, fuel pump and control board. Once lit that is typically 10 to 40W depending on the setting; the glow plug pulls much more for the first few minutes of each start, which is why fewer restarts help.",
        "cap": {100: "A 12V 100Ah pack (1,280Wh) runs a diesel heater through several winter nights on its own, if the heater is all it runs.",
                200: "A 200Ah pack (2,560Wh) is the comfortable winter van size: heater, fridge and lights together through a cold weekend.",
                314: "A 314Ah pack (4,019Wh) gives the heater well over a week of nights by itself, with plenty left for everything else in a cold-weather build."},
        "notes": "The figures assume steady running at a 10-hour night; every cold start adds a glow-plug burst, so a heater that cycles on and off all night uses more than one left on low. Cold also matters for the battery: LiFePO4 can discharge below freezing but must not charge below about 0°C without low-temperature protection or a heated pack. Low-temperature charging rules are in the <a href='/12v-lifepo4-charging-guide/'>charging guide</a>, and the <a href='/ice-fishing-battery-guide/'>ice fishing guide</a> works a full cold-weather day.",
        "faq": ("Why does my diesel heater drain the battery on start-up?",
                "The glow plug draws far more than the running fan and pump for the first few minutes of each start. A heater that restarts often uses more battery than one left running on a low setting."),
    },
    {
        "key": "lights",
        "tail": "run-led-lights",
        "name": "LED lights",
        "short": "LED lights", "title": "LED Lights", "a": ("for a few fixtures", "with full lighting on"),
        "scen": [("A few 12V LED fixtures", 10, "dc"),
                 ("Full LED lighting, 12V", 20, "dc")],
        "per": 5, "unit": "evenings",
        "intro": "LED lighting is the smallest load in most builds and the one people oversize for. A van or cabin lit by 12V LEDs typically draws 10 to 20W with everything on, so the question is how many evenings, not how many hours.",
        "cap": {100: "Even a 12V 100Ah pack (1,280Wh) lights a space for weeks of evenings if lighting is all it does.",
                200: "Lighting alone will never use a 200Ah pack (2,560Wh); if you are sizing at this class, it is for the fridge or heater, and lights are a rounding error.",
                314: "On a 314Ah pack (4,019Wh) the lights could run every evening for a month or more; size this class for the big loads, not the lights."},
        "notes": "Wire LEDs on 12V DC rather than plugging household bulbs into an inverter: the inverter's idle draw alone can exceed the lights' consumption. Dimmers and warm-white strips cut draw further. The evenings figure assumes 5 hours a night with everything on; add your lights to the bigger loads in the <a href='/van-life-battery-sizing/'>van-life sizing worksheet</a> to size the whole bank.",
        "faq": ("Do LED lights drain a 12V battery fast?",
                "No. At 10 to 20W for a typical 12V LED setup, lighting is the smallest load in most builds. Running household bulbs through an inverter is what wastes power, because the inverter's own idle draw can exceed the lights'."),
    },
    {
        "key": "trolling",
        "tail": "run-a-30lb-trolling-motor",
        "name": "a 30lb trolling motor",
        "short": "30lb trolling motor", "title": "a 30lb Trolling Motor", "a": ("at full speed", "at mid speed"),
        "scen": [("30lb thrust trolling motor at full speed (about 30A)", 360, "dc"),
                 ("30lb thrust trolling motor at mid speed (about 15A)", 180, "dc")],
        "per": None, "unit": None,
        "intro": "A 30lb thrust trolling motor is the heaviest load on this list: typically about 30A at full speed, roughly 360W, and about half that at mid speed. Real draw depends on the motor's amp chart, the hull, wind and current, so read these as planning figures.",
        "cap": {100: "A 12V 100Ah pack (1,280Wh) gives about three hours flat out, which is why most anglers run mid speed and get a full morning.",
                200: "A 200Ah pack (2,560Wh) doubles that to about six hours at full speed, a full day on the water at mixed speeds.",
                314: "A 314Ah pack (4,019Wh) is more than a 30lb motor usually needs in a day; check the weight and BMS current rating before choosing it for a small boat."},
        "notes": "Speed setting dominates: drag rises steeply with speed, so a motor at half speed often runs more than twice as long. Check the battery's continuous BMS current is above the motor's maximum amp draw, and use the wire gauge the motor maker specifies. LiFePO4 holds its voltage under load, so the motor keeps its speed until the battery is nearly empty. Boat-specific picks are on the <a href='/marine-trolling-motor-batteries/'>trolling motor batteries page</a>.",
        "faq": ("What size LiFePO4 battery do I need for a 30lb trolling motor?",
                "For a half-day of mixed speeds a 12V 100Ah pack is usually enough; for a full day at higher speeds, a 200Ah. Check the battery's continuous BMS current exceeds the motor's maximum draw, typically about 30A for a 30lb motor."),
    },
    {
        "key": "ham",
        "tail": "run-a-ham-radio",
        "name": "a ham radio",
        "short": "ham radio", "title": "a Ham Radio", "a": ("in receive only", "operating with 10% transmit"),
        "scen": [("100W HF rig, receive only (about 1.5A)", 20, "dc"),
                 ("100W HF rig, 10% transmit (about 20A on transmit)", 43, "dc")],
        "per": None, "unit": None,
        "intro": "A ham radio's draw depends on how much you talk. A typical 100W HF rig idles in receive at about 1.5A, roughly 20W, and pulls about 20A on transmit. At a 10% transmit share that averages about 43W, which is the figure to plan field days and emergency operation around.",
        "cap": {100: "A 12V 100Ah pack (1,280Wh) covers a full field day of mixed operating with margin, and LiFePO4's flat voltage keeps the rig above its low-voltage limit until the end.",
                200: "A 200Ah pack (2,560Wh) is two days of mixed operating, or a long emergency net without recharging.",
                314: "A 314Ah pack (4,019Wh) is a multi-day emergency station battery: more than three days of mixed operating on the method below."},
        "notes": "Transmit share is the lever: digital modes such as FT8 transmit about half the time, which raises the average sharply, while mostly listening keeps it near the receive figure. LiFePO4 suits radios because it stays near 13V for most of its discharge; check the rig's input range before connecting directly, and fuse the lead. Work your own transmit share in the <a href='/battery-runtime-calculator/'>runtime calculator</a> by entering the average watts.",
        "faq": ("Is a LiFePO4 battery good for a ham radio?",
                "Yes. A 12V LiFePO4 battery stays near 13V for most of its discharge, so a rig stays above its low-voltage limit until the battery is nearly empty. Check the radio's input range and fuse the power lead."),
    },
]


def page_slug(load, ah):
    return EXISTING.get((load["key"], ah)) or f"how-long-will-12v-{ah}ah-{load['tail']}"


def _matrix_table(load, this_ah):
    head = "".join(
        f"<th class='num'>{'<b>' if ah == this_ah else ''}12V {ah}Ah{'</b>' if ah == this_ah else ''}</th>"
        for ah, _, _ in CAPS)
    rows = ""
    for label, w, path in load["scen"]:
        cells = ""
        for ah, _, _ in CAPS:
            t = short(hours(ah, w, path), load["per"], load["unit"])
            cells += f"<td class='num'>{'<b>' + t + '</b>' if ah == this_ah else t}</td>"
        rows += f"<tr><td>{label}</td><td class='num'>{w}W</td><td>{PATH_LABEL[path]}</td>{cells}</tr>"
    per_note = (f" {load['unit'].capitalize()} assume {load['per']} hours each." if load["per"] else "")
    return ("<table><thead><tr><th>Load (typical, check your label)</th><th class='num'>Average draw</th>"
            f"<th>Powered by</th>{head}</tr></thead><tbody>{rows}</tbody></table>"
            f"<p class='note'>Planning estimates on one method: 12.8V × Ah × 85% usable × the conversion factor, divided by average watts.{per_note} The bold column is this page's battery.</p>")


def make_page(load, ah, cap_slug, filt):
    first = load["scen"][0]
    last = load["scen"][-1] if len(load["scen"]) > 1 else first
    h_first = hours(ah, first[1], first[2])
    h_last = hours(ah, last[1], last[2])
    per, unit = load["per"], load["unit"]
    answer = (f"A 12V {ah}Ah LiFePO4 battery runs {load['name']} for <b>{say(h_first, per, unit)}</b> "
              f"at a typical {first[1]}W {load['a'][0]}, "
              f"and <b>{say(h_last, per, unit)}</b> at {last[1]}W {load['a'][1]}. ")
    lede = (answer + load["cap"].get(ah, "") +
            f" The table below works every case on 100Ah, 200Ah and 314Ah, and the live table under it prices the {{n}} tracked 12V {ah}Ah models (cheapest stored energy today: <b>${{minppw}}/Wh</b>).")
    d_first = delivered(ah, first[2])
    worked = (f"<p><b>Worked example, {first[0].lower()}:</b> 12.8V × {ah}Ah = {wh(nameplate(ah))} nameplate; × 0.85 usable = "
              f"{wh(VOLTS * ah * USABLE)}; × {EFF[first[2]]:g} for {PATH_LABEL[first[2]].split(',')[0]} = {wh(d_first)} delivered; "
              f"÷ {first[1]}W = {h_first:.1f} hours"
              + (f", or {h_first / per:.1f} {unit} at {per} hours each" if per else "") + ".</p>")
    others = [(a, s) for a, s, _ in CAPS if a != ah]
    other_links = " and ".join(
        f"<a href='/{page_slug(load, a)}/'>12V {a}Ah</a>" for a, _ in others)
    sections = [
        (f"Runtime for {load['name']} on 100Ah, 200Ah and 314Ah", [
            f"<p>{load['intro']}</p>",
            _matrix_table(load, ah),
        ]),
        ("How the numbers are worked", [
            "<p>Every figure on this page uses the same method as this site's <a href='/battery-runtime-calculator/'>battery runtime calculator</a> and its fridge and CPAP guides: usable energy is 85% of nameplate, a DC converter costs about 10%, an inverter about 15%, and runtime is delivered watt-hours divided by <b>average</b> watts. No other publisher's runtime figures are used.</p>",
            worked,
            f"<p>To use your own number, read the average draw from a plug-in energy meter or a battery monitor's shunt over a day, and enter it in the <a href='/battery-runtime-calculator/'>calculator</a>; it returns hours on all three classes and the amp-hours a bank needs for your days between charges.</p>",
        ]),
        ("What changes the answer", [f"<p>{load['notes']}</p>"]),
        ("Choosing the battery", [
            f"<p>The live table below ranks every tracked <a href='/{cap_slug}/'>12V {ah}Ah LiFePO4 battery</a> by price per watt-hour, the fair comparison when capacities differ slightly; today the cheapest is {{cheap_title}} at {{cheap_price}} (${{cheap_ppw}}/Wh). The same question on the {other_links} class, and for every other common load, is on the <a href='/{HUB_SLUG}/'>runtime table for all loads</a>. If one battery is not enough, build the bank from identical units; the <a href='/12v-lifepo4-series-parallel-guide/'>series and parallel guide</a> has the rules.</p>",
        ]),
    ]
    faq_q2, faq_a2 = load["faq"]
    faqs = [
        (f"How long will a 12V {ah}Ah LiFePO4 battery run {load['name']}?",
         f"About {say(h_first, per, unit)[6:]} at a typical {first[1]}W and about {say(h_last, per, unit)[6:]} at {last[1]}W, on this site's method (12.8V × {ah}Ah × 85% usable, less any conversion loss, divided by average watts)."),
        (faq_q2, faq_a2),
        (f"How do I work out the runtime for my own {load['short']}?",
         f"Measure its average draw in watts, then divide the battery's delivered energy by it. A 12V {ah}Ah LiFePO4 delivers about {wh(delivered(ah, 'dc'))} on 12V DC, {wh(delivered(ah, 'conv'))} through a DC converter or {wh(delivered(ah, 'ac'))} through an inverter. The runtime calculator on this site does the division for you."),
    ]
    title_name = load["title"]
    return {
        "slug": page_slug(load, ah),
        "updated": UPDATED,
        "card": False,
        "title": f"How Long Will a 12V {ah}Ah LiFePO4 Battery Run {title_name}? Worked Hours",
        "desc": f"A 12V {ah}Ah LiFePO4 battery runs {load['name']} for {say(h_first, per, unit)[6:]} at {first[1]}W. Typical draws, the formula, a 100/200/314Ah comparison and live prices, refreshed {{date}}.",
        "h1": f"How Long Will a 12V {ah}Ah LiFePO4 Battery Run {title_name}?",
        "blurb": f"{say(h_first, per, unit)[0].upper()}{say(h_first, per, unit)[1:]} at {first[1]}W, worked openly, with 100Ah, 200Ah and 314Ah side by side.",
        "lede": lede,
        "filter": filt,
        "table_heading": f"12V {ah}Ah LiFePO4 batteries, ranked by $/Wh",
        "sections": sections,
        "faqs": faqs,
        "related": [cap_slug, "battery-runtime-calculator", HUB_SLUG] + _same_cap_others(load, ah),
        # Read by build_sites.py to render the per-model runtime table: the
        # first scenario of this load worked on each tracked model's own
        # rated Wh (same method, real catalog capacities).
        "runtime": {"label": first[0], "w": first[1], "eff": EFF[first[2]],
                    "path": PATH_LABEL[first[2]], "per": per, "unit": unit,
                    "ah": ah, "name": load["name"]},
    }


def _same_cap_others(load, ah, n=2):
    """The next n loads in LOADS order on the same capacity class, so each
    runtime page links sideways as well as up to its hub."""
    i = next(k for k, l in enumerate(LOADS) if l["key"] == load["key"])
    others = LOADS[i + 1:] + LOADS[:i]
    return [page_slug(l, ah) for l in others[:n]]


def make_hub():
    head = "".join(f"<th class='num'>12V {ah}Ah</th>" for ah, _, _ in CAPS)
    rows = ""
    for load in LOADS:
        label, w, path = load["scen"][0]
        cells = "".join(
            f"<td class='num'><a href='/{page_slug(load, ah)}/'>{short(hours(ah, w, path), load['per'], load['unit'])}</a></td>"
            for ah, _, _ in CAPS)
        rows += f"<tr><td>{label}</td><td class='num'>{w}W</td>{cells}</tr>"
    return {
        "slug": HUB_SLUG,
        "updated": UPDATED,
        "title": "How Long Will a 12V LiFePO4 Battery Run It? Runtime Table for 8 Common Loads",
        "desc": "Runtime of 12V 100Ah, 200Ah and 314Ah LiFePO4 batteries on a fridge, CPAP, Starlink Mini, laptop, diesel heater, LED lights, trolling motor and ham radio, worked on one method. Prices refreshed {date}.",
        "h1": "How Long Will a 12V LiFePO4 Battery Run It? Runtime by Load and Capacity",
        "blurb": "One table: eight common 12V loads on 100Ah, 200Ah and 314Ah, each linked to its worked page.",
        "lede": "<b>Runtime = 12.8V × amp-hours × 0.85 usable ÷ average watts</b>, less about 10% through a DC converter or 15% through an inverter. On that method a 12V 100Ah LiFePO4 delivers 1,088Wh to a DC load, a 200Ah 2,176Wh and a 314Ah about 3,416Wh. The table below applies it to eight common loads at typical draws; each cell links to the page that works the numbers. The live table under it prices the {n} tracked 12V models from 100Ah to 314Ah (cheapest stored energy today: <b>${minppw}/Wh</b>).",
        "filter": "ah90_330",
        "table_heading": "12V LiFePO4 batteries from 100Ah to 314Ah, ranked by $/Wh",
        "sections": [
            ("Runtime by load and battery size", [
                "<table><thead><tr><th>Load (typical, check your label)</th><th class='num'>Average draw</th>"
                f"{head}</tr></thead><tbody>{rows}</tbody></table>",
                "<p class='note'>Typical draws for planning, not measurements of your equipment. CPAP figures are nights of 8 hours, diesel heater nights of 10 hours, LED lighting evenings of 5 hours and laptop workdays of 8 hours; every other figure is continuous running. Each linked page shows heavier and lighter cases for the same load.</p>",
            ]),
            ("Using the table", [
                "<p>Find your load, then read across to the battery size. If you run several loads, add their average watts and use the <a href='/battery-runtime-calculator/'>battery runtime calculator</a>, which does the same arithmetic for any wattage and names the smallest bank that covers your days between charges. For a full van or cabin audit, start from the <a href='/van-life-battery-sizing/'>van-life sizing worksheet</a>.</p>",
                "<p>Two patterns repeat across every row. Loads that run on 12V DC go further than the same loads through an inverter, by about 15%. And the battery classes scale cleanly: 200Ah doubles every 100Ah figure and 314Ah multiplies it by 3.14, so the choice comes down to how many days between charges you need and the price per watt-hour in the table below.</p>",
            ]),
        ],
        "faqs": [
            ("How long will a 12V 100Ah LiFePO4 battery last?",
             "It depends on the load: about 1,088Wh reaches a 12V DC load on this site's method, so a 20W load runs about 54 hours, a 50W load about 22 hours and a 360W trolling motor about 3 hours."),
            ("Does a 200Ah battery last twice as long as a 100Ah?",
             "Yes, at the same load and voltage. Runtime scales with amp-hours, so a 12V 200Ah LiFePO4 runs any load about twice as long as a 100Ah, and a 314Ah about 3.14 times as long."),
            ("Why use average watts instead of the label rating?",
             "Many loads cycle. A fridge compressor or a radio transmitter is on only part of the time, so the label figure overstates the draw. Average watts over a day is the number that predicts runtime."),
        ],
        "related": ["battery-runtime-calculator", "how-long-will-12v-100ah-run-a-fridge", "12v-battery-for-cpap"],
    }


# ---------- folded into the capacity pages (Dec 22, 2026) ----------
# Jay's call on Dec 22 ("Fold them in"): Search Console showed 4 of the 12V
# site's 172 pages indexed and none of these 25 runtime pages with a click
# or an impression, so the hub, the 23 matrix pages and the hand-written
# 100Ah fridge guide were removed. Their numbers now live on the three
# capacity pages (capacity_section) and the calculator page (hub_section).
# runtime_pages() is kept for history but no longer called by the guides.
CAP_PAGE = {ah: slug for ah, slug, _ in CAPS}


# One line icon per load, 24px grid, drawn for this site.
ICONS = {
    "fridge": "M6 3h12v18H6zM6 10h12M9 6v1.5M9 13v3",
    "cpap": "M4 13a5 5 0 0 1 10 0v3H4zM14 14h2a3 3 0 0 0 3-3V4M7 19h4",
    "starlink": "M3 8l13-4 5 6-13 4zM12 13l1 7M9 20h8",
    "laptop": "M5 5h14v10H5zM2 19h20",
    "heater": "M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 1-3-1-5 1-9z",
    "lights": "M9 18h6M10 21h4M8 14a6 6 0 1 1 8 0c-1 1-1 2-1 4H9c0-2 0-3-1-4z",
    "trolling": "M12 2v13M8 2h8M12 15v6M12 18c-3-3-6-2-7 0 2 2 5 2 7 0zM12 18c3-3 6-2 7 0-2 2-5 2-7 0z",
    "ham": "M3 9h18v11H3zM7 9l9-6M6 13h6M6 16h6M16.5 12.5a2 2 0 1 0 .1 0z",
}
BAR_KEY = "<span class=\"gx\">Bar: hours of running</span>"


def load_cell(key, label, share):
    return (f"<span class='ld'><svg viewBox='0 0 24 24' aria-hidden='true'><path d='{ICONS[key]}'/></svg><span>{label}"
            f"<span class='bar' aria-hidden='true'><i style='--w:{max(1, share * 100):.0f}'></i></span></span></span>")


def cap_anchor(ah):
    return f"/{CAP_PAGE[ah]}/#runtime" if ah in CAP_PAGE else "/battery-runtime-calculator/#runtime-table"


def capacity_section(ah):
    """Runtime for every common load on one capacity class, plus the method,
    a worked example and the per-load notes that the matrix pages carried."""
    rows = ""
    longest = max(hours(ah, w, path) for load in LOADS for _, w, path in load["scen"])
    for load in LOADS:
        for label, w, path in load["scen"]:
            rows += (f"<tr><td>{load_cell(load['key'], label, hours(ah, w, path) / longest)}</td><td class='num'>{w}W</td>"
                     f"<td class='num'>{short(hours(ah, w, path), load['per'], load['unit'])}</td>"
                     f"<td>{PATH_LABEL[path]}</td></tr>")
    first = LOADS[0]["scen"][0]
    d = delivered(ah, first[2])
    tips = "".join(
        f"<li><b>{load['short'][0].upper() + load['short'][1:]}:</b> "
        f"{load['cap'].get(ah, '')} {load['notes'].split('. ')[0].rstrip('.')}.</li>"
        for load in LOADS)
    return (f"<h2 id='runtime'>How long a 12V {ah}Ah LiFePO4 battery runs common loads</h2>"
            f"<div class='prose'><p>On this site's one method a 12V {ah}Ah LiFePO4 delivers about "
            f"{wh(delivered(ah, 'dc'))} to a 12V DC load, {wh(delivered(ah, 'conv'))} through a DC converter and "
            f"{wh(delivered(ah, 'ac'))} through an inverter. Divide by your load's average watts for hours. "
            "Draws below are typical planning figures; check your own equipment's label.</p></div>"
            f"<div class='tw rt'><table><thead><tr><th>Load (typical){BAR_KEY}</th><th class='num'>Draw</th>"
            f"<th class='num'>Runtime</th><th>Powered by</th></tr></thead><tbody>{rows}</tbody></table></div>"
            "<p class='note'>CPAP nights and laptop workdays assume 8 hours each, diesel heater nights 10 hours "
            "and LED evenings 5 hours; everything else is continuous running.</p>"
            f"<div class='prose'><p><b>Worked example, {first[0].lower()}:</b> 12.8V × {ah}Ah = {wh(nameplate(ah))} nameplate; "
            f"× 0.85 usable = {wh(VOLTS * ah * USABLE)}; × {EFF[first[2]]:g} on 12V DC = {wh(d)} delivered; "
            f"÷ {first[1]}W = {hours(ah, first[1], first[2]):.1f} hours. For your own mix of loads, the "
            "<a href='/battery-runtime-calculator/'>battery runtime calculator</a> does the same arithmetic.</p>"
            f"<h3>What changes the answer, load by load</h3><ul>{tips}</ul></div>")


def capacity_faqs(ah):
    return [
        (f"How long will a 12V {ah}Ah LiFePO4 battery last?",
         f"It depends on the load: about {wh(delivered(ah, 'dc'))} reaches a 12V DC load on this site's method, "
         f"so a 20W load runs about {hours(ah, 20, 'dc'):.0f} hours and a 360W trolling motor about "
         f"{hours(ah, 360, 'dc'):.1f} hours. The runtime table on this page works eight common loads, with a lighter and a heavier case for most of them."),
    ]


def hub_section():
    """The all-loads by all-capacities table, for the calculator page."""
    head = "".join(f"<th class='num'><a href='{cap_anchor(ah)}'>12V {ah}Ah</a></th>" for ah, _, _ in CAPS)
    rows = ""
    for load in LOADS:
        label, w, path = load["scen"][0]
        cells = "".join(f"<td class='num'>{short(hours(ah, w, path), load['per'], load['unit'])}</td>"
                        for ah, _, _ in CAPS)
        rows += f"<tr><td>{label}</td><td class='num'>{w}W</td>{cells}</tr>"
    return ("<table id='runtime-table'><thead><tr><th>Load (typical, check your label)</th><th class='num'>Average draw</th>"
            f"{head}</tr></thead><tbody>{rows}</tbody></table>"
            "<p class='note'>CPAP figures are nights of 8 hours, diesel heater nights of 10 hours, LED lighting evenings "
            "of 5 hours and laptop workdays of 8 hours; every other figure is continuous running. Each capacity page "
            "shows heavier and lighter cases for every load.</p>")


def runtime_pages():
    pages = [make_hub()]
    for load in LOADS:
        for ah, cap_slug, filt in CAPS:
            if (load["key"], ah) in EXISTING:
                continue
            pages.append(make_page(load, ah, cap_slug, filt))
    return pages
