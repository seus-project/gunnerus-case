#!/usr/bin/env python3
"""Build the metadata catalogue of the SEUS edition.
Reads the repository files (PDF, SARC files) and data/shipbuilding_data.json. CAD details (layers, labels, units) are read from the DXF exports when present, as in the Gunnerus Open Data Set; otherwise the values already recorded in metadata/documents/ are kept.
Writes  metadata/documents/<id>.json, metadata/catalogue.json, data/document_metadata.csv
and thumbnails pages/assets/thumbs/<id>.webp.   Run from the repository root:
    python3 data/tools/build_metadata.py
Needs: ezdxf, Pillow, poppler-utils (pdfinfo, pdftoppm, pdftotext)."""
import json, os, re, csv, subprocess, collections, datetime, sys
import ezdxf
from PIL import Image
ROOT = os.getcwd()
P = lambda *a: os.path.join(ROOT, *a)
D = json.load(open(P("data", "shipbuilding_data.json")))
_v = json.load(open(P("pages", "assets", "views", "views.json"))) if os.path.exists(P("pages", "assets", "views", "views.json")) else []
_v = _v.get("views", _v) if isinstance(_v, dict) else _v
VIEWS = {(v.get("id") or v.get("slug") or os.path.splitext(os.path.basename(v.get("file", "")))[0]) for v in _v}
os.makedirs(P("metadata", "documents"), exist_ok=True); os.makedirs(P("pages", "assets", "thumbs"), exist_ok=True)

DESC = {
 "ga-gunnerus": "General arrangement of R/V Gunnerus: decks, superstructure, accommodation, deck equipment and life-saving equipment.",
 "tank-plan": "Original tank plan from Polarkonsult: tank positions in the hull.",
 "lines-plan": "Hull lines: body plan, sheer plan and half-breadth plan.",
 "profile-and-plan": "Profile view and deck plans of the vessel.",
 "midship-section": "Midship section with the main structural members.",
 "shell-expansion": "Expanded shell plating with frames and plate seams.",
 "engine-room-arrangement": "Engine room layout with a numbered equipment table.",
 "construction-plan-deck-and-double-bottom": "Construction plan: deck and double-bottom structure.",
 "construction-plan-longitudinal-section": "Construction plan: longitudinal section.",
 "construction-plan-transverse-section": "Construction plan: transverse sections.",
 "draught-and-hullmarks": "Draught marks and hull marks.",
 "freeboard-plan": "Freeboard plan with the table of openings (doors, windows, air pipes, hatches, ventilators).",
 "retractable-telescopic-divers-platform-arrangement": "Arrangement of the retractable telescopic diver's platform.",
 "safety-fire-zone-plan": "Safety plan: fire zones, life-saving and fire-fighting equipment.",
 "tank-arrangement": "Tank arrangement with the table of tanks: frames, net volume and mass.",
 "weight-calculation": "Light-ship weight calculation.",
 "gt-nt": "Gross and net tonnage calculation.",
 "freeboard-calculation": "Freeboard calculation report.",
 "specification": "Technical specification of the vessel.",
 "list-main-equipment": "List of the main equipment, numbered.",
 "list-project-documents": "List of the project documents with their document numbers.",
 "model-3d": "3D model of hull and superstructure as a light glTF file, made by NTNU from the C-JOB CAD model, with parts grouped by SFI group. The full CAD model (Rhino and STEP) is in the Gunnerus Open Data Set.",
 "sarc-booklet": "SARC ship data and stability booklet: particulars, hydrostatics, cross curves, loading conditions, model definition. Preliminary.",
 "sarc-hull": "Hull surface from PIAS/Fairway, exported to IGES for CADMATIC.",
 "metadata": "Metadata of the original Gunnerus data set (NTNU).",
 "sarc-brochure": "SARC brochure on the PIAS software suite.",
 "sarc-hull-image": "Picture of the hull model in Fairway.",
 "sarc-hull-frames": "Frame list of the hull export (frame positions).",
 "sarc-hull-remarks": "Remarks on the conversion from Fairway to IGES (renamed components, limits of the IGES format).",
 "sarc-hull-config": "Import settings file for the hull IGES (CADMATIC).",
 "repository-guide": "Guide to this repository in PDF (Gaspar, 2026): open data repositories, the contents of this one, the website tabs, the value of real design and construction drawings, and the terms of use. For readers away from the computer and as a report appendix.",
 "door-case-report": "Companion document (Gaspar, 2026) to the Cases page: change management in ship design and construction, with a synthetic door case on R/V Gunnerus (door 304 moved 30 cm aft).",
}
EXTRA = [
 dict(id="sarc-brochure", title="PIAS brochure", kind="document", origin="SARC", project_doc_no="", path="sarc/docs/PIAS_brochure", formats="pdf", group="SARC"),
 dict(id="sarc-hull-image", title="Hull model in Fairway", kind="image", origin="SARC", project_doc_no="", path="sarc/hull/Gunnerus_hull_Fairway", formats="png", group="SARC"),
 dict(id="sarc-hull-frames", title="Hull frame list", kind="data", origin="SARC", project_doc_no="", path="sarc/hull/gunnerus.2CADMATIC.framelist", formats="txt", group="SARC"),
 dict(id="sarc-hull-remarks", title="IGES conversion remarks", kind="data", origin="SARC", project_doc_no="", path="sarc/hull/gunnerus.2CADMATIC.remarks", formats="txt", group="SARC"),
 dict(id="sarc-hull-config", title="Hull import settings", kind="data", origin="SARC", project_doc_no="", path="sarc/hull/gunnerus.2CADMATIC", formats="cfg", group="SARC"),
 dict(id="repository-guide", title="The Gunnerus Case: a guide to the open data repository", kind="document", origin="NTNU", project_doc_no="", path="docs/SEUS_Gunnerus_repository_guide", formats="pdf", group="Guides"),
 dict(id="door-case-report", title="Moving door 304: a change management case on R/V Gunnerus", kind="document", origin="NTNU", project_doc_no="", path="cases/door-case/SEUS_Gunnerus_door_case_report", formats="pdf", group="Cases"),
]

