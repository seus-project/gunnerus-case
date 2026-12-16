#!/usr/bin/env python3
"""Compile the SEUS "Shipbuilding data" tables from the drawings and documents in this repository.

Run from the repository root:   python3 data/tools/build_shipbuilding_data.py
Needs:  pip install ezdxf     (and `pdftotext` from poppler for the SARC booklet; skipped if missing)

Reads   extended/CJOB/*.dxf, pages/assets/explorer/explorer.json, sarc/docs/*.pdf
Writes  data/*.csv and data/shipbuilding_data.json

Every row carries its source. Nothing here is measured or checked against the real vessel: the numbers are
copied from the drawings and documents, and rows that disagree are listed in data/discrepancies.csv.
"""
import csv, collections, difflib, json, os, re, shutil, subprocess, sys
import ezdxf

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "data")
CJ = os.path.join(ROOT, "extended", "CJOB")


def clean(t):
    t = re.sub(r"\\[A-Za-z][^;]*;|[{}]|\\P", " ", t)
    t = t.replace("%%c", "Ø").replace("%%C", "Ø").replace("^I", " ")
    return re.sub(r"\s+", " ", t).strip()


def texts(path):
    """All TEXT/MTEXT of a DXF as (x, y, text)."""
    msp = ezdxf.readfile(path).modelspace()
    out = []
    for e in msp:
        if e.dxftype() == "TEXT":
            t = e.dxf.text
        elif e.dxftype() == "MTEXT":
            t = e.text
        else:
            continue
        t = clean(t)
        if t:
            out.append((e.dxf.insert.x, e.dxf.insert.y, t))
    return out


def num(s):
    s = (s or "").replace(",", ".").strip()
    m = re.match(r"^-?\d+(\.\d+)?$", s)
    return float(s) if m else None


def table(rows, x0, x1, ytop, ybot, cols, tol=330):
    """Column table: rows is [(x, y, text)], cols [(name, xmin, xmax)]; the first column holds the row number."""
    box = [r for r in rows if x0 <= r[0] < x1 and ybot <= r[1] <= ytop]
    first = cols[0]
    anchors = sorted(
        [r for r in box if first[1] <= r[0] < first[2] and re.fullmatch(r"\d{1,3}", r[2])],
        key=lambda r: -r[1],
    )
    recs = {a[1]: {first[0]: a[2], "_n": []} for a in anchors}
    for x, y, t in box:
        if not anchors or (first[1] <= x < first[2] and re.fullmatch(r"\d{1,3}", t)):
            continue
        best = min(anchors, key=lambda a: abs(a[1] - y))
        if abs(best[1] - y) > tol:
            continue
        for name, a, b in cols[1:]:
            if a <= x < b:
                recs[best[1]].setdefault(name, []).append((-y, t))
                break
    out = []
    for ay in sorted(recs, reverse=True):
        r = recs[ay]
        row = {first[0]: r[first[0]]}
        for name, _, _ in cols[1:]:
            row[name] = " ".join(t for _, t in sorted(r.get(name, [])))
        out.append(row)
    return out


# ---------------------------------------------------------------- tanks
def tanks_cjob():
    rows = texts(os.path.join(CJ, "Tank Arrangement Rev0.dxf"))
    lines = collections.defaultdict(dict)
    for x, y, t in rows:
        if 43000 < x < 56000 and 7000 < y < 38000:
            lines[round(y / 40)][round(x)] = t
    group, out = "", []
    for k in sorted(lines, reverse=True):
        r = lines[k]
        c0, c1 = r.get(43461, ""), r.get(45161, "")
        if "ρ" in c0 or c0 in ("MISC", "DRY/CARGO COMPARTMENTS"):
            group = c0.split("ρ")[0].strip().title().replace("Tanks", "tanks")
            if c0 == "DRY/CARGO COMPARTMENTS":
                group = "Dry/cargo compartments"
            continue
        if c0 in ("No", "") and not c1:
            continue
        if c0 in ("No",):
            continue
        name = c1
        if not (c0.startswith("No") or c0 == "Hold" or r.get(49870)):
            continue
        out.append(
            dict(
                group=group,
                tank_no=c0 if c0.startswith("No") else "",
                name=name,
                frames=r.get(49870, ""),
                net_volume_m3=num(r.get(52570)),
                mass_t=num(r.get(54270)),
                source="extended/CJOB/Tank Arrangement Rev0.dwg (table)",
            )
        )
    return out


