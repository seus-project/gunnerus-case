#!/usr/bin/env python3
"""Build pages/assets/explorer/explorer.json, the cross-reference index behind pages/explorer.html.

Everything is read from this repository; run from the repository root:

    python3 pages/tools/build_explorer_data.py

Needs: python3 and `pdftotext` (poppler).

What it links, and how:
  * 3D model parts        derived/3d/gunnerus-parts.json (SFI group and C-JOB list item per node)
  * Main equipment list   extended/CJOB/docs/List of Main Equipment Rev0.pdf, parsed (items 1-127)
  * Specification         extended/CJOB/docs/Specification Rev0.pdf, lines that name a list item
  * Drawings              text found in each drawing's DXF, matched to list items with the
                          keyword patterns in KEYWORDS below (the matched text is kept as evidence)
  * GA metadata           metadata/gunnerus_metadata.json, equipment entries linked by hand (META_LINKS)
  * Weight calculation    extended/CJOB/docs/Weight Calculation Rev0.xlsx, SFI main groups 2-9
  * Known issues          the README "Known issues" table, linked by hand (ISSUES)
Matches are only as good as the drawing text and the keyword patterns: review them when either changes.
"""
import gzip, json, re, subprocess, sys, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "pages/assets/explorer/explorer.json"

# ----------------------------------------------------------------------------------------------
# Drawings (same slugs as the thumbnails in pages/assets/thumbs)
DRAWINGS = [
    ("ga-gunnerus", "General arrangement", "polarkonsult", "GA Gunnerus Rev1", "pk"),
    ("tank-plan", "Tank plan", "polarkonsult", "Tank Plan Rev1", "pk"),
    ("lines-plan", "Lines plan", "polarkonsult", "Lines Plan Rev0", "pk"),
    ("profile-and-plan", "Profile and plan", "polarkonsult", "Profile and Plan Rev0", "pk"),
    ("midship-section", "Midship section", "polarkonsult", "Midship Section Rev0", "pk"),
    ("shell-expansion", "Shell expansion", "polarkonsult", "Shell Expansion Rev0", "pk"),
    ("engine-room-arrangement", "Engine room arrangement", "extended/CJOB", "Engine Room Arrangement Rev0", "cj"),
    ("construction-plan-deck-and-double-bottom", "Construction plan, deck and double bottom", "extended/CJOB", "Construction Plan Deck and Double Bottom Rev0", "cj"),
    ("construction-plan-longitudinal-section", "Construction plan, longitudinal section", "extended/CJOB", "Construction Plan Longitudinal Section Rev0", "cj"),
    ("construction-plan-transverse-section", "Construction plan, transverse section", "extended/CJOB", "Construction Plan Transverse Section Rev0", "cj"),
    ("draught-and-hullmarks", "Draught and hullmarks", "extended/CJOB", "Draught and Hullmarks Rev0", "cj"),
    ("freeboard-plan", "Freeboard plan", "extended/CJOB", "Freeboard Plan Rev0", "cj"),
    ("retractable-telescopic-divers-platform-arrangement", "Diver's platform arrangement", "extended/CJOB", "Retractable Telescopic Diver's Platform Arrangement Rev0", "cj"),
    ("safety-fire-zone-plan", "Safety fire zone plan", "extended/CJOB", "Safety Fire Zone Plan Rev0", "cj"),
    ("tank-arrangement", "Tank arrangement", "extended/CJOB", "Tank Arrangement Rev0", "cj"),
]