# Proposed classification (edit here, then rerun). lifecycle = folder in the document vault, sfi = SFI main groups, type = document type.
SFI = {"1": "Ship general", "2": "Hull", "4": "Ship equipment", "5": "Equipment for crew and passengers", "6": "Machinery main components", "7": "Systems for machinery main components", "8": "Ship common systems"}
LIFE = {"01": "01 Basic design", "02": "02 Statutory and class", "03": "03 Detail design and production", "04": "04 Specification and procurement", "05": "05 Reference material"}
ALL = "1 2 4 5 6 7 8"
CLASS = {  # id: (lifecycle, sfi main groups, document type)
 "ga-gunnerus": ("01", "1 2 4 5", "Drawing"), "lines-plan": ("01", "1 2", "Drawing"), "profile-and-plan": ("01", "1 2", "Drawing"),
 "tank-plan": ("01", "2 8", "Drawing"), "tank-arrangement": ("01", "2 8", "Drawing"), "weight-calculation": ("01", "1", "Calculation or report"),
 "freeboard-plan": ("02", "1 2", "Drawing"), "freeboard-calculation": ("02", "1", "Calculation or report"), "gt-nt": ("02", "1", "Calculation or report"),
 "draught-and-hullmarks": ("02", "2", "Drawing"), "safety-fire-zone-plan": ("02", "5", "Drawing"), "sarc-booklet": ("02", "1", "Calculation or report"),
 "midship-section": ("03", "2", "Drawing"), "shell-expansion": ("03", "2", "Drawing"), "construction-plan-deck-and-double-bottom": ("03", "2", "Drawing"),
 "construction-plan-longitudinal-section": ("03", "2", "Drawing"), "construction-plan-transverse-section": ("03", "2", "Drawing"),
 "engine-room-arrangement": ("03", "6 7 8", "Drawing"), "retractable-telescopic-divers-platform-arrangement": ("03", "4", "Drawing"),
 "model-3d": ("03", "1 2", "3D model"), "sarc-hull": ("03", "2", "3D model"), "sarc-hull-image": ("03", "2", "Image"),
 "sarc-hull-frames": ("03", "2", "Data file"), "sarc-hull-remarks": ("03", "2", "Data file"), "sarc-hull-config": ("03", "2", "Data file"),
 "specification": ("04", ALL, "Specification"), "list-main-equipment": ("04", ALL, "List or register"), "list-project-documents": ("04", "1", "List or register"),
 "metadata": ("05", "1", "Data file"), "sarc-brochure": ("05", "1", "Reference document"), "door-case-report": ("05", "1 5", "Calculation or report"), "repository-guide": ("05", "1", "Reference document"),
}
LICENCE = {}
EXT = {"dwg": "dwg", "dxf": "dxf", "pdf": "pdf", "xlsx": "xlsx", "xlsm": "xlsm", "igs": "igs", "png": "png", "txt": "txt", "cfg": "cfg", "json": "json", "7z": "7z", "glb": "glb"}