def totals_cjob():
    """The 'Total ...' lines of the C-JOB tank table: {group word: (volume, mass)}."""
    rows = texts(os.path.join(CJ, "Tank Arrangement Rev0.dxf"))
    lines = collections.defaultdict(dict)
    for x, y, t in rows:
        if 43000 < x < 56000 and 7000 < y < 38000:
            lines[round(y / 40)][round(x)] = t
    out = {}
    for r in lines.values():
        t = r.get(45161, "")
        if t.startswith("Total"):
            out[t.split()[1].lower()] = (num(r.get(52570)), num(r.get(54270)), t)
    return out


def parse_key(tank_no, name):
    """(number, side) used to match the C-JOB table with the SARC booklet."""
    m = re.match(r"No\s*(\d+)\s*(sb|p)?$", tank_no or "", re.I)
    if m:
        return int(m.group(1)), (m.group(2) or "").upper()
    return None


def tanks_sarc():
    pdf = os.path.join(ROOT, "sarc", "docs", "Gunnerus_ship_data_booklet_SARC_4353.5.pdf")
    if not (os.path.exists(pdf) and shutil.which("pdftotext")):
        return []
    txt = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout
    start = txt.index("SUMMARY OF MAXIMUM TANKVOLUMES")
    end = txt.index("LOADING CONDITIONS", start)
    out, group = [], ""
    rx = re.compile(r"^(\d{2})_(?:(P|SB|Sb)_)?(.+?)\s{2,}([\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$")
    for line in txt[start:end].splitlines():
        if line.startswith("Subtotals for group"):
            group = line.split(":")[1].strip()
            continue
        m = rx.match(line.strip())
        if m:
            n, side, name, v, w, vcg, lcg, tcg, _, dens = m.groups()
            out.append(
                dict(
                    sarc_no=int(n), side=(side or "").upper(), sarc_name=name.strip(), sarc_group=group,
                    sarc_volume_m3=float(v), sarc_mass_t=float(w), sarc_vcg_m=float(vcg),
                    sarc_lcg_m=float(lcg), sarc_tcg_m=float(tcg), density_t_m3=float(dens),
                )
            )
    return out


def build_tanks():
    cj, sa = tanks_cjob(), tanks_sarc()
    by = {(s["sarc_no"], s["side"]): s for s in sa}
    used, rows = set(), []
    new_fo = iter([(15, "P"), (15, "SB")])
    new_gr = {"Gray": (14, "P"), "Black": (14, "SB")}
    for t in cj:
        key = parse_key(t["tank_no"], t["name"])
        how = "tank number"
        if key is None and t["name"].startswith("New fuel oil"):
            key, how = next(new_fo, None), "inferred: new fuel oil tanks = No 15"
        elif key is None and re.match(r"(Black|Gray) water new", t["name"]):
            key, how = new_gr[t["name"].split()[0]], "inferred: new grey/black water tanks = No 14"
        s = by.get(key) if key else None
        if s:
            used.add(key)
        r = dict(t)
        r["sarc_tank"] = f'{s["sarc_no"]:02d}{("_" + s["side"]) if s["side"] else ""}' if s else ""
        r["sarc_name"] = s["sarc_name"] if s else ""
        r["sarc_volume_m3"] = s["sarc_volume_m3"] if s else None
        r["sarc_mass_t"] = s["sarc_mass_t"] if s else None
        r["sarc_vcg_m"] = s["sarc_vcg_m"] if s else None
        r["sarc_lcg_m"] = s["sarc_lcg_m"] if s else None
        r["sarc_tcg_m"] = s["sarc_tcg_m"] if s else None
        r["match"] = how if s else ""
        if s and t["net_volume_m3"]:
            r["sarc_over_cjob"] = round(s["sarc_volume_m3"] / t["net_volume_m3"], 3)
        else:
            r["sarc_over_cjob"] = None
        rows.append(r)
    for k, s in by.items():
        if k not in used:
            rows.append(dict(group=s["sarc_group"], tank_no="", name="", frames="", net_volume_m3=None, mass_t=None,
                             source="SARC booklet only", sarc_tank=f'{s["sarc_no"]:02d}{("_" + s["side"]) if s["side"] else ""}',
                             sarc_name=s["sarc_name"], sarc_volume_m3=s["sarc_volume_m3"], sarc_mass_t=s["sarc_mass_t"],
                             sarc_vcg_m=s["sarc_vcg_m"], sarc_lcg_m=s["sarc_lcg_m"], sarc_tcg_m=s["sarc_tcg_m"],
                             match="", sarc_over_cjob=None))
    return rows