# Drawing-text patterns per C-JOB list item (matched against upper-cased DXF text).
# Items not listed here have no reliable label on any drawing.
KEYWORDS = {
    1: r"\bMOB\b|RESCUE BOAT|CAPACITY: 6 PERSONS", 2: r"DAVIT", 3: r"LIFE ?RAFT|CAPACITY: 25 PERSONS",
    4: r"SURVIVAL SUIT|\bSUITS\b", 5: r"WORK VEST", 6: r"LIFE ?JACKET|REDNINGSVEST", 7: r"LIFE ?BUOY",
    8: r"\bEPIRB\b|EMERGENCY POSITION INDICATING", 9: r"\bSART\b|RADAR TRANSPONDER", 10: r"AIRCRAFT",
    11: r"FIRE ALARM|DETECTION AND ALARM|AUTOMATIC FIRE ALARM", 12: r"\bCO2\b",
    13: r"FIRE RESISTANT PROTECTING|FIREMAN", 14: r"SEARCH ?LIGHT|FLOODLIGHT", 15: r"EMBARKATION LADDER",
    16: r"PYROTECHN|ROCKET|DISTRESS SIGNAL", 17: r"WINDLASS", 18: r"\bANCHOR\b|\bANCHORS\b",
    19: r"ANCHOR WINCH", 20: r"BOLLARD",
    21: r"HYDROPHORE PUMP", 22: r"HYDROPHORE TANK", 23: r"HEATER", 24: r"CIRCULATION PUMP",
    25: r"WATER SAMPLING", 26: r"FIRE ?PUMP", 27: r"BALLAST PUMP", 28: r"HYDRAULICS? PUMP", 29: r"HYDRAULICS? PUMP",
    30: r"HYDRAULICS? OIL TANK", 31: r"BOX COOLER", 32: r"BOX COOLER", 33: r"SEA WATER PUMP FOR HYDR",
    34: r"SEWAGE TREATMENT", 35: r"BILGE PUMP", 36: r"PUMPS? UNIT",
    37: r"BILGE PUMP", 38: r"SEPTIC/GREY WATER DISCHARGE", 39: r"SLUDGE DISCHARGE", 40: r"HYDROPHORE TANK",
    41: r"HYDROPHORE PUMP", 42: r"VALVE CHEST - FUEL", 43: r"FUEL OIL TRANSFER PUMP", 44: r"VALVE CHEST - BALLAST",
    45: r"TUNED FILTER", 46: r"PORT SIDE STEERING GEAR TANK", 47: r"PORT SIDE PM AZIMUTH DRIVE",
    48: r"PORT SIDE CENTRAL SHAFT TANK", 49: r"PORT SIDE PM AZIMUTH DRIVE", 50: r"SB SIDE CENTRAL SHAFT TANK",
    51: r"SB SIDE PM AZIMUTH DRIVE", 52: r"WATER UNIT", 53: r"HOT ?WATER TANK", 54: r"AIR COMPRESSOR",
    55: r"AIR TANK", 56: r"CHILLER", 57: r"HYDRAULIC GENERATOR", 58: r"SEPARATOR",
    59: r"FUEL OIL TRANSFER PUMP", 60: r"STRAINER", 61: r"PREFILTER", 62: r"VALVE CHEST", 63: r"FUEL OIL SEPARATOR",
    64: r"GEAR OIL COOLER", 65: r"SEA WATER PUMP FOR HYDR", 66: r"GEAR OIL COOLER", 67: r"^HYDR(AULIC)?\.? OIL COOLER",
    68: r"BOX COOLER", 69: r"BOX COOLER", 70: r"COOLING UNIT", 71: r"COMPRESSED AIR\b(?! BREADTHING)",
    72: r"MAIN ENGINE|DIESEL SET", 73: r"(?<!HYDRAULIC )\bGENERATOR\b|DIESEL SET GEN", 74: r"STEERING GEAR",
    75: r"BOW ?THRUSTER|MARKING OF THRUSTER", 76: r"AZIPOD|PM AZIMUTH DRIVE",
    77: r"\bCRANE\b|KRAN", 78: r"\bCTD\b", 79: r"LIFE ?BOAT CRANE|DAVIT", 80: r"A-FRAME|GANTRY",
    81: r"A-FRAME", 82: r"\bROV\b", 83: r"TRAWL", 84: r"NET DRUM", 85: r"\bCRANE\b|KRAN",
    86: r"\bCTD\b", 87: r"DIVING PLATFORM|DIVER'S PLATFORM|PLATFORM 1500X800", 88: r"HYDRAULIC AGGREGATE",
    89: r"CAPSTAN", 90: r"WORK ?BOAT",
    91: r"BATTERY BOX", 92: r"TRANSFORMER|TRAFO", 93: r"MAIN SWITCHB", 94: r"FREQ(UENCY)?\.? CONV(ERTER)?\.?(?! BOW)",
    95: r"FREQUENCY CONVERTER BOWTHRUSTER", 96: r"STARTER BOX", 97: r"EL\. CABINET",
    98: r"DYNAMIC POSITIONING|\bDP\b", 99: r"HIPAP", 101: r"HIPAP", 110: r"\bRADAR\b(?! TRANSPONDER)",
    111: r"RADAR TRANSPONDER|\bSART\b", 112: r"\bLOG\b", 113: r"ECHO ?SOUNDER|TRANSDUCERS FOR ECHO",
    114: r"ECHO ?SOUNDER|TRANSDUCERS FOR ECHO", 119: r"\bAIS\b", 121: r"GMDSS", 122: r"\bVHF\b",
}