def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout

def pdfmeta(f):
    t = sh("pdfinfo", f); g = lambda k: (re.search(r"^%s:\s*(.*)$" % k, t, re.M) or [None, ""])[1].strip()
    m = re.search(r"Page size:\s*([\d.]+) x ([\d.]+) pts(?: \((\w+)\))?", t)
    out = {"pages": int(g("Pages") or 0)}
    if m:
        out["page_size"] = m.group(3) or "%.0f x %.0f mm" % (float(m.group(1)) / 72 * 25.4, float(m.group(2)) / 72 * 25.4)
    for k, key in (("Creator", "creator"), ("CreationDate", "created"), ("Author", "author")):
        if g(k): out[key] = g(k)
    return out

def dxfmeta(f):
    doc = ezdxf.readfile(f); ms = doc.modelspace(); h = doc.header
    n = collections.Counter(e.dxf.layer for e in ms)
    texts = []
    for e in ms:
        if e.dxftype() == "TEXT": texts.append(e.dxf.text)
        elif e.dxftype() == "MTEXT": texts.append(e.plain_text())
    texts = [t.replace("\n", " ").strip() for t in texts if t.strip()]
    based = next((t for t in texts if t.upper().startswith("BASED ON")), "")
    date = next((t for t in texts if re.match(r"DATE:", t, re.I)), "")
    mn, mx = h.get("$EXTMIN"), h.get("$EXTMAX")
    units = {0: "unitless", 1: "inches", 2: "feet", 4: "mm", 5: "cm", 6: "m"}.get(h.get("$INSUNITS"), str(h.get("$INSUNITS")))
    out = {"dxf_version": doc.dxfversion, "units": units, "layers": len(doc.layers), "entities": len(ms),
           "text_labels": len(texts), "blocks_inserted": sum(1 for e in ms if e.dxftype() == "INSERT"),
           "top_layers": [{"layer": k, "entities": v} for k, v in n.most_common(6)]}
    if mn and mx and units == "mm":
        out["extent_m"] = [round((mx[0] - mn[0]) / 1000, 1), round((mx[1] - mn[1]) / 1000, 1)]
    if based: out["based_on"] = re.sub(r"(?i)^based on dwg\.?\s*", "", based)
    if date:
        m = re.search(r"(\d\d)/(\d\d)/(\d{4})", date)
        if m: out["drawing_date"] = "%s-%s-%s" % (m.group(3), m.group(2), m.group(1))
    return out

def thumb(src, dst, page=1, w=800):
    tmp = "/tmp/_th"
    if src.endswith(".pdf"):
        subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-scale-to", str(w), "-png", "-singlefile", src, tmp], capture_output=True)
        src = tmp + ".png"
    if not os.path.exists(src): return False
    im = Image.open(src).convert("RGB"); im.thumbnail((w, w))
    im.save(dst, "WEBP", quality=72); return True

def iges(f):
    c = collections.Counter()
    for ln in open(f, errors="replace"):
        if len(ln) > 72 and ln[72] == "D" and int(ln[73:80] or 0) % 2 == 1:
            c[ln[:8].strip()] += 1
    names = {"128": "B-spline surfaces", "126": "B-spline curves", "144": "trimmed surfaces", "142": "curves on surface", "110": "lines", "124": "transformation matrices", "406": "properties"}
    return {"entity_types": [{"type": k, "name": names.get(k, "entity type " + k), "count": v} for k, v in c.most_common(6)]}

