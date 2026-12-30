"""Tier 3 data products (added 2026-12-29).

Five things live here, all computed at build time:

1. COLD_SPECS: low-temperature charge cutoff, resume temperature, heater and
   discharge ratings per model, read by hand on each maker's own page on the
   date below (the SERIES_SPECS / GOLF_SPECS pattern). A field the maker
   doesn't publish is None and prints as a dash; nothing is filled in.
2. The LiFePO4 price index (12V site): weekly median and floor $/Wh by class
   and brand, from data/price_history.json. Only weeks the snapshots cover are
   printed, each with the dates it actually covers.
3. Market behaviour (same page): days open for orders, price changes and the
   whole-window sale flag, from data/market_behaviour.json, which
   market_history.py derives from the committed refresh snapshots.
4. The cross-voltage ranking (12V site): the cheapest way to buy 2.5, 5 and
   10 kWh in each voltage class, priced from the live catalog with the
   parallel cables and the makers' wiring limits.
5. One computed answer each for five 24V guides (load to battery, inverter
   size, $/Wh by size, series pair vs native, one big pack vs two).
"""
import json
import math
import re
import statistics
from datetime import timedelta
from pathlib import Path

import content_compare as C
from content_compare import D12, D24, D48, RACK, GUIDES, _Y, table, name, m

ROOT = Path(__file__).resolve().parent.parent
BEHAVIOUR_PATH = ROOT / "data" / "market_behaviour.json"


def _h(k):
    return C.H[k]