# Drawings left out of the equipment text search. The lines plan DXF also carries a copy of the
# GA deck-plan labels outside the printed sheet, so every GA label would be counted twice.
SKIP_TEXT_SEARCH = {"lines-plan"}

# Item lists per 3D part where gunnerus-parts.json gives one range for both drives
PART_ITEMS = {"part19": [46, 47, 48, 49, 76], "part20": [50, 51, 76]}

# GA metadata equipment entries (by index) -> 3D parts and list items. Only confident links.
META_LINKS = {
    1: {"parts": ["part03"], "items": [77, 85]},
    2: {"parts": ["part02"], "items": [80], "note": "Linked by position: the stern gantry is the stern A-frame."},
    6: {"parts": ["part19", "part20"], "items": [47, 49, 51, 76], "note": "The metadata calls these cycloidal propulsors; the engine room arrangement shows PM azimuth drives. See Known issues."},
    7: {"parts": ["part21"], "items": [72]},
    8: {"parts": [], "items": [93]},
    9: {"parts": [], "items": [94]},
    10: {"parts": ["part08"], "items": []},
    12: {"parts": ["part15", "part16"], "items": [1, 2]},
}

# Known issues (README) -> parts / items / weight groups
ISSUES = [
    {"id": "dup-cranes", "title": "Duplicate cranes in the equipment list",
     "text": "Items 77 and 85 are both a main deck crane, and items 78 and 86 both a CTD crane.", "items": [77, 78, 85, 86]},
    {"id": "dup-azi", "title": "Azimuth drives listed more than once",
     "text": "Items 47 and 49 are both named “Port Side PM Azimuth Drive”; item 76 lists the same drives again as “Azipod 500 kW”.", "items": [47, 49, 51, 76]},
    {"id": "engine-rating", "title": "Main engine rating",
     "text": "450 kW in the list of main equipment (item 72) and the specification; 475 kW on the engine room arrangement.", "items": [72]},
    {"id": "meta-propulsion", "title": "Propulsion in the GA metadata",
     "text": "The metadata infers cycloidal propulsors from the GA geometry. That is wrong: the engine room arrangement identifies PM azimuth drives, port and starboard.", "items": [47, 49, 51, 76]},
    {"id": "deadweight", "title": "Deadweight", "text": "164 t on the GA drawing; 169 t on the lines plan and engine room arrangement.", "groups": ["2"]},
    {"id": "depth-a", "title": "Depth to A-deck", "text": "6.60 m on the GA drawing; 6.687 m on the lines plan and engine room arrangement.", "groups": ["2"]},
    {"id": "tanks", "title": "Tank list in the metadata", "text": "Does not reconcile with the capacity totals. Use Tank Plan Rev1 (tanks 1–15, 202.42 m³ net) instead.", "groups": ["2"]},
    {"id": "weight-ref", "title": "Broken references in the weight calculation",
     "text": "Row 8 (ship common systems) of the weight calculation spreadsheet shows #REF! in three cells; its weight and centre of gravity still compute.", "groups": ["8"]},
]

# Drawings whose subject is a whole 3D group (independent of the text search)
GROUP_DRAWINGS = {
    "hull": ["lines-plan", "shell-expansion", "midship-section", "profile-and-plan", "construction-plan-deck-and-double-bottom",
             "construction-plan-longitudinal-section", "construction-plan-transverse-section", "draught-and-hullmarks",
             "tank-plan", "tank-arrangement", "freeboard-plan"],
    "super": ["ga-gunnerus", "construction-plan-deck-and-double-bottom", "construction-plan-longitudinal-section", "freeboard-plan", "safety-fire-zone-plan"],
    "outfit": ["ga-gunnerus", "safety-fire-zone-plan", "freeboard-plan"],
    "g1": ["safety-fire-zone-plan", "ga-gunnerus"],
    "g4": ["engine-room-arrangement"],
    "g5": ["ga-gunnerus", "retractable-telescopic-divers-platform-arrangement"],
}

# Weight calculation groups -> 3D group keys (SFI main group of each 3D group)
WEIGHT_TO_3D = {"2": ["hull", "super"], "3": ["g5"], "4": ["g7", "g2"], "5": ["outfit", "g1"], "6": ["g4"]}

# The SEUS edition carries no operational data: the explorer has no measured channels.
KEY_CHANNELS = {}