# ---------------------------------------------------------------- openings (freeboard plan)
def build_openings():
    f = "extended/CJOB/Freeboard Plan Rev0.dxf"
    rows = texts(os.path.join(ROOT, f))
    out = []

    def add(kind, recs, mapping):
        for r in recs:
            d = dict(kind=kind, source=f.replace(".dxf", ".dwg"))
            for k, v in mapping.items():
                d[k] = r.get(v, "")
            d["pos"] = r.get("pos", "")
            out.append(d)

    air = table(rows, 64700, 83500, 69700, 54300,
                [("pos", 64700, 66000), ("location", 66000, 70200), ("deck", 70200, 73600), ("height_mm", 73600, 76000),
                 ("material", 76000, 77700), ("dimension", 77700, 80300), ("type", 80300, 83500)])
    add("air pipe", air, dict(location="location", deck="deck", height_above_deck_mm="height_mm", dimension="dimension",
                              material="material", type="type"))
    win = table(rows, 88600, 110600, 70000, 58000,
                [("pos", 88600, 89800), ("off", 89800, 91500), ("location", 91500, 94000), ("dimension", 94000, 96800),
                 ("glass_mm", 96800, 98800), ("height_mm", 98800, 100900), ("deadlight", 100900, 102800),
                 ("coam", 102800, 104400), ("material", 104400, 106000), ("type", 106000, 108000), ("fit", 108000, 110600)])
    for w in win:
        w["fit"] = ("toggles/hinges per window: " + w["fit"].replace(" ", " / ")) if w["fit"] else ""
    add("window or scuttle", win, dict(quantity="off", location="location", dimension="dimension",
                                       glass_thickness_mm="glass_mm", height_above_deck_mm="height_mm", material="material",
                                       type="type", remarks="fit"))
    door = table(rows, 88600, 110600, 54400, 48800,
                 [("pos", 88600, 90100), ("deck", 90100, 93300), ("sill_mm", 93300, 95200), ("dimension", 95200, 98500),
                  ("type", 98500, 102500), ("remarks", 102500, 107000), ("handles", 107000, 109200), ("hinges", 109200, 110600)])
    add("door", door, dict(deck="deck", sill_height_mm="sill_mm", dimension="dimension", type="type", remarks="remarks"))
    vent = table(rows, 65000, 83500, 45200, 41000,
                 [("pos", 65000, 66500), ("off", 66500, 69000), ("from", 69000, 72500), ("to", 73300, 76000),
                  ("height", 76000, 77800), ("dim", 77800, 80500), ("type", 80500, 83500)])
    add("ventilator", vent, dict(quantity="off", location="from", deck="to", height_above_deck_mm="height",
                                 dimension="dim", type="type"))
    hatch = table(rows, 88600, 110600, 42300, 38000,
                  [("pos", 88600, 90100), ("off", 90100, 91500), ("dim", 91500, 94500), ("coam", 94500, 96500),
                   ("coam_h", 96500, 98600), ("th", 98600, 100400), ("pack", 100400, 102600), ("bolts", 102600, 105000),
                   ("hinge", 105000, 110600)])
    for h in hatch:
        h["remarks"] = "; ".join(x for x in (("packing " + h["pack"]) if h["pack"] else "", ("coaming thickness " + h["th"]) if h["th"] else "",
                                             ("bolts " + h["bolts"]) if h["bolts"] else "") if x)
    add("hatch", hatch, dict(quantity="off", dimension="dim", height_above_deck_mm="coam_h", remarks="remarks"))
    # freeing ports
    for deck, length, h, n, pos, a1, a2 in _freeing(rows):
        out.append(dict(kind="freeing port", pos="", source=f, location=pos, deck=deck, quantity=n, dimension=f"{length} x {h}",
                        remarks=f"area each {a1}, total per side {a2}"))
    out = [o for o in out if o["kind"] != "ventilator" or o.get("dimension")]
    for o in out:
        for k in ("quantity", "location", "deck", "height_above_deck_mm", "dimension", "material", "type",
                  "glass_thickness_mm", "sill_height_mm", "remarks"):
            o.setdefault(k, "")
    return out