# ---------- 1. cold and BMS specs, read by hand ----------
# url (as in the catalog) -> dict(cutoff, resume, heater, cont, peak, wiring,
# src, src_url). Read on the maker's own product page, its store's product
# JSON (the same text as the page) or a manual linked from it, on
# COLD_CHECKED. Re-read on the two-week round with the other hand-read specs.
COLD_CHECKED = "December 29, 2026"
COLD_SPECS = {
    'https://www.litime.com/products/48v-100ah-8d-lithium-battery':
        {"model": "LiTime 48V 100Ah 8D", "cutoff": None, "resume": None, "heater": "None listed", "cont": "100A", "peak": "280A for 5s", "wiring": "4P", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/48v-100ah-8d-lithium-battery"},
    'https://www.litime.com/products/48v-100ah-lithium-marine-bluetooth-battery':
        {"model": "LiTime 48V 100Ah Bluetooth marine", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "600A for 1s", "wiring": "4P", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/48v-100ah-lithium-marine-bluetooth-battery"},
    'https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery':
        {"model": "LiTime 48V 100Ah Bluetooth golf cart", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "600A for 1s", "wiring": "4P", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/48v-100ah-lithium-golf-cart-bluetooth-battery"},
    'https://www.litime.com/products/litime-12v-300ah-lifepo4-lithium-battery':
        {"model": "LiTime 12V 300Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "200A", "peak": "800A for 1s", "wiring": "4P4S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/litime-12v-300ah-lifepo4-lithium-battery"},
    'https://www.litime.com/products/12v-460ah-truck-lithium-battery':
        {"model": "LiTime 12V 460Ah (truck)", "cutoff": "0°C (32°F) in the spec table, but its FAQ says no low-temp cutoff", "resume": "5°C (41°F) (spec table)", "heater": "None listed", "cont": "250A", "peak": "page states both 800A and 1000A for 1s", "wiring": "4P4S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/12v-460ah-truck-lithium-battery"},
    'https://www.litime.com/products/12v-460ah-lithium-battery':
        {"model": "LiTime 12V 460Ah (RV)", "cutoff": "0°C (32°F) in the spec table, but its FAQ says no low-temp cutoff", "resume": "5°C (41°F) (spec table)", "heater": "None listed", "cont": "250A", "peak": "page states both 800A and 1000A for 1s", "wiring": "4P4S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/12v-460ah-lithium-battery"},
    'https://www.litime.com/products/24v-230ah-truck-lithium-battery':
        {"model": "LiTime 24V 230Ah (truck)", "cutoff": None, "resume": None, "heater": "None listed", "cont": "200A", "peak": "800A for 1s", "wiring": "4P2S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/24v-230ah-truck-lithium-battery"},
    'https://www.litime.com/products/24v-230ah-lithium-battery':
        {"model": "LiTime 24V 230Ah (RV)", "cutoff": None, "resume": None, "heater": "None listed", "cont": "200A", "peak": "800A for 1s", "wiring": "4P2S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/24v-230ah-lithium-battery"},
    'https://www.litime.com/products/24v-230ah-self-heating-truck-lithium-battery':
        {"model": "LiTime LiHeat 24V 230Ah (truck)", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "Yes, watts not published", "cont": "200A", "peak": "1000A for 1s", "wiring": "4P2S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/24v-230ah-self-heating-truck-lithium-battery"},
    'https://www.litime.com/products/24v-230ah-smart-self-heating-lithium-battery':
        {"model": "LiTime LiHeat 24V 230Ah (RV)", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "Yes, watts not published", "cont": "200A", "peak": "1000A for 1s", "wiring": "page states both 4P2S and 4P4S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/24v-230ah-smart-self-heating-lithium-battery"},
    'https://www.litime.com/products/litime-smart-self-heating-lithium-battery-for-winter':
        {"model": "LiTime LiHeat self-heating (winter page)", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "Yes, watts not published", "cont": None, "peak": None, "wiring": None, "par": None, "src": "LiTime product page", "src_url": "https://www.litime.com/products/litime-smart-self-heating-lithium-battery-for-winter"},
    'https://www.litime.com/products/litime-24v-100ah-lifepo4-lithium-battery':
        {"model": "LiTime 24V 100Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "100A", "peak": "280A for 5s", "wiring": "4P2S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/litime-24v-100ah-lifepo4-lithium-battery"},
    'https://www.litime.com/products/litime-24v-100ah-lifepo4-rv-marine-battery-with-bluetooth':
        {"model": "LiTime 24V 100Ah Bluetooth", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "500A for 1s", "wiring": "4P2S", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/litime-24v-100ah-lifepo4-rv-marine-battery-with-bluetooth"},
    'https://www.litime.com/products/24v-100ah-smart-lifepo4-battery-victron-compatible':
        {"model": "LiTime 24V 100Ah ComFlex", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "500A for 1s", "wiring": "16P with communication, 4P2S without", "par": 4, "src": "LiTime product page", "src_url": "https://www.litime.com/products/24v-100ah-smart-lifepo4-battery-victron-compatible"},
    'https://www.litime.com/products/48v-100ah-lithium-home-storage-battery':
        {"model": "LiTime 48V 100Ah ComFlex rack", "cutoff": None, "resume": None, "heater": "None listed", "cont": "100A", "peak": "500A for 1s", "wiring": "up to 16 in parallel, no series", "par": 16, "src": "LiTime product page", "src_url": "https://www.litime.com/products/48v-100ah-lithium-home-storage-battery"},
    'https://www.redodopower.com/products/redodo-51-2v-100ah-lithium-solar-battery':
        {"model": "Redodo 48V 100Ah", "cutoff": "below 0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "600A, window not published", "wiring": "4P", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/redodo-51-2v-100ah-lithium-solar-battery"},
    'https://www.redodopower.com/products/12v-300ah-lithium-battery':
        {"model": "Redodo 12V 300Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "200A", "peak": None, "wiring": "4P4S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/12v-300ah-lithium-battery"},
    'https://www.redodopower.com/products/12v-400ah-lithium-battery':
        {"model": "Redodo 12V 410Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "250A", "peak": "1000A for 1s", "wiring": "4P4S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/12v-400ah-lithium-battery"},
    'https://www.redodopower.com/products/12v-100ah-lithium-battery':
        {"model": "Redodo 12V 100Ah Group 31", "cutoff": "none (spec table: low-temperature protection NO)", "resume": None, "heater": "None listed", "cont": "100A", "peak": "300A for 5s", "wiring": "4P4S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/12v-100ah-lithium-battery"},
    'https://www.redodopower.com/products/redodo-12v-100ah-lithium-marine-batteries':
        {"model": "Redodo 12V 100Ah low-temp", "cutoff": "below 0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": "300A for 5s; 1s surge stated as both 400A and 500A", "wiring": "4P4S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/redodo-12v-100ah-lithium-marine-batteries"},
    'https://www.redodopower.com/products/24v-100ah-lifepo4-battery':
        {"model": "Redodo 24V 100Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "100A", "peak": "400A for 1s", "wiring": "4P2S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/24v-100ah-lifepo4-battery"},
    'https://www.redodopower.com/products/redodo-24v-200ah-lifepo4-battery-5-12kwh-5-12kw':
        {"model": "Redodo 24V 200Ah", "cutoff": None, "resume": None, "heater": "None listed", "cont": "200A", "peak": "800A for 1s", "wiring": "4P2S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/redodo-24v-200ah-lifepo4-battery-5-12kwh-5-12kw"},
    'https://www.redodopower.com/products/redodo-24v-50ah-trolling-motor-battery-with-bluetooth':
        {"model": "Redodo 24V 50Ah Bluetooth", "cutoff": "cutoff stated, temperature not published", "resume": "5°C (41°F)", "heater": "None listed", "cont": "50A (60A for 30 min)", "peak": "250A for 1s", "wiring": "4P2S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/redodo-24v-50ah-trolling-motor-battery-with-bluetooth"},
    'https://www.redodopower.com/products/redodo-24v-100ah-group-31-bluetooth-lithium-battery':
        {"model": "Redodo 24V 100Ah Group 31 Bluetooth", "cutoff": "cutoff stated, temperature not published", "resume": "5°C (41°F)", "heater": "None listed", "cont": "100A", "peak": None, "wiring": "4P2S", "par": 4, "src": "Redodo product page", "src_url": "https://www.redodopower.com/products/redodo-24v-100ah-group-31-bluetooth-lithium-battery"},
    'https://www.sungoldpower.com/products/48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p':
        {"model": "SunGoldPower SG48100P", "cutoff": "stops -5°C (23°F) by BMS default, though the manual's charging range starts at 0°C", "resume": "0°C (32°F)", "heater": "None listed", "cont": "100A", "peak": None, "wiring": "up to 63 in parallel", "par": 63, "src": "SunGoldPower SG48100P user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf"},
    'https://www.sungoldpower.com/products/2-x-48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p':
        {"model": "SunGoldPower SG48100P (2-pack)", "cutoff": "stops -5°C (23°F) by BMS default, though the manual's charging range starts at 0°C", "resume": "0°C (32°F)", "heater": "None listed", "cont": "100A", "peak": None, "wiring": "up to 63 in parallel", "par": 63, "src": "SunGoldPower SG48100P user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf"},
    'https://www.sungoldpower.com/products/4-x-48v-100ah-server-rack-lifepo4-lithium-battery-sg48100p':
        {"model": "SunGoldPower SG48100P (4-pack)", "cutoff": "stops -5°C (23°F) by BMS default, though the manual's charging range starts at 0°C", "resume": "0°C (32°F)", "heater": "None listed", "cont": "100A", "peak": None, "wiring": "up to 63 in parallel", "par": 63, "src": "SunGoldPower SG48100P user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG48100P_48V100Ah_Lithium_Battery_User_Manual.pdf"},
    'https://www.sungoldpower.com/products/sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating':
        {"model": "SunGoldPower SGH48100T", "cutoff": "heater only below -10°C (14°F)", "resume": "charges at low current above -10°C and normally above 12°C (54°F)", "heater": "Yes, watts not published", "cont": None, "peak": "120 to 200A for 15s", "wiring": "up to 32 in parallel", "par": 32, "src": "SunGoldPower SGH48100T user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG_48100T_1_-20240730.pdf"},
    'https://www.sungoldpower.com/products/2x-sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating':
        {"model": "SunGoldPower SGH48100T (2-pack)", "cutoff": "heater only below -10°C (14°F)", "resume": "charges at low current above -10°C and normally above 12°C (54°F)", "heater": "Yes, watts not published", "cont": None, "peak": "120 to 200A for 15s", "wiring": "up to 32 in parallel", "par": 32, "src": "SunGoldPower SGH48100T user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG_48100T_1_-20240730.pdf"},
    'https://www.sungoldpower.com/products/4x-sgh48100t-sever-rack-48v-100ah-lithium-battery-self-heating':
        {"model": "SunGoldPower SGH48100T (4-pack)", "cutoff": "heater only below -10°C (14°F)", "resume": "charges at low current above -10°C and normally above 12°C (54°F)", "heater": "Yes, watts not published", "cont": None, "peak": "120 to 200A for 15s", "wiring": "up to 32 in parallel", "par": 32, "src": "SunGoldPower SGH48100T user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/SG_48100T_1_-20240730.pdf"},
    'https://www.sungoldpower.com/products/2-x-24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65':
        {"model": "SunGoldPower 24V 100Ah self-heating (2-pack)", "cutoff": None, "resume": "above 5°C (41°F)", "heater": "Yes, watts not published", "cont": None, "peak": "200A for 10s", "wiring": "parallel allowed, no count published", "par": None, "src": "SunGoldPower 12V/24V LiFePO4 user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/12V24V_LiFePO4_BatteryInstruction-20260717.pdf"},
    'https://www.sungoldpower.com/products/4-x-24v-100ah-lifepo4-deep-cycle-lithium-battery-bluetooth-self-heating-ip65':
        {"model": "SunGoldPower 24V 100Ah self-heating (4-pack)", "cutoff": None, "resume": "above 5°C (41°F)", "heater": "Yes, watts not published", "cont": None, "peak": "200A for 10s", "wiring": "parallel allowed, no count published", "par": None, "src": "SunGoldPower 12V/24V LiFePO4 user manual (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/12V24V_LiFePO4_BatteryInstruction-20260717.pdf"},
    'https://www.sungoldpower.com/products/powermax-51-2v-314ah-outdoor-energy-storage-battery-ul1973-ul9540a':
        {"model": "SunGoldPower PowerMax 314", "cutoff": None, "resume": None, "heater": "None listed", "cont": None, "peak": "220A for 3s", "wiring": "up to 16 in parallel, no series", "par": 16, "src": "SunGoldPower PowerMax 314 user manual V3.0 (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/PowerMax_314_Outdoor_20260714.pdf"},
    'https://www.sungoldpower.com/products/corex-5-pro-server-rack-48v-100ah-residential-energy-storage-battery-pack':
        {"model": "SunGoldPower CoreX 5 Pro", "cutoff": None, "resume": None, "heater": "None listed", "cont": None, "peak": None, "wiring": "up to 15 in parallel, no series", "par": 15, "src": "SunGoldPower CoreX 5 Pro user manual v1.0 (linked on the product page)", "src_url": "https://cdn.shopify.com/s/files/1/0323/4090/2025/files/CoreX_5_Pro_User_Manual.pdf"},
    'https://www.vatrerpower.com/products/vatrer-48v-100ah-wifi-bluetooth-server-rack-lithium-solar-battery':
        {"model": "Vatrer 48V 100Ah WiFi rack", "cutoff": "0°C ±4°C (32°F)", "resume": None, "heater": "None listed", "cont": "100A", "peak": None, "wiring": "up to 10 in parallel", "par": 10, "src": "Vatrer's own stores: vatrerpower.com listing text and the matching vatrerpower.ca spec table (same SKU)", "src_url": "https://vatrerpower.ca/products/vatrer-48v-100ah-server-rack-lifepo4-battery-with-wifi"},
    'https://www.vatrerpower.com/products/vatrer-48v-51-2v-100ah-wifi-heated-server-rack-lithium-solar-battery':
        {"model": "Vatrer 48V 100Ah WiFi heated rack", "cutoff": "heats instead of charging below 0°C (32°F)", "resume": "above 5°C (41°F)", "heater": "Yes, watts not published", "cont": "100A", "peak": None, "wiring": "up to 10 in parallel", "par": 10, "src": "Vatrer's own stores: vatrerpower.com listing text and the matching vatrerpower.ca spec table (same SKU)", "src_url": "https://vatrerpower.ca/products/vatrer-48v-100ah-heated-lifepo4-server-rack-battery-with-wifi"},
    'https://www.vatrerpower.com/products/vatrer-51-2v-100ah-lifepo4-lithium-solar-battery-built-in-100a-bms-max-5120w-load-power':
        {"model": "Vatrer 48V 100Ah Bluetooth rack", "cutoff": "below 0°C (32°F)", "resume": None, "heater": "None listed", "cont": "100A BMS", "peak": None, "wiring": None, "par": None, "src": "vatrerpower.com listing text (its page blocks scripted reads, so read through the store's product data)", "src_url": "https://www.vatrerpower.com/products/vatrer-51-2v-100ah-lifepo4-lithium-solar-battery-built-in-100a-bms-max-5120w-load-power"},
    'https://www.vatrerpower.com/products/vatrer-48v-100ah-self-heating-lifepo4-lithium-solar-battery':
        {"model": "Vatrer 48V 100Ah heated rack", "cutoff": "heats instead of charging below 0°C (32°F)", "resume": "above 5°C (41°F)", "heater": "Yes, watts not published", "cont": None, "peak": None, "wiring": None, "par": None, "src": "vatrerpower.com listing text (its page blocks scripted reads, so read through the store's product data)", "src_url": "https://www.vatrerpower.com/products/vatrer-48v-100ah-self-heating-lifepo4-lithium-solar-battery"},
    'https://www.eco-worthy.com/products/eco-worthy-48v-314ah-lifepo4-battery-solar-battery-backup-for-home-wall-mount':
        {"model": "Eco-Worthy PowerMega 314", "cutoff": "0°C (32°F)", "resume": "5°C (41°F)", "heater": "None listed", "cont": "150A (200A max)", "peak": None, "wiring": "up to 15 in parallel", "par": 15, "src": "Eco-Worthy product page and the PowerMega 314 manual it links", "src_url": "https://www.eco-worthy.com/products/eco-worthy-48v-314ah-lifepo4-battery-solar-battery-backup-for-home-wall-mount"},
    'https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973':
        {"model": "Eco-Worthy Cubix100 Pro V3", "cutoff": None, "resume": None, "heater": "Yes, watts not published", "cont": None, "peak": None, "wiring": None, "par": None, "src": "Eco-Worthy product listing (title)", "src_url": "https://www.eco-worthy.com/products/eco-worthy-cubix100-pro-v3-48v-100ah-self-heating-server-rack-battery-active-balancing-low-temp-charge-10-years-warranty-ul1973"},
    'https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-battery-with-battery-status-display-100a-bms-with-low-temperature-protection':
        {"model": "Eco-Worthy 12V 100Ah SOC display", "cutoff": None, "resume": None, "heater": None, "cont": "100A max. charge/discharge", "peak": None, "wiring": None, "par": None, "src": "Eco-Worthy product page (spec table)", "src_url": "https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-battery-with-battery-status-display-100a-bms-with-low-temperature-protection"},
    'https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-iron-phosphate-battery-with-bluetooth-and-low-temperature-protection':
        {"model": "Eco-Worthy 12V 100Ah Bluetooth", "cutoff": None, "resume": None, "heater": None, "cont": "100A max. charge/discharge", "peak": None, "wiring": "4S4P", "par": 4, "src": "Eco-Worthy product page (spec table; 4S4P read Dec 28 for the series-string table)", "src_url": "https://www.eco-worthy.com/products/lifepo4-12v-100ah-lithium-iron-phosphate-battery-with-bluetooth-and-low-temperature-protection"},
    'https://www.eco-worthy.com/products/eco-worthy-24v-100ah-bluetooth-lithium-battery-with-soc-led-display-built-in-bms-with-low-temperature-protection':
        {"model": "Eco-Worthy 24V 100Ah Bluetooth", "cutoff": None, "resume": None, "heater": None, "cont": "100A max. charge/discharge", "peak": None, "wiring": None, "par": None, "src": "Eco-Worthy product page (spec table)", "src_url": "https://www.eco-worthy.com/products/eco-worthy-24v-100ah-bluetooth-lithium-battery-with-soc-led-display-built-in-bms-with-low-temperature-protection"},
    'https://www.bluettipower.com/products/bluetti-b1232-lifepo-battery-12-8-v-314-ah':
        {"model": "BLUETTI B1232", "cutoff": "-1°C (30°F) cell temperature", "resume": "2°C (36°F)", "heater": "Yes, watts not published", "cont": "140A max.", "peak": "300A for 8s (page); the manual says 310A", "wiring": "4S24P", "par": 24, "src": "BLUETTI product page (B1232 specs) and the B1232 user manual it links", "src_url": "https://cdn.shopify.com/s/files/1/0536/3390/8911/files/B1232_User_Manual_EN.pdf"},
}
_FIELDS = ("cutoff", "resume", "heater", "cont", "peak")


def cold_spec(p):
    return COLD_SPECS.get(p["url"])


def cold_cell(p):
    """Table cell for the main price table: three short labelled lines."""
    s = cold_spec(p)
    if not s:
        return '<td class="sp none" data-v="">&ndash;</td>'
    dash = "&ndash;"
    cut = s.get("cutoff") or ""
    cold = ((f"stops {cut}" if cut[:1].isdigit() or cut[:1] in "-b" else cut) if cut else dash) \
        + ((f', resumes {s["resume"]}' if s["resume"][:1].isdigit() or s["resume"].startswith("above")
            else f'; {s["resume"]}') if s.get("resume") else "")
    import re
    cont, peak = s.get("cont"), s.get("peak")
    bms = "; ".join(x for x in ((f"{cont} continuous" if cont and re.fullmatch(r"\d+A", cont) else cont),
                                ((f"peak {peak}" if peak[:1].isdigit() else f"peak: {peak}") if peak else None)) if x) or dash
    return (f'<td class="sp" data-v="{_amp(s) or 0}"><span><i>Cold</i> {cold}</span>'
            f'<span><i>Heater</i> {s.get("heater") or dash}</span><span><i>BMS</i> {bms}</span></td>')


def _amp(s):
    import re
    mt = re.match(r"(\d+)\s*A", s.get("cont") or "")
    return int(mt.group(1)) if mt else None


def bms_200(p):
    s = cold_spec(p)
    return bool(s and (_amp(s) or 0) >= 200)


def cold_note(rows):
    read = [p for p in rows if cold_spec(p)]
    if not read:
        return ""
    return (f'<p class="muted">Cold and BMS figures are read by hand on each maker\'s own product page or manual, '
            f'{COLD_CHECKED}, for {len(read)} of the {len(rows)} models here, starting from the top of the table. '
            "A dash means the maker doesn't publish that figure, or we haven't read that model yet. "
            "Peak ratings are shown with the time window the maker gives; \"window not published\" means the maker gave none. "
            '<a href="https://12vlifepo4battery.com/lifepo4-price-index/#cold-sources">Sources per model</a>.</p>')


def cold_csv(p):
    s = cold_spec(p) or {}
    return [s.get(f) or "" for f in _FIELDS] + [s.get("src_url") or ""]


COLD_CSV_HEAD = ["low_temp_charge_cutoff", "charge_resume_temp", "self_heating", "continuous_discharge",
                 "peak_discharge", "cold_bms_source"]


# ---------- 2. weekly price index ----------
INDEX_CLASSES = [
    ("12V 100Ah", "12v", 95, 105),
    ("12V big block, 280 to 314Ah", "12v", 275, 320),
    ("24V, every size", "24v", 0, 1e9),
    ("48V 100Ah (not rack)", "48v", 95, 110),
    ("Server rack 100Ah", "rack", 95, 110),
]
_SNAPS = None


def _snaps():
    global _SNAPS
    if _SNAPS is None:
        _SNAPS = _h("load_snapshots")()
    return _SNAPS


def _d(ts):
    return _h("_parse_ts")(ts).date()


def _long(d):
    return f"{d:%B} {d.day}, {d.year}"


def _short(d):
    return f"{d:%b} {d.day}"


def class_members():
    """{class label: [catalog rows]} for single batteries the price record can
    follow. Hand-read rows (Vatrer, Redodo) have no recorded history."""
    out = {}
    for label, seg, lo, hi in INDEX_CLASSES:
        out[label] = [p for p in {q["url"]: q for q in C.POOLS.get(seg, [])}.values()
                      if C.is_single(p) and not p.get("checked") and lo <= C.ah(p) <= hi]
    return out


def weeks():
    """[(monday, first snapshot date, last snapshot date, n snapshots,
    {url: closing price})], oldest first. A week's price for a model is the
    last price recorded for it that week."""
    by = {}
    for s in _snaps():
        d = _d(s["ts"])
        mon = d - timedelta(days=d.weekday())
        w = by.setdefault(mon, {"first": d, "last": d, "n": 0, "prices": {}})
        w["last"] = d
        w["n"] += 1
        w["prices"].update(s["prices"])
    return [(k, v["first"], v["last"], v["n"], v["prices"]) for k, v in sorted(by.items())]


def _stat(rows, prices):
    vals = [prices[p["url"]] / p["wh"] for p in rows if prices.get(p["url"])]
    if not vals:
        return None
    return statistics.median(vals), min(vals), len(vals)


def _periods():
    w = weeks()
    if not w:
        return []
    picks = [("This week", w[-1])]
    if len(w) >= 5:
        picks.append(("4 weeks earlier", w[-5]))
    if w[0] is not w[-1] and all(w[0] is not x for _, x in picks):
        picks.append(("First recorded week", w[0]))
    return picks


def _plabel(lab, wk):
    _, a, b, n, _ = wk
    span = _short(a) if a == b else f"{_short(a)} to {_short(b)}"
    return f"{lab}<br><small>{span}, {n} snapshot{'' if n == 1 else 's'}</small>"


def _scell(st):
    if not st:
        return "Not recorded"
    med, lo, n = st
    return f'<span class="pricedata">${med:.3f} median<br>${lo:.3f} floor</span><br><small>{n} models</small>'


def _chg(a, b):
    if not a or not b:
        return "&ndash;"
    pct = (a[0] - b[0]) / b[0] * 100
    return "No change" if abs(pct) < 0.5 else f'{"Down" if pct < 0 else "Up"} {abs(pct):.1f}%'


def index_table():
    per = _periods()
    if not per:
        return "<p>No price snapshots are on record yet, so there is no index to show.</p>"
    mem = class_members()
    head = ["Class"] + [_plabel(lab, wk) for lab, wk in per] + (["Median, this week vs 4 weeks earlier"] if len(per) > 1 and per[1][0].startswith("4") else [])
    body = []
    for label, *_ in INDEX_CLASSES:
        rows = mem[label]
        if not rows:
            continue
        sts = [_stat(rows, wk[4]) for _, wk in per]
        r = [f"<b>{label}</b>"] + [_scell(s) for s in sts]
        if len(head) > len(per) + 1:
            r.append(_chg(sts[0], sts[1]))
        body.append(r)
    return table(head, body, tuple(range(1, len(head))))


def brand_table():
    per = _periods()
    if not per:
        return ""
    body = []
    for label, rows in class_members().items():
        brands = {}
        for p in rows:
            brands.setdefault(p["brand"], []).append(p)
        for b, br in sorted(brands.items()):
            if len(br) < 3:
                continue
            sts = [_stat(br, wk[4]) for _, wk in per]
            body.append([f"<b>{b}</b>, {label}"] + [_scell(s) for s in sts])
    if not body:
        return "<p>No brand has three or more models in one class yet, so there is no brand index.</p>"
    head = ["Brand and class"] + [_plabel(lab, wk) for lab, wk in per]
    return table(head, body, tuple(range(1, len(head))))


def weekly_series():
    w = weeks()
    mem = class_members()
    labels = [l for l, *_ in INDEX_CLASSES if mem[l]]
    body = []
    for mon, a, b, n, prices in reversed(w):
        r = [f"{_short(a)} to {_short(b)}" if a != b else _short(a)]
        for l in labels:
            st = _stat(mem[l], prices)
            r.append(f'<span class="pricedata">${st[0]:.3f} / ${st[1]:.3f}</span>' if st else "&ndash;")
        body.append(r)
    return ("<p>Median / floor $/Wh, week by week, newest first. Each week shows the days it actually has snapshots for.</p>"
            + table(["Week"] + labels, body, tuple(range(1, len(labels) + 1))))


# The chart's styles travel with it: only this page draws it.
IX_CSS = '.ixc{margin:20px 0 26px}.ixc figcaption{font-size:14.5px;line-height:1.5;color:var(--ink2);max-width:76ch;margin-bottom:18px}.ixc figcaption b{color:var(--ink)}.key{white-space:nowrap}.key i{display:inline-block;width:20px;height:0;vertical-align:middle;margin:0 5px 0 2px;border-top:2.5px solid var(--accs)}.key .kfl{border-top:2px dashed var(--mut)}.ixg{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:26px 40px}.ixp{display:grid;grid-row:span 3;grid-template-rows:subgrid;row-gap:0}.ixc p.ixh{margin:0 0 10px;font-size:14.5px;line-height:1.35;align-self:end}.ixh b{display:block}.ixh span{color:var(--mut);font-size:13.5px}.ixp .plot{position:relative;height:104px;margin-right:46px;border-bottom:1.5px solid var(--ink)}.ixp svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.ixp .md{fill:none;stroke:var(--accs);stroke-width:2.5;stroke-linejoin:round;vector-effect:non-scaling-stroke}.ixp .fl{fill:none;stroke:var(--mut);stroke-width:1.5;stroke-dasharray:4 3;vector-effect:non-scaling-stroke}.ixp .hit rect{fill:transparent}.ixp .hit rect:hover{fill:var(--accs);fill-opacity:.08}.ixp .g{position:absolute;left:0;right:0;border-top:1px solid var(--line2)}.ixp .y{position:absolute;left:100%;padding-left:8px;font-size:12.5px;color:var(--mut);transform:translateY(-50%);font-variant-numeric:tabular-nums}.ixp .end{position:absolute;width:10px;height:10px;margin:-5px;border-radius:50%;background:var(--accs);box-shadow:0 0 0 2px var(--surf)}.ixc p.x{display:flex;justify-content:space-between;margin:4px 46px 0 0;font-size:12.5px;color:var(--mut)}@media(max-width:760px){.ixg{grid-template-columns:1fr 1fr;gap:22px 20px}.ixp .plot,.ixc p.x{margin-right:40px}}'


def weekly_chart():
    """The weekly table drawn as small multiples: one panel per class on one
    shared $/Wh scale, median solid and floor dashed. Built from the same
    weeks() and _stat() as weekly_series(), inline SVG, no script. Inside a
    <figure>, so content_hash leaves it out like every other chart."""
    w = weeks()
    mem = class_members()
    labels = [l for l, *_ in INDEX_CLASSES if mem[l]]
    if len(w) < 2 or not labels:
        return ""
    series = {l: [_stat(mem[l], wk[4]) for wk in w] for l in labels}
    vals = [v for sts in series.values() for st in sts if st for v in st[:2]]
    lo, hi = math.floor(min(vals) * 20) / 20, math.ceil(max(vals) * 20) / 20
    if hi - lo < .1:
        hi = lo + .1
    n = len(w)
    step = .1 if hi - lo >= .2 else .05
    ticks = [round(t * step, 2) for t in range(math.ceil(lo / step - 1e-9), math.floor(hi / step + 1e-9) + 1)]

    def xy(i, v):
        return i / (n - 1) * 100, (hi - v) / (hi - lo) * 100

    def line(sts, k):
        return " ".join("%.2f,%.2f" % xy(i, st[k]) for i, st in enumerate(sts) if st)

    def span(wk):
        return f"{_short(wk[1])} to {_short(wk[2])}" if wk[1] != wk[2] else _short(wk[1])
    panels = []
    for l in labels:
        sts = series[l]
        last = next((i, st) for i, st in reversed(list(enumerate(sts))) if st)
        ex, ey = xy(last[0], last[1][0])
        hits = "".join(
            f'<rect x="{max(0, (i - .5) / (n - 1) * 100):.2f}" y="0" width="{100 / (n - 1):.2f}" height="100">'
            f'<title>{span(wk)}: median ${st[0]:.3f}/Wh, floor ${st[1]:.3f}/Wh, {st[2]} models</title></rect>'
            for i, (wk, st) in enumerate(zip(w, sts)) if st)
        grid = "".join(f'<i class="g" style="top:{(hi - t) / (hi - lo) * 100:.1f}%"></i>'
                       f'<span class="y" style="top:{(hi - t) / (hi - lo) * 100:.1f}%">${t:.2f}</span>' for t in ticks)
        panels.append(
            f'<div class="ixp"><p class="ixh"><b>{l}</b><span>${last[1][0]:.3f} median, ${last[1][1]:.3f} floor</span></p>'
            f'<div class="plot">{grid}<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">'
            f'<polyline class="fl" points="{line(sts, 1)}"/><polyline class="md" points="{line(sts, 0)}"/>'
            f'<g class="hit">{hits}</g></svg><i class="end" style="left:{ex:.2f}%;top:{ey:.2f}%"></i></div>'
            f'<p class="x"><span>{_short(w[0][1])}</span><span>{_short(w[-1][2])}</span></p></div>')
    return (f'<figure class="ixc pricedata"><style>{IX_CSS}</style><figcaption><b>Weekly median $/Wh by class, {n} recorded weeks.</b> '
            'All five panels share one scale, so a higher line is a dearer class. '
            '<span class="key"><i class="kmd"></i>median</span> <span class="key"><i class="kfl"></i>floor (the cheapest battery)</span>. '
            'Every figure is in the table below.</figcaption>'
            f'<div class="ixg">{"".join(panels)}</div></figure>')


def index_lede():
    per = _periods()
    mem = class_members()
    if not per:
        return "This page will show a weekly LiFePO4 price index once the tracker has recorded prices."
    st = _stat(mem["12V 100Ah"], per[0][1][4])
    s = _snaps()
    a, z = _d(s[0]["ts"]), _d(s[-1]["ts"])
    lead = (f"This week the median 12V 100Ah LiFePO4 battery costs <b>${st[0]:.3f} per watt-hour</b> at the makers' own stores, "
            f"and the cheapest costs ${st[1]:.3f}/Wh. " if st else "")
    return (lead + f"The index covers {sum(len(v) for v in mem.values())} batteries in five classes, from {len(s)} price snapshots "
            f"recorded between {_long(a)} and {_long(z)}. Our price record keeps 365 days, so that is all the history there is; "
            "nothing earlier is estimated.")


def method_note():
    s = _snaps()
    mem = class_members()
    a, z = (_d(s[0]["ts"]), _d(s[-1]["ts"])) if s else (None, None)
    n = sum(len(v) for v in mem.values())
    stores = sorted({p["brand"] for v in mem.values() for p in v})
    return ("<ul>"
            f"<li><b>Pool:</b> {n} batteries from {', '.join(stores)}, priced from each maker's own store feed. "
            "One battery per listing: multi-packs, kits and inverter bundles are left out. Vatrer and Redodo prices are read by hand "
            "and have no automatic record, so they are not in the index (they are in the live tables).</li>"
            f"<li><b>Snapshots:</b> {len(s)} price snapshots, {_long(a)} to {_long(z)}. The refresh runs up to eight times a day; "
            "GitHub skips some runs, which is why weeks show their own snapshot counts.</li>"
            "<li><b>Weekly price:</b> each model's last recorded price that week. Median and floor are taken over the models priced that week, "
            "so the model count is printed with every figure.</li>"
            "<li><b>Stock:</b> the price record stores prices only, so the index uses the listed price whether or not the battery was open for orders that day.</li>"
            "<li><b>Classes</b> use the capacity the maker lists. A store page that lists a 12V and a 24V battery under one address is left out, "
            "because its recorded price can belong to either.</li>"
            "<li><b>History limit:</b> the price record keeps 365 days and drops older snapshots, so the first recorded week moves forward as time passes. "
            "The weekly table shows exactly the weeks on record today.</li>"
            "<li><b>Use:</b> free to use with attribution to 12vlifepo4battery.com, with a link and the date.</li></ul>")


# ---------- 3. market behaviour from the committed snapshots ----------
def _behaviour():
    try:
        return json.loads(BEHAVIOUR_PATH.read_text())
    except (OSError, ValueError):
        return None


def _times(n):
    return {0: "never", 1: "once", 2: "twice"}.get(n, f"{n} times")


def _days(x):
    return "under 1" if 0 < x < 0.5 else f"{x:.0f}"


def behaviour_rows():
    b = _behaviour()
    if not b:
        return None, []
    out = []
    for label, rows in class_members().items():
        for p in rows:
            mb = b["models"].get(p["url"])
            if mb:
                out.append((label, p, mb))
    return b, out


def _perpetual(mb):
    return mb["in_every_snapshot"] and mb["compare_at_every_snapshot"] and mb["price_changes"] == 0


def behaviour_window():
    b = _behaviour()
    if not b:
        return ""
    w = b["window"]
    a, z = _d(w["first"]), _d(w["last"])
    days = (_h("_parse_ts")(w["last"]) - _h("_parse_ts")(w["first"])).total_seconds() / 86400
    return a, z, days, w["snapshots"], _d(b["computed_at"])


def behaviour_intro():
    b, rows = behaviour_rows()
    if not b or not rows:
        return ("<p>The stock and sale summary isn't available in this build, so this section shows nothing rather than a guess.</p>")
    a, z, days, n, comp = behaviour_window()
    perp = [r for r in rows if _perpetual(r[2])]
    full = [r for r in rows if r[2]["in_every_snapshot"]]
    oos = [r for r in rows if r[2]["days_unavailable"] > 0]
    chg = [r[2]["price_changes"] for r in rows]
    return (f"<p>Window: <b>{_long(a)} to {_long(z)}</b>, {days:.0f} days and {n} snapshots, read from the full catalog file every "
            f"refresh commits to this site's public repository. Figures computed {_long(comp)}; this section is recomputed by hand, "
            "not on every refresh, so it can trail the live tables by up to two weeks.</p>"
            f"<p>Of the {len(rows)} batteries in the index classes, {len(oos)} spent some of the window not open for orders, "
            f"the median battery changed price {_times(round(statistics.median(chg)))}, and <b>{len(perp)} of the {len(full)} tracked the whole window "
            "showed a struck-through \"was\" price on every snapshot while the price you pay never moved</b>. "
            f"For those, the \"sale\" is simply the price. {days:.0f} days is short, so read the flag as \"the whole time we have watched\", not forever.</p>")


def behaviour_brands():
    b, rows = behaviour_rows()
    if not rows:
        return ""
    by = {}
    for label, p, mb in rows:
        by.setdefault(p["brand"], []).append(mb)
    body = []
    for br, ms in sorted(by.items(), key=lambda kv: -len(kv[1])):
        full = [x for x in ms if x["in_every_snapshot"]]
        perp = sum(1 for x in ms if _perpetual(x))
        body.append([f"<b>{br}</b>", str(len(ms)), str(sum(1 for x in ms if x["days_unavailable"] > 0)),
                     f'{statistics.median(x["price_changes"] for x in ms):.0f}',
                     f"{perp} of {len(full)}" if full else "&ndash;"])
    return table(["Brand", "Batteries", "Not open for orders at some point", "Median price changes",
                  "Whole-window \"sale\", price never moved"], body, (1, 2, 3, 4))


def behaviour_models():
    b, rows = behaviour_rows()
    if not rows:
        return ""
    body = []
    for label, p, mb in sorted(rows, key=lambda r: ([l for l, *_ in INDEX_CLASSES].index(r[0]), r[1]["brand"], _h("ppw")(r[1]))):
        tracked = mb["days_available"] + mb["days_unavailable"]
        if _perpetual(mb):
            flag = "Yes" if mb["days_available"] > 0 else "Yes, though never open for orders in the window"
        elif not mb["in_every_snapshot"]:
            flag = "Not tracked the whole window"
        elif mb["compare_at_every_snapshot"]:
            flag = f'No: "was" price every time, but the price moved {_times(mb["price_changes"])}'
        else:
            flag = "No"
        rng = (m(mb["price_min"]) if mb["price_min"] == mb["price_max"] else f'{m(mb["price_min"])} to {m(mb["price_max"])}')
        body.append([f"{name(p)}<br><small>{label}</small>", _days(tracked), _days(mb["days_available"]),
                     _days(mb["days_unavailable"]), str(mb["price_changes"]), f'<span class="pricedata">{rng}</span>', flag])
    return ('<div class="tw">' + table(["Battery", "Days tracked", "Days open for orders", "Days not open for orders",
                                        "Price changes", "Price range in the window", "Whole-window \"sale\""], body, (1, 2, 3, 4, 5))
            + "</div><p class='note'>\"Open for orders\" is the maker's own availability flag. Some stores keep it on during a backorder, "
              "so it is not a promise the battery ships today. A battery shows fewer days tracked when it joined the catalog during the window "
              "or a refresh couldn't read it.</p>")


# ---------- 4. cheapest way to buy X kWh, by voltage class ----------
TARGETS_KWH = (2.5, 5, 10)
ROUTES = [("12V batteries in parallel", "12v", 12.8), ("24V batteries in parallel", "24v", 25.6),
          ("Native 48V batteries", "48v", 51.2), ("Server rack batteries", "rack", 51.2)]
# Brand-level parallel limits from the Dec 28 mixing matrix (each maker's own
# manual or wiring guide). A per-model figure in COLD_SPECS["wiring"] wins.
BRAND_PARALLEL = {"Redodo": (4, "Redodo's wiring guide: up to 4P4S")}
PARALLEL_LOAD_W = 3000


def _par_limit(p):
    s = cold_spec(p) or {}
    if s.get("par"):
        return s["par"], f'maker: {s["wiring"]}'
    if p["brand"] in BRAND_PARALLEL:
        return BRAND_PARALLEL[p["brand"]]
    return None, "no published parallel limit on record"


def _cable():
    return C.SERIES_PARTS["cables"]


def best_route(seg, target_wh):
    """Cheapest (total, n, battery, cables, limit note) for at least target_wh
    in one class, open for orders, single batteries, the same model repeated."""
    best = None
    cab = _cable()[1]
    for p in C.rows(seg):
        n = math.ceil(target_wh / p["wh"] - 1e-9)
        lim, note = _par_limit(p)
        if lim and n > lim:
            continue
        cables = (n - 1) * cab if seg != "rack" else 0
        total = n * p["price"] + cables
        key = (total, -p["wh"] * n)
        if best is None or key < best[0]:
            best = (key, total, n, p, cables, lim, note)
    return best[1:] if best else None


def _lc(label):
    return label[0].lower() + label[1:]


def _bms_line(p, n, amps):
    s = cold_spec(p) or {}
    a = _amp(s)
    if not a:
        return "BMS rating not on record", False
    if n * a < amps:
        return f"<b>{n * a}A BMS in all: below this load</b>", True
    return f"{n * a}A BMS in all ({a}A each)", False


def kwh_table(kwh):
    target = kwh * 1000
    body, tot, low = [], {}, set()
    for label, seg, v in ROUTES:
        r = best_route(seg, target)
        if not r:
            body.append([f"<b>{label}</b>", "None open for orders today", "", "", "", "", "", ""])
            continue
        total, n, p, cables, lim, note = r
        tot[label] = (total, n * p["wh"])
        if seg == "rack" and n > 1:
            extra = "Not priced"
        else:
            extra = f'<span class="pricedata">{m(cables)}</span>' if cables else "None needed"
        if n == 1:
            wiring = "One battery"
        elif lim:
            wiring = f"{n} in parallel, within the {lim}P limit ({note})"
        else:
            wiring = f"{n} in parallel; {note}"
        bl, under = _bms_line(p, n, PARALLEL_LOAD_W / v)
        if under:
            low.add(label)
        body.append([f"<b>{label}</b>", f"{name(p)}" + (f" &times; {n}" if n > 1 else ""),
                     f'{n * p["wh"] / 1000:.2f} kWh', f'<span class="pricedata">{m(n * p["price"])}</span>', extra,
                     f'<span class="pricedata"><b>{m(total)}</b><br>${total / (n * p["wh"]):.3f}/Wh</span>',
                     f"{PARALLEL_LOAD_W / v:.0f}A", f"<small>{bl}. {wiring}</small>"])
    if not tot:
        return ""
    win = min(tot.items(), key=lambda kv: kv[1][0])
    win_row = next(k for k, r in enumerate(body) if r[0] == f"<b>{win[0]}</b>")
    return (table(["Route", "Cheapest way in", "Energy you get", "Batteries", "Parallel cables", "Total",
                   f"Current at {PARALLEL_LOAD_W:,}W", "BMS and wiring (maker's figures)"], body, (2, 3, 4, 5, 6), win=win_row)
            + f'<p><b>Cheapest route to {kwh:g} kWh today:</b> {_lc(win[0])}, '
              f'<span class="pricedata">{m(win[1][0])} for {win[1][1] / 1000:.2f} kWh</span>.'
            + (f" Its BMS is rated below a {PARALLEL_LOAD_W:,}W load, so it suits smaller loads or a second battery."
               if win[0] in low else "") + "</p>")


def kwh_lede():
    parts = []
    for kwh in TARGETS_KWH:
        rs = [(label, best_route(seg, kwh * 1000)) for label, seg, _ in ROUTES]
        rs = [(l, r) for l, r in rs if r]
        if rs:
            l, r = min(rs, key=lambda x: x[1][0])
            parts.append(f'{kwh:g} kWh: {_lc(l)}, <span class="pricedata">{m(r[0])}</span>')
    return ("The cheapest way to buy a given amount of LiFePO4 storage, at any voltage, priced from the makers' own stores today. "
            + ("Today's cheapest route by size: " + "; ".join(parts) + ". " if parts else "")
            + "Pick the voltage your inverter or system needs first; the table shows what that choice costs.")


def kwh_method():
    c = _cable()
    return (f"<p class='note'>Batteries and prices: the live catalog, makers' stores only, open for orders, one battery per listing, "
            "the same model repeated (makers say not to mix models in a bank). Redodo and Vatrer prices are read by hand on their own stores; "
            "the date is in each site's main table. Each route takes the cheapest total that reaches at least the target, "
            "so a route can overshoot it when one bigger battery is cheaper than two small ones. "
            f"Parallel cables: one <a href=\"{c[3]}\" rel=\"nofollow noopener\">{c[0]}</a> (${c[1]:.2f}, LiTime's store, read {C.SERIES_CHECKED}) "
            "per battery added (rack units are linked with the maker's own cables, which may ship in the box, so they are not priced). That is a short jumper pair; a bank of three or more is better built on busbars, which cost more and aren't priced here. "
            "Parallel limits: the maker's own product page where we read it this week, or the brand rule in our "
            "<a href=\"https://12vlifepo4battery.com/add-different-capacity-lifepo4-battery/\">mixing matrix</a>. "
            f"Current at {PARALLEL_LOAD_W:,}W is the load divided by the nominal voltage (12.8V, 25.6V, 51.2V), before inverter losses. "
            "Inverter, fuses, main cables and a shunt are left out of every row, because every route needs them.</p>")


KWH_SECTIONS = [
    (f"{k:g} kWh: the cheapest route in each class", [lambda k=k: kwh_table(k)]) for k in TARGETS_KWH
] + [
    ("How the table is priced", [kwh_method]),
    ("What the cheapest route leaves out", [
        "<p><b>Current.</b> The same 3,000W load pulls about four times the current from a 12V bank as from a 48V one. "
        "That is why big 12V banks need heavy cable, big fuses and busbars, and why most homes and large solar systems run at 48V even when 12V energy looks cheaper.</p>",
        "<p><b>Parallel is not series.</b> Batteries in parallel share the load, so two 100A batteries can carry close to 200A between them "
        "(never a perfectly even split). Batteries in series don't add up that way: a string is limited to one battery's rating. That is the trap in building 48V from four 12V batteries, "
        "priced out on our sister site's <a href=\"https://48vlifepo4battery.com/golf-cart-lithium-battery-calculator/\">golf cart true-cost table</a>.</p>",
        "<p><b>Matching.</b> Buy all the batteries for a bank at once, from one maker, in one model. "
        "Most makers set a limit on how far apart in age they may be; the limits are in the "
        "<a href=\"https://12vlifepo4battery.com/add-different-capacity-lifepo4-battery/\">mixing matrix</a>.</p>",
    ]),
]


GUIDES[D12] += [
    {
        "slug": "lifepo4-price-index",
        "updated": "2026-12-29",
        "title": f"LiFePO4 Battery Price Index ({_Y}): Weekly $/Wh by Class and Brand",
        "desc": "A weekly retail LiFePO4 price index: median and floor $/Wh for 12V 100Ah, 12V 280-314Ah, 24V, 48V and server rack batteries, from maker-store price snapshots. Plus stock and sale behaviour per model.",
        "h1": "LiFePO4 Battery Price Index",
        "blurb": "Weekly median and floor $/Wh by battery class and brand, from recorded maker-store prices, plus which sales never end.",
        "lede": index_lede,
        "sections": [
            ("The index this week", [
                "<p>Median and floor (lowest) price per watt-hour in each class, this week against four weeks earlier and the first week on record. "
                "Every figure is a recorded maker-store price; a period with no snapshots is not shown.</p>", index_table]),
            ("By brand", ["<p>Brands with three or more batteries in a class.</p>", brand_table]),
            ("Every recorded week", [weekly_chart, weekly_series]),
            ("Market behaviour: stock and sales", [behaviour_intro, behaviour_brands]),
            ("Stock and sales, battery by battery", [behaviour_models]),
            ("Method", [method_note,
                        "<p>The full current table for each class is a CSV download on each site's homepage: "
                        "<a href=\"/prices.csv\">12V</a>, <a href=\"https://24vlifepo4battery.com/prices.csv\">24V</a>, "
                        "<a href=\"https://48vlifepo4battery.com/prices.csv\">48V</a> and "
                        "<a href=\"https://serverrackbatteries.com/prices.csv\">server rack</a>. Free to use with attribution.</p>",
                        "<p>The index tracks sticker $/Wh. The same prices weighed against each maker's warranty length and rated cycles are in "
                        "<a href=\"/lifepo4-battery-warranty/#warranty-adjusted\">warranty-adjusted value</a>: $/Wh per warranty year and "
                        "cost per rated lifetime kWh, for 12V, 24V, 48V and server rack batteries.</p>",
                        lambda: cold_sources()]),
        ],
        "faqs": [
            ("How much does LiFePO4 cost per kWh right now?",
             lambda: (lambda st: f"At the makers' own stores this week, the median 12V 100Ah battery is ${st[0] * 1000:,.0f} per kWh and the cheapest is ${st[1] * 1000:,.0f} per kWh. "
                      "The index on this page has the other classes." if st else "See the index table on this page.")(
                 _stat(class_members()["12V 100Ah"], _periods()[0][1][4]) if _periods() else None)),
            ("Are LiFePO4 battery sales real?",
             "Some are and some aren't. The market behaviour section lists every battery that showed a struck-through price on every snapshot we recorded while its actual price never changed. For those, the sale price is the normal price."),
            ("Can I use this data?",
             "Yes. The index and the CSV downloads are free to use with attribution to the site, a link and the date."),
        ],
        "related": ["cheapest-way-to-buy-kwh", "cheapest-12v-lifepo4-battery", "12v-100ah-lifepo4-battery"],
    },
    {
        "slug": "cheapest-way-to-buy-kwh",
        "updated": "2026-12-29",
        "title": f"Cheapest Way to Buy 5 kWh of LiFePO4: 12V vs 24V vs 48V vs Rack ({_Y})",
        "desc": "The cheapest way to buy 2.5, 5 or 10 kWh of LiFePO4 storage at 12V, 24V, 48V or in server rack batteries, priced live with parallel cables and the makers' wiring limits.",
        "h1": "The Cheapest Way to Buy 2.5, 5 or 10 kWh of LiFePO4",
        "blurb": "Every voltage class priced side by side for the same energy, with cables and wiring limits counted.",
        "lede": kwh_lede,
        "sections": KWH_SECTIONS,
        "faqs": [
            ("Is it cheaper to buy 12V or 48V LiFePO4 for the same kWh?",
             "Often 12V on sticker price, because big 12V batteries sell at the lowest $/Wh in the market. The tables on this page add the parallel cables and show the current each route has to carry, which is what usually decides it."),
            ("How many 12V batteries can I put in parallel?",
             "It depends on the maker. Several allow four (4P); some publish no limit at all. The table only builds a bank within a limit the maker states, and says so when no limit is on record."),
        ],
        "related": ["lifepo4-price-index", "12v-lifepo4-series-parallel-guide", "add-different-capacity-lifepo4-battery"],
    },
]


# ---------- 5. 24V guides: an answer of their own (Dec 29, 2026) ----------
# Google crawled these five 24V guides and left them out. Their copy dated from
# early December and their only live data was the ranked list their neighbours
# also show. These blocks answer each page's own question from the live catalog
# and the ratings in COLD_SPECS. A battery with no rating on record is never
# matched to a load.
LOW_24 = 22  # volts when nearly empty: an inverter pulls the most current then
INV_EFF = 0.85  # inverter loss, the same 15% as the other guides
JOBS_24 = [("70 lb trolling motor, flat out", 42), ("80 lb trolling motor, flat out", 56)] + [
    (f"{w:,}W inverter at full output", w / INV_EFF / LOW_24) for w in (1000, 2000, 3000)]


def _spec_amps(p):
    return _amp(cold_spec(p) or {}) or 0


def _span(x):
    return f'<span class="pricedata">{x}</span>'


RATED_NOTE = (f"Ratings were read on the makers' own pages on {COLD_CHECKED}. Batteries whose rating we haven't read are left out, "
              "and so are kits, multi-packs and anything out of stock. We haven't tested these.")


@C.priced
def jobs_24():
    """The cheapest single battery whose stated rating covers each load."""
    body = []
    for job, amps in JOBS_24:
        fit = [p for p in C.rows("24v") if _spec_amps(p) >= amps]
        a = C._low(fit)
        if a:
            body.append([f"<b>{job}</b>", f"{math.ceil(amps - 1e-9)}A", C.cell(a), cold_spec(a)["cont"], C._hrs(C.tm_hours(C.ah(a), amps))])
    if not body:
        return ""
    return ("<p>Each row is the cheapest single battery whose maker states a rating that covers the load. The hours are at that current, using 85% of the battery. For an inverter they are on the low side, because its current is lower while the battery is fuller.</p>"
            + table(["Load", "It draws", "Cheapest that can carry it", "Maker's rating", "Runs for"], body, (1, 4))
            + f"<p class='muted'>Motor draws are Minn Kota's maximums. Inverter draws are for a nearly empty battery, at {LOW_24}V, and allow 15% for the "
            f"inverter's own losses. Leave room on top for start-up surges. {RATED_NOTE}</p>")


@C.priced
def inverter_24():
    """Every rated 24V battery in stock, turned into an inverter size."""
    seen, body = set(), []
    for p in sorted(C.rows("24v"), key=lambda p: (_spec_amps(p), p["price"], p["title"])):
        a, peak = _spec_amps(p), (cold_spec(p) or {}).get("peak")
        k = (p["brand"], C._size(p), a, peak)
        if not a or k in seen:  # same maker, size and ratings: the cheaper one is already in
            continue
        seen.add(k)
        out = a * LOW_24 * INV_EFF // 100 * 100
        body.append([C.cell(p), cold_spec(p)["cont"], f"{a * LOW_24:,.0f}W", f"About {out:,.0f}W",
                     peak or "Not published", C._hrs(p["wh"] * .85 * INV_EFF / out)])
    if not body:
        return ""
    return (f"<p>The same rule applied to the 24V batteries you can order today, for a battery that is nearly empty, at {LOW_24}V. For start-up surges, compare the peak current with what your load pulls as it starts: "
            "a peak that lasts one second won't start a pump that needs three.</p>"
            + table(["Battery", "Maker's rating", f"Supplies at {LOW_24}V", f"Inverter it runs at full output, at {LOW_24}V", "Peak current", "Hours at that output"], body, (2, 3, 5))
            + f"<p class='muted'>Hours use 85% of the battery's energy and lose 15% of that in the inverter. Below {LOW_24}V a battery supplies less than the table shows. Where a maker has several listings with the same size and ratings, only the cheapest is shown. {RATED_NOTE}</p>")


def _for_3000w():
    amps = math.ceil(3000 / INV_EFF / LOW_24)
    need = (f"One that can deliver at least {amps}A continuous. That's the draw at full output with the battery nearly empty, at {LOW_24}V, "
            "once you allow 15% for the inverter's losses. ")
    rated = [p for p in C.rows("24v") if _spec_amps(p)]
    p = C._low([p for p in rated if _spec_amps(p) >= amps])
    pair = C._low([p for p in rated if 2 * _spec_amps(p) >= amps > _spec_amps(p) and ((cold_spec(p) or {}).get("par") or 0) >= 2])
    said = lambda q: f"{_h('esc')(C.label(q))}{C.later(q)}, rated {cold_spec(q)['cont']}"
    if p:
        need += f"The cheapest single battery you can order with a high enough rating on record is the {said(p)}, at {m(p['price'])}. "
    if pair:
        need += f"Two of the {said(pair)}, wired in parallel as its maker allows, also cover it, at {m(2 * pair['price'])} for both. "
    return need + ("" if p or pair else "No battery you can order today, or matching pair, has a high enough rating on record. ") + "Check the start-up surge too."


@C.priced
def ppw_by_size():
    """The cheapest and dearest watt-hour at each size, on one battery each."""
    ps = C.rows("24v")
    if len({C._size(p) for p in ps}) < 2:
        return ""
    best, body = ps[0], []
    pct = lambda a, b: round((_h("ppw")(a) / _h("ppw")(b) - 1) * 100)
    for size in sorted({C._size(p) for p in ps}):
        r = [p for p in ps if C._size(p) == size]
        over = pct(r[0], best)
        body.append([f"<b>{size}Ah</b>", f'{r[0]["wh"]:,.0f}Wh', C.cell(r[0]), _span(f"{over}% more" if over else "The lowest"),
                     "Only one to order" if len(r) == 1 else C.cell(r[-1]) if pct(r[-1], r[0]) else "All about the same"])
    small = C._low(ps)
    note = ""
    if small["url"] != best["url"] and pct(small, best) > 0:
        note = (f"<p><b>What the table says today.</b> The lowest sticker is the {name(small)} at {_span(m(small['price']))}, but its energy costs "
                f"{_span(f'{pct(small, best)}% more')} per watt-hour than the {name(best)} at {_span(m(best['price']))}. "
                "It's still the right buy if the small one covers your day, because you pay the sticker, not the ratio.</p>")
    return ("<p>One battery each, and you can order them today. The fourth column compares each size with the cheapest watt-hour in the table.</p>"
            + table(["Size", "Stores", "Cheapest energy at this size", "Against the lowest $/Wh", "Dearest at this size"], body, (1, 3)) + note)


@C.priced
def one_or_two_24():
    """One 200Ah or 230Ah pack against two 100Ah packs in parallel."""
    ps, opts = C.rows("24v"), []
    for lab, lo, hi in (("One 200Ah", 195, 205), ("One 230Ah", 220, 240)):
        p = C._low([p for p in ps if lo <= C._size(p) <= hi and _spec_amps(p)])
        if p:
            opts.append((lab, p, 1))
    p = C._low([p for p in ps if 95 <= C._size(p) <= 105 and _spec_amps(p) and ((cold_spec(p) or {}).get("par") or 0) >= 2])
    if not p or not opts:
        return ""
    opts.append(("Two 100Ah in parallel", p, 2))
    tot = [n * p["price"] for _, p, n in opts]
    per = [t / (n * p["wh"]) for t, (_, p, n) in zip(tot, opts)]
    win = per.index(min(per))
    body = [[f"<b>{lab}</b>", name(p) + (" &times; 2" if n == 2 else ""), _span(f"<b>{m(t)}</b>"),
             f'{n * p["wh"]:,.0f}Wh', _span(f"${w:.3f}"), f"{n * _spec_amps(p)}A" + (" between them. Wiring sized separately for the load" if n == 2 else "")]
            for (lab, p, n), t, w in zip(opts, tot, per)]
    return (table(["Option", "Cheapest to order today", "Batteries cost", "Stores", "$/Wh", "Most current"], body, (2, 3, 4), win=win)
            + f"<p><b>What the table says today.</b> {opts[win][0]} has the lowest battery price per watt-hour of these, at "
            f"{_span(m(tot[win]))} for {opts[win][2] * opts[win][1]['wh']:,.0f}Wh.</p>"
            f"<p class='muted'>Prices are for the batteries only. The pair also needs parallel cables, bought to suit the load: LiTime rates each of its "
            f"<a href=\"{C.SERIES_PARTS['cables'][3]}\" rel=\"nofollow noopener\">4AWG cables</a> for 125A, so one set can't carry 200A. "
            f"The pair is only priced when the maker allows parallel wiring. {RATED_NOTE}</p>")


def _pair_24():
    """(native 24V 100Ah, 12V 100Ah allowed in series), each with a rating on record."""
    native = C._low([p for p in C.rows("24v", 95, 105) if _spec_amps(p)])
    half = C._low([p for p in C.rows("12v", 95, 105) if _spec_amps(p) and re.search(r"[2-9]S", (cold_spec(p) or {}).get("wiring") or "")])
    return native, half


@C.priced
def series_pair_24():
    native, half = _pair_24()
    if not native or not half:
        return ""
    cab, bal = _cable(), C.SERIES_PARTS["balancer"]
    parts = cab[1] + bal[1]
    one, pair, add = native["price"], 2 * half["price"] + parts, half["price"] + parts
    body = [["<b>One native 24V 100Ah</b>", name(native), "None needed", _span(f"<b>{C._exact(one)}</b>"), f"{_spec_amps(native)}A"],
            ["<b>Two 12V 100Ah in series</b>", name(half) + " &times; 2", C._costx(parts), _span(f"<b>{C._exact(pair)}</b>"), f"{_spec_amps(half)}A, the rating of one"],
            ["<b>You own one already</b>", name(half) + ", to match yours", C._costx(parts), _span(f"<b>{C._exact(add)}</b>"), f"{_spec_amps(half)}A, the rating of one"]]
    gap = pair - one
    verdict = (f"Starting from nothing, the native battery costs {C._costx(gap)} less." if gap >= .005 else
               f"Starting from nothing, the pair costs {C._costx(gap)} less." if gap <= -.005 else "Starting from nothing, the two cost the same.")
    own = one - add
    verdict += (f" If you already own that 12V battery, adding a twin saves {C._costx(own)} over buying native." if own >= .005 else
                " Even if you already own that 12V battery, adding a twin saves nothing over buying native.")
    return (table(["Route", "Cheapest to order today", "Cable and balancer", "Total", "Most current"], body, (2, 3))
            + f"<p><b>What the table says today.</b> {verdict}</p>"
            f"<p class='muted'>All three store about 2,560Wh and can use the same 24V lithium charger, so it isn't counted. Parts, read on LiTime's store on {C.SERIES_CHECKED}: "
            f"<a href=\"{cab[3]}\" rel=\"nofollow noopener\">{cab[0]}</a>, {m(cab[1])}, and <a href=\"{bal[3]}\" rel=\"nofollow noopener\">{bal[0]}</a>, {m(bal[1])}. "
            f"The 12V battery is the cheapest whose maker allows series wiring. {RATED_NOTE}</p>")


def _native_dearer():
    native, half = _pair_24()
    if not native or not half:
        return "It depends on the week's sales. Count a series cable and a battery balancer on top of the two 12V batteries before you compare."
    pair = 2 * half["price"] + _cable()[1] + C.SERIES_PARTS["balancer"][1]
    gap = native["price"] - pair
    return (f"{'They cost the same' if abs(gap) < .005 else 'No, not' if gap < 0 else 'Yes,'} today. The cheapest native 24V 100Ah battery with a rating on record is {C._costx(native['price'])}. "
            f"Two of the cheapest 12V 100Ah batteries that allow series wiring come to {C._costx(2 * half['price'])}, or {C._costx(pair)} with a cable and a balancer.")


for _g in GUIDES[D24]:
    if _g["slug"] == "price-per-watt-hour":
        _g["updated"] = "2026-12-29"
        C._insert_after(_g, "The arithmetic", [("What a watt-hour costs at each size today", [ppw_by_size])])
    elif _g["slug"] == "how-to-choose-24v-lifepo4-battery":
        _g["updated"] = "2026-12-29"
        C._insert_after(_g, "Step 3", [("The cheapest battery that can carry your load", [jobs_24])])
    elif _g["slug"] == "series-vs-native-24v":
        _g["updated"] = "2026-12-29"
        _g["sections"] = [("What each route costs today", [series_pair_24])] + list(_g["sections"])
        _g["faqs"] = [(q, _native_dearer if q.startswith("Is a native 24V battery more expensive") else a) for q, a in _g["faqs"]]
    elif _g["slug"] == "what-size-inverter-for-24v-lifepo4-battery":
        _g["updated"] = "2026-12-29"
        C._insert_after(_g, "The rule", [("Which 24V batteries can run your inverter", [inverter_24])])
        _g["faqs"] = list(_g["faqs"]) + [("What battery do I need for a 3,000W 24V inverter?", _for_3000w)]
    elif _g["slug"] == "24v-200ah-lifepo4-battery":
        _g["updated"] = "2026-12-29"
        C._insert_after(_g, "One 200Ah pack or two", [("One pack or two: what each costs today", [one_or_two_24])])


def cold_sources():
    """Per-model source list for the cold and BMS columns."""
    if not COLD_SPECS:
        return ""
    items = []
    for url, s in sorted(COLD_SPECS.items(), key=lambda kv: kv[1]["model"]):
        items.append(f'<li>{s["model"]}: <a href="{s["src_url"]}" rel="nofollow noopener">{s["src"]}</a></li>')
    return (f"<h3 id=\"cold-sources\">Cold and BMS columns: sources</h3><p>The cold-charging, heater and BMS figures in the main price tables "
            f"were read on these maker pages on {COLD_CHECKED}. Models not listed haven't been read yet and show a dash.</p>"
            f"<ul>{''.join(items)}</ul>")