def sarc_booklet():
    f = P("sarc", "docs", "Gunnerus_ship_data_booklet_SARC_4353.5.pdf")
    txt = sh("pdftotext", "-layout", f, "-")
    part = {}
    m = re.search(r"2\.1\.\s+SHIP DATA(.*?)2\.2\.", txt, re.S)
    if m:
        for ln in m.group(1).splitlines():
            r = re.match(r"^(\S.*?)\s{2,}(\S.*?)\s{2,}(-|m)\s*$", ln)
            if r: part[r.group(1).strip()] = (r.group(2).strip() + (" m" if r.group(3) == "m" else ""))
    if part.get("Owner", "").endswith(" of"): part["Owner"] += " Science and Technology"
    m = re.search(r"5\.1\.\s+MAIN DIMENSIONS(.*?)The vessel is", txt, re.S)
    model = {}
    if m:
        for ln in m.group(1).splitlines():
            r = re.match(r"^(.*?)\s*:\s+([\d.]+)\s*(m)?\s*$", ln)
            if r: model[r.group(1).strip()] = r.group(2) + (" m" if r.group(3) else "")
    parts = re.split(r"\n(?=4\.\d\.\s+LOADING CONDITION)", txt)
    lcs = []
    for s in parts[1:]:
        title = re.match(r"4\.(\d)\.\s+LOADING CONDITION\s*:\s*(.*)", s)
        end = s.find("\n5.")
        s = s[:end] if end > 0 else s
        def num(rx):
            r = re.search(rx, s); return float(r.group(1)) if r else None
        tot = re.search(r"^TOTAL\s+-\s+-\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+([\d.]+)", s, re.M)
        lc = {"no": "4." + title.group(1), "condition": title.group(2).strip().capitalize()}
        if tot: lc.update(weight_t=float(tot.group(1)), vcg_m=float(tot.group(2)), lcg_m=float(tot.group(3)), tcg_m=float(tot.group(4)))
        for k, rx in (("draft_mean_m", r"Draft mean \(Lpp/2\)\s+([\d.]+)"), ("trim_m", r"\n\s*Trim\s+(-?[\d.]+) m"), ("gm_solid_m", r"GM solid\s+([\d.]+)"), ("gm_liquid_m", r"G'M liquid\s+([\d.]+)"), ("vcg_corrected_m", r"VCG'\s+([\d.]+) m")):
            v = num(rx)
            if v is not None: lc[k] = v
        lcs.append(lc)
    toc = []
    body = txt.split("TABLE OF CONTENTS", 1)[1].split("ABBREVIATIONS AND UNITS", 1)[0]
    for r in re.finditer(r"^\s*(\d+(?:\.\d+)*)\.\s+(.+?)\s*\.{4,}\s*(\d+)\s*$", body, re.M):
        if r.group(1).count(".") <= 1:
            toc.append({"section": r.group(1), "title": re.sub(r"\s+", " ", r.group(2)), "booklet_page": int(r.group(3))})
    return {"particulars": part, "model_main_dimensions": model, "loading_conditions": lcs, "sections": toc}