def _freeing(rows):
    out = []
    zone = [r for r in rows if 64000 <= r[0] < 86000 and 32000 <= r[1] <= 33400]
    byy = collections.defaultdict(list)
    for x, y, t in zone:
        byy[round(y / 100)].append((x, t))
    for k in sorted(byy, reverse=True):
        d = dict(byy[k])
        vals = {round(x): t for x, t in byy[k]}
        deck = next((t for x, t in sorted(byy[k]) if 64500 < x < 66500), "")
        if not deck:
            continue
        g = lambda a, b: next((t for x, t in sorted(byy[k]) if a <= x < b), "")
        out.append((deck, g(67000, 70000), g(70000, 73000), g(73000, 75000), g(75000, 80000), "", ""))
    areas = sorted([(-round(y / 100), x, t) for x, y, t in rows if 80500 < x < 85000 and re.search(r"m2$", t) and 32000 < y < 33400])
    fixed = []
    for i, r in enumerate(out):
        a1 = areas[2 * i][2] if 2 * i < len(areas) else ""
        a2 = areas[2 * i + 1][2] if 2 * i + 1 < len(areas) else ""
        fixed.append(r[:5] + (a1, a2))
    return fixed


# ---------------------------------------------------------------- equipment
def build_equipment():
    ex = json.load(open(os.path.join(ROOT, "pages", "assets", "explorer", "explorer.json"), encoding="utf-8"))
    main = []
    for it in ex["items"]:
        sp = it.get("spec") or {}
        main.append(dict(
            no=it["no"], name=it["name"], quantity=it["qty"], note=it["note"], group=it["group_name"],
            spec_section=sp.get("section", ""), spec_text=sp.get("text", ""),
            shown_on=", ".join(d["slug"] for d in it["drawings"]),
            source="extended/CJOB/docs/List of Main Equipment Rev0.pdf (item list); drawing hits from the DXF text",
        ))
    # engine room arrangement list
    rows = texts(os.path.join(CJ, "Engine Room Arrangement Rev0.dxf"))
    ys = [r for r in rows if 60000 <= r[0] < 60700 and re.fullmatch(r"\d{1,2}", r[2])]
    er = []
    for x, y, t in sorted(ys, key=lambda r: int(r[2])):
        q = next((v for xx, yy, v in rows if 60700 <= xx < 61100 and abs(yy - y) < 80), "")
        nm = next((v for xx, yy, v in rows if 61000 <= xx < 64500 and abs(yy - y) < 80), "")
        det = [v for xx, yy, v in sorted(rows, key=lambda r: -r[1]) if 64800 <= xx < 75000 and abs(yy - y) < 200]
        er.append(dict(er_no=int(t), name=nm, quantity=q, details="; ".join(det),
                       source="extended/CJOB/Engine Room Arrangement Rev0.dwg (equipment table)"))
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"\(.*?\)|[.]", "", t.lower())).strip()
    names = [norm(m["name"]) for m in main]
    for e in er:
        best = difflib.get_close_matches(norm(e["name"]), names, n=1, cutoff=0.8)
        i = names.index(best[0]) if best else None
        e["main_list_no"] = main[i]["no"] if best else ""
        e["main_list_name"] = main[i]["name"] if best else ""
        e["name_match"] = ("exact" if best and best[0] == norm(e["name"]) else "approximate") if best else ""
    return main, er