def main():
    parts = json.loads((ROOT / "derived/3d/gunnerus-parts.json").read_text())
    meta = json.loads((ROOT / "metadata/gunnerus_metadata.json").read_text())
    items = parse_equipment()
    spec = parse_spec(items)
    weights = parse_weights()

    # parts <-> items
    def item_numbers(s):
        out = []
        for tok in re.split(r"[,/]", s or ""):
            tok = tok.strip()
            r = re.match(r"^(\d+)\s*[–-]\s*(\d+)$", tok)
            if r:
                out += list(range(int(r[1]), int(r[2]) + 1))
            elif tok.isdigit():
                out.append(int(tok))
        return out
    for p in parts:
        p["items"] = PART_ITEMS.get(p["node"], item_numbers(p.get("item")))
        p["tentative"] = "tentative" in (p.get("label") or "")
        p["label"] = (p.get("label") or "").replace(" (identification tentative)", "") or None
    item_parts = {}
    for p in parts:
        for n in p["items"]:
            item_parts.setdefault(n, []).append(p["node"])

    # drawings text
    dtexts = {}
    for slug, title, d, f, src in DRAWINGS:
        dtexts[slug] = dxf_texts(ROOT / d / f"{f}.dxf")
        print(f"{len(dtexts[slug]):5d} text strings  {f}", file=sys.stderr)
    item_draw = {}
    for no, pat in KEYWORDS.items():
        rx = re.compile(pat)
        for slug, ts in dtexts.items():
            if slug in SKIP_TEXT_SEARCH:
                continue
            hits = sorted({s for s in ts if rx.search(s) and len(s) < 90})
            if hits:
                item_draw.setdefault(no, []).append(dict(slug=slug, hits=hits[:4], n=sum(1 for s in ts if rx.search(s))))

    # GA metadata
    meta_eq = []
    for i, e in enumerate(meta["equipment_inventory"]):
        link = META_LINKS.get(i, {"parts": [], "items": []})
        meta_eq.append(dict(i=i, item=e["item"], location=e.get("location"), sfi=e.get("sfi_subgroup"), sfi_desc=e.get("sfi_desc"),
                            vis=e.get("vis_gmod_ref"), notes=e.get("notes"), capacity=e.get("capacity"), confidence=e.get("confidence"),
                            source=e.get("source"), supplier=e.get("supplier"), parts=link["parts"], items=link["items"], link_note=link.get("note")))
    item_meta = {}
    for m in meta_eq:
        for n in m["items"]:
            item_meta.setdefault(n, []).append(m["i"])

    op = dict(channels={}, cases=[])  # no operational data in this edition
    item_ch = {}
    for k, c in op["channels"].items():
        for n in c["items"]:
            item_ch.setdefault(n, []).append(k)

    item_issue = {}
    for iss in ISSUES:
        for n in iss.get("items", []):
            item_issue.setdefault(n, []).append(iss["id"])

    for it in items:
        n = it["no"]
        it.update(parts=item_parts.get(n, []), drawings=item_draw.get(n, []), spec=spec.get(n), meta=item_meta.get(n, []),
                  channels=item_ch.get(n, []), issues=item_issue.get(n, []))

    groups = {}
    for p in parts:
        g = groups.setdefault(p["group_key"], dict(key=p["group_key"], sfi=p["sfi"], name=p["group"], nodes=[]))
        g["nodes"].append(p["node"])
    for k, g in groups.items():
        g["drawings"] = GROUP_DRAWINGS.get(k, [])
    for w in weights:
        w["groups3d"] = WEIGHT_TO_3D.get(w["code"], [])

    data = dict(
        generated_by="pages/tools/build_explorer_data.py",
        drawings=[dict(slug=s, title=t, dir=d, file=f, src=src) for s, t, d, f, src in DRAWINGS],
        documents=dict(equipment="extended/CJOB/docs/List of Main Equipment Rev0.pdf", spec="extended/CJOB/docs/Specification Rev0.pdf",
                       weight="extended/CJOB/docs/Weight Calculation Rev0.xlsx", metadata="metadata/gunnerus_metadata.json"),
        groups=list(groups.values()), parts=parts, items=items, meta=meta_eq, weights=weights, issues=ISSUES,
        key_channels=KEY_CHANNELS, operational=op,
        dimensions={k: v for k, v in meta["main_dimensions"].items() if not k.startswith(("_", "sfi", "vis"))},
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size/1e3:.0f} kB)", file=sys.stderr)
    # summary
    cnt = lambda k: sum(1 for i in items if i[k])
    print(f"items 127 | 3D {cnt('parts')} | drawings {cnt('drawings')} | spec {cnt('spec')} | GA meta {cnt('meta')}", file=sys.stderr)


if __name__ == "__main__":
    main()