docs = [dict(d) for d in D["documents"]] + [dict(e) for e in EXTRA]
disc = D["discrepancies"]
by_id = {d["id"]: d for d in docs}
sarc = sarc_booklet()
cat = []
for d in docs:
    base = P(d["path"]); files = []
    for ext in d["formats"].replace("(", " ").replace(")", " ").replace(",", " ").split():
        e = EXT.get(ext)
        if not e or e in ("7z", "dxf"): continue   # DXF exports are not part of this edition (DWG and PDF are)
        f = base + "." + e
        if os.path.exists(f): files.append({"format": e, "path": d["path"] + "." + e, "bytes": os.path.getsize(f)})
    rev = re.search(r"Rev(\d+)", d["path"])
    r = {"id": d["id"], "title": d["title"], "kind": d["kind"], "origin": d["origin"], "document_no": d.get("project_doc_no", ""),
         "revision": ("Rev" + rev.group(1)) if rev else "", "description": DESC.get(d["id"], ""), "group": d.get("group", ""),
         "licence": LICENCE.get(d["id"], "CC BY-NC 4.0"), "files": files}
    lc, sg, ty = CLASS[d["id"]]
    r["lifecycle"] = LIFE[lc]; r["doc_type"] = ty; r["sfi"] = [{"code": c, "name": SFI[c]} for c in sg.split()]; r["classification_note"] = "proposed"
    pdf = next((x for x in files if x["format"] == "pdf"), None)
    dxf = base + ".dxf" if os.path.exists(base + ".dxf") else None   # read when a DXF export is at hand (e.g. the Gunnerus Open Data Set)
    if pdf: r["pdf"] = pdfmeta(P(pdf["path"]))
    if dxf: r["cad"] = dxfmeta(dxf)
    elif os.path.exists(P("metadata/documents/" + d["id"] + ".json")):   # otherwise keep the CAD details recorded earlier
        old = json.load(open(P("metadata/documents/" + d["id"] + ".json")))
        if "cad" in old: r["cad"] = old["cad"]
    if d["id"] == "sarc-hull": r["iges"] = iges(P("sarc/hull/gunnerus.2CADMATIC.igs"))
    if d["id"] == "sarc-hull-frames": r["frames_listed"] = len([l for l in open(P(d["path"] + ".txt")) if l.strip()])
    if d["id"] == "sarc-booklet": r["sarc"] = sarc
    if d["id"] == "sarc-brochure": pass
    # thumbnail
    tpath = P("pages", "assets", "thumbs", d["id"] + ".webp"); src = None
    if pdf: src = P(pdf["path"])
    if d["id"] == "sarc-hull-image": src = P("sarc/hull/Gunnerus_hull_Fairway.png")
    if d["id"] == "sarc-hull": src = P("sarc/hull/Gunnerus_hull_Fairway.png")
    page = 2 if d["id"] == "sarc-booklet" else 1
    r["preview"] = {"thumb": "assets/thumbs/%s.webp" % d["id"] if src and thumb(src, tpath, page) else None, "view": d["id"] if d["id"] in VIEWS else None}
    # links to compiled data
    eq = [e for e in D["equipment"] if d["id"] in [x.strip() for x in e.get("shown_on", "").split(",")]]
    key = os.path.basename(d["path"])
    links = {"equipment_items": len(eq)}
    links["tanks"] = sum(1 for t in D["tanks"] if key in t["source"])
    links["openings"] = sum(1 for o in D["openings"] if key in o["source"])
    links["engine_room_items"] = sum(1 for o in D["engine_room_equipment"] if key in o["source"])
    if d["id"] == "sarc-booklet": links["tanks_matched_to_cjob"] = sum(1 for t in D["tanks"] if t.get("sarc_tank"))
    links["differences"] = sum(1 for x in disc if d["title"].lower() in x["sources"].lower() or key.lower() in x["sources"].lower())
    r["links"] = {k: v for k, v in links.items() if v}
    r["lines_of_note"] = []
    cat.append(r)
    json.dump(r, open(P("metadata", "documents", d["id"] + ".json"), "w"), indent=1, ensure_ascii=False)

# notes on internal differences of the SARC booklet
sarc["notes"] = ["Moulded depth is 4.137 m in section 2.1 and 4.050 m in section 5.1; the C-JOB drawings give 4.287 m. All values are kept as given.",
                 "Loading conditions 4.5 and 4.6 carry the same title in the booklet.",
                 "Booklet page numbers (Page n of 76) differ from the PDF page numbers: the PDF has an added notice page and a cover."]
out = {"classification": {"lifecycle": LIFE, "sfi": SFI, "note": "Proposed by SEUS for browsing; not part of the source documents."}, "generated_by": "data/tools/build_metadata.py", "date": datetime.date.today().isoformat(), "licence": "CC BY-NC 4.0",
       "summary": {"documents": len(cat), "with_thumbnail": sum(1 for c in cat if c["preview"]["thumb"]), "with_layered_view": sum(1 for c in cat if c["preview"]["view"]),
                   "by_origin": dict(collections.Counter(c["origin"] for c in cat)), "files": sum(len(c["files"]) for c in cat), "bytes": sum(f["bytes"] or 0 for c in cat for f in c["files"])},
       "documents": cat, "sarc": sarc}
json.dump(out, open(P("metadata", "catalogue.json"), "w"), indent=1, ensure_ascii=False)
with open(P("data", "document_metadata.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["id", "title", "kind", "origin", "document_no", "revision", "lifecycle", "doc_type", "sfi_main_groups", "drawing_date", "based_on", "pdf_pages", "pdf_page_size", "cad_layers", "cad_entities", "cad_text_labels", "extent_m", "formats", "total_bytes", "description"])
    for c in cat:
        cad = c.get("cad", {}); pdf = c.get("pdf", {})
        w.writerow([c["id"], c["title"], c["kind"], c["origin"], c["document_no"], c["revision"], c["lifecycle"], c["doc_type"], " ".join(x["code"] for x in c["sfi"]), cad.get("drawing_date", ""), cad.get("based_on", ""), pdf.get("pages", ""), pdf.get("page_size", ""), cad.get("layers", ""), cad.get("entities", ""), cad.get("text_labels", ""), "x".join(map(str, cad.get("extent_m", []))), " ".join(x["format"] for x in c["files"]), sum(x["bytes"] or 0 for x in c["files"]), c["description"]])
print(json.dumps(out["summary"], indent=1))