# ---------------------------------------------------------------- documents
def build_documents():
    ex = json.load(open(os.path.join(ROOT, "pages", "assets", "explorer", "explorer.json"), encoding="utf-8"))
    cj_no = {
        "tank-arrangement": "000-009", "freeboard-plan": "000-019", "engine-room-arrangement": "052-100",
        "construction-plan-deck-and-double-bottom": "100-120", "construction-plan-longitudinal-section": "100-121",
        "construction-plan-transverse-section": "100-122", "retractable-telescopic-divers-platform-arrangement": "560-000",
        "safety-fire-zone-plan": "570-100", "draught-and-hullmarks": "650-102",
    }
    docs = []
    for d in ex["drawings"]:
        base = f'{d["dir"]}/{d["file"]}'
        exts = [e for e in (".dwg", ".pdf") if os.path.exists(os.path.join(ROOT, base + e))]   # DXF exports are read but not published in this edition
        no = cj_no.get(d["slug"], "")
        docs.append(dict(id=d["slug"], title=d["title"], kind="drawing", origin="polarkonsult" if d["src"] == "pk" else "C-JOB / NTNU",
                         project_doc_no=("25.1142-" + no) if (no and d["src"] == "cj") else "", path=base, formats=" ".join(x[1:] for x in exts),
                         group=", ".join(g["name"] for g in ex["groups"] if d["slug"] in g["drawings"])))
    more = [
        ("weight-calculation", "Weight calculation", "document", "C-JOB / NTNU", "25.1142-000-002", "extended/CJOB/docs/Weight Calculation Rev0", "pdf xlsx"),
        ("gt-nt", "Gross and net tonnage calculation", "document", "C-JOB / NTNU", "25.1142-000-024", "extended/CJOB/docs/Gross and Net Tonnage Calculation Rev0", "pdf xlsm"),
        ("freeboard-calculation", "Freeboard calculation", "document", "C-JOB / NTNU", "25.1142-000-020", "extended/CJOB/docs/Freeboard Calculation Rev0", "pdf"),
        ("specification", "Specification", "document", "C-JOB / NTNU", "25.1142-030-005", "extended/CJOB/docs/Specification Rev0", "pdf"),
        ("list-main-equipment", "List of main equipment", "document", "C-JOB / NTNU", "25.1142-080-309", "extended/CJOB/docs/List of Main Equipment Rev0", "pdf"),
        ("list-project-documents", "List of project documents", "document", "C-JOB / NTNU", "25.1142-080-001", "extended/CJOB/docs/List of Project Documents Rev0", "pdf"),
        ("model-3d", "3D model (glTF)", "model", "C-JOB / NTNU", "25.1142-000-113", "derived/3d/gunnerus", "glb"),
        ("sarc-booklet", "Ship data and stability calculations (preliminary)", "document", "SARC", "SARC 4353.5", "sarc/docs/Gunnerus_ship_data_booklet_SARC_4353.5", "pdf"),
        ("sarc-hull", "Outer hull from PIAS for CADMATIC", "model", "SARC", "", "sarc/hull/gunnerus.2CADMATIC", "igs"),
        ("metadata", "Structured ship metadata (SFI / VIS)", "data", "NTNU", "", "metadata/gunnerus_metadata", "json"),
    ]
    for i, t, k, o, n, p, f in more:
        first = f.split()[0].split("(")[0]
        docs.append(dict(id=i, title=t, kind=k, origin=o, project_doc_no=n, path=p, formats=f, group=""))
    for dct in docs:
        base = os.path.join(ROOT, dct["path"])
        have = [e for e in (".pdf", ".xlsx", ".xlsm", ".7z", ".igs", ".json", ".glb") if os.path.exists(base + e)]
        dct["in_repo"] = "yes" if (have or os.path.exists(base + ".dxf")) else "no"
        dct["licence"] = "CC BY-NC 4.0"
    return docs


# ---------------------------------------------------------------- discrepancies
def build_discrepancies(tanks, er, main):
    d = []
    for t in tanks:
        r = t.get("sarc_over_cjob")
        if r and abs(r - 1) > 0.05:
            d.append(dict(topic="Tank volume", what=f'{(t["tank_no"] or t["sarc_tank"]).strip()} {t["name"]}: SARC {t["sarc_volume_m3"]} m3 vs C-JOB net {t["net_volume_m3"]} m3 (ratio {r})',
                          sources="Tank Arrangement DXF; SARC booklet 3.3", note="SARC gives volume, C-JOB gives net volume; most tanks agree within 3 %. Larger gaps need checking."))
    cj_total = sum(t["net_volume_m3"] or 0 for t in tanks if t["group"] and not t["group"].lower().startswith("dry"))
    d.append(dict(topic="Moulded depth", what="SARC booklet 4.137 m vs 4.287 m on the drawings and the freeboard calculation",
                  sources="SARC booklet; Freeboard Calculation; metadata", note="Possibly a different baseline after the lengthening. Not clarified."))
    for word, (tv, tm, label) in totals_cjob().items():
        rows = [t for t in tanks if t["group"].lower().startswith(word) and t["net_volume_m3"]]
        sv, sm = round(sum(t["net_volume_m3"] for t in rows), 2), round(sum(t["mass_t"] or 0 for t in rows), 2)
        if tv is not None and abs(sv - tv) > 0.05:
            d.append(dict(topic="Tank table total", what=f'"{label}" on the tank arrangement gives {tv} m3 and {tm} t; the rows above it add up to {sv} m3 and {sm} t',
                          sources="Tank Arrangement DXF (table)", note="The difference is in the drawing itself, not in this compilation."))
    for e in er:
        m = next((x for x in main if x["no"] == e["main_list_no"]), None)
        if m and str(e["quantity"]).strip() and str(m["quantity"]).split()[0] != str(e["quantity"]).split()[0]:
            d.append(dict(topic="Equipment quantity", what=f'{e["name"]}: {e["quantity"]} on the engine room arrangement vs {m["quantity"]} in the main list (item {m["no"]})',
                          sources="Engine Room Arrangement; List of Main Equipment", note="Name match is automatic; check by hand."))
    for i in json.load(open(os.path.join(ROOT, "pages", "assets", "explorer", "explorer.json"), encoding="utf-8"))["issues"]:
        d.append(dict(topic=i["title"], what=i["text"], sources="README known issues / equipment list", note=""))
    return d


def write_csv(name, rows, cols=None):
    cols = cols or list(rows[0].keys())
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in cols})


def main():
    os.makedirs(OUT, exist_ok=True)
    tanks = build_tanks()
    openings = build_openings()
    main_eq, er = build_equipment()
    docs = build_documents()
    disc = build_discrepancies(tanks, er, main_eq)
    write_csv("tanks.csv", tanks)
    write_csv("openings.csv", openings, ["kind", "pos", "location", "deck", "quantity", "dimension", "height_above_deck_mm", "sill_height_mm",
                                          "glass_thickness_mm", "material", "type", "remarks", "source"])
    write_csv("equipment.csv", main_eq)
    write_csv("engine_room_equipment.csv", er)
    write_csv("documents.csv", docs)
    write_csv("discrepancies.csv", disc)
    json.dump(dict(generated_by="data/tools/build_shipbuilding_data.py", licence="CC BY-NC 4.0",
                   note="Compiled from the drawings and documents in this repository. Preliminary, not for construction or operation.",
                   tanks=tanks, openings=openings, equipment=main_eq, engine_room_equipment=er, documents=docs, discrepancies=disc),
              open(os.path.join(OUT, "shipbuilding_data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kinds = collections.Counter(o["kind"] for o in openings)
    print("tanks", len(tanks), "| openings", dict(kinds), "| equipment", len(main_eq), "| engine room", len(er),
          "| documents", len(docs), "| discrepancies", len(disc))


if __name__ == "__main__":
    sys.exit(main())
