#!/usr/bin/env python3
"""Turn the DXF drawings into layered SVG views for views.html.

Run from a folder that holds the DXF files in the paths listed in VIEWS:
    python3 tools/build_views.py      (needs: pip install ezdxf)

The DXF files are not in this repository. Take them from the Gunnerus Open Data Set
(https://github.com/shiplab/gunnerus), or convert the DWG files here with the ODA File Converter.

Writes assets/views/<slug>.svg (one <g> per DXF layer) and assets/views/views.json.
Nothing is redrawn by hand: every line, arc, text and solid comes from the DXF, and block
inserts are exploded. HATCH fills and POINTs are left out. The general arrangement, freeboard
and fire zone views are 5-7 MB as SVG, about 1-1.5 MB when compressed in transfer.
"""
import json, math, os, re, sys
import ezdxf
from ezdxf import path as ep
from ezdxf.colors import aci2rgb
from ezdxf.disassemble import recursive_decompose

ROOT = os.getcwd()
OUT = os.path.join(ROOT, "assets", "views")

VIEWS = [  # slug, title, dxf path, what it shows
    ("ga-gunnerus", "General arrangement", "polarkonsult/GA Gunnerus Rev1.dxf", "The polarkonsult general arrangement: profiles, sections and decks. The % rev layers hold the revision marks."),
    ("freeboard-plan", "Freeboard plan", "extended/CJOB/Freeboard Plan Rev0.dxf", "Openings, vents, freeing ports and discharges that bear on the freeboard, with the main particulars."),
    ("safety-fire-zone-plan", "Safety and fire zone plan", "extended/CJOB/Safety Fire Zone Plan Rev0.dxf", "Fire protection, fire-fighting and lifesaving equipment, detectors and emergency stops, labelled in English and Norwegian."),
    ("construction-plan-deck-and-double-bottom", "Construction plan, deck and double bottom", "extended/CJOB/Construction Plan Deck and Double Bottom Rev0.dxf", "Plating, longitudinals and floors of the decks and the double bottom."),
    ("construction-plan-longitudinal-section", "Construction plan, longitudinal section", "extended/CJOB/Construction Plan Longitudinal Section Rev0.dxf", "Girders, bulkheads and deck structure in profile."),
    ("construction-plan-transverse-section", "Construction plan, transverse section", "extended/CJOB/Construction Plan Transverse Section Rev0.dxf", "Frames, beams and stiffeners in the transverse sections."),
    ("midship-section", "Midship section", "polarkonsult/Midship Section Rev0.dxf", "The original polarkonsult midship section."),
    ("shell-expansion", "Shell expansion", "polarkonsult/Shell Expansion Rev0.dxf", "Shell plating laid out flat, with openings."),
    ("tank-arrangement", "Tank arrangement", "extended/CJOB/Tank Arrangement Rev0.dxf", "Tanks and compartments with the capacity table."),
    ("engine-room-arrangement", "Engine room arrangement", "extended/CJOB/Engine Room Arrangement Rev0.dxf", "Machinery layout with the numbered equipment table."),
]
GEOM = {"LINE", "LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"}


def clean(t):
    t = re.sub(r"\\[A-Za-z][^;]*;|[{}]", "", t)
    t = t.replace("\\P", " ").replace("^I", " ").replace("^J", " ").replace("%%c", "Ø").replace("%%C", "Ø").replace("%%d", "°").replace("%%p", "±")
    return re.sub(r"\s+", " ", t).strip()


def hexcol(aci):
    r, g, b = aci2rgb(abs(aci))
    if (r, g, b) in ((255, 255, 255), (0, 0, 0)) or abs(aci) == 7:
        return "currentColor"
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    if lum > 0.55:  # bright CAD colours (yellow, cyan, green) are unreadable on white paper
        k = 0.5 / lum
        r, g, b = int(r * k), int(g * k), int(b * k)
    return "#%02x%02x%02x" % (r, g, b)


def convert(slug, title, rel, note):
    doc = ezdxf.readfile(os.path.join(ROOT, rel))
    msp = doc.modelspace()
    lay = {}
    polys, texts, solids = {}, {}, {}
    xs, ys = [], []
    rects, pp = [], []

    def col(e):
        l = e.dxf.layer
        if l not in lay:
            try:
                lay[l] = hexcol(doc.layers.get(l).color)
            except Exception:
                lay[l] = "currentColor"
        return l

    for e in recursive_decompose(msp):
        t = e.dxftype()
        try:
            if t in GEOM:
                l = col(e)
                p = ep.make_path(e)
                for sub in p.sub_paths():
                    pts = [(v.x, v.y) for v in sub.flattening(40, segments=6)]
                    if len(pts) < 2:
                        continue
                    polys.setdefault(l, []).append(pts)
                    if 4 <= len(pts) <= 5:
                        px, py = [q[0] for q in pts], [q[1] for q in pts]
                        bw, bh = max(px) - min(px), max(py) - min(py)
                        if bw > 0 and bh > 0 and 1.15 < bw / bh < 2.0 and sum(abs(q[0] - min(px)) < 1 or abs(q[0] - max(px)) < 1 for q in pts) == len(pts):
                            rects.append((bw * bh, min(px), max(px), min(py), max(py)))
                    pp += pts[::max(1, len(pts) // 8)]
                    xs += [q[0] for q in pts[::max(1, len(pts) // 8)]]
                    ys += [q[1] for q in pts[::max(1, len(pts) // 8)]]
            elif t == "SOLID":
                l = col(e)
                v = [e.dxf.vtx0, e.dxf.vtx1, e.dxf.vtx3, e.dxf.vtx2]
                solids.setdefault(l, []).append([(a.x, a.y) for a in v])
            elif t in ("TEXT", "MTEXT"):
                l = col(e)
                s = clean(e.dxf.text if t == "TEXT" else e.text)
                if not s:
                    continue
                h = e.dxf.height if t == "TEXT" else e.dxf.char_height
                rot = e.dxf.rotation if e.dxf.hasattr("rotation") else 0
                ins = e.dxf.insert
                texts.setdefault(l, []).append((ins.x, ins.y, h or 100, rot, s))
        except Exception:
            continue
    if not xs:
        return None
    xs.sort(); ys.sort()
    lo = lambda a: a[int(len(a) * 0.003)]
    hi = lambda a: a[min(len(a) - 1, int(len(a) * 0.997))]
    x0, x1, y0, y1 = lo(xs), hi(xs), lo(ys), hi(ys)
    # Main cluster of the drawing: stray objects far from the sheet are left out of the view.
    N = 100
    gx0, gx1, gy0, gy1 = xs[0], xs[-1], ys[0], ys[-1]
    cw, ch = (gx1 - gx0) / N or 1, (gy1 - gy0) / N or 1
    cells = {}
    for x, y in pp:
        cells.setdefault((min(N - 1, int((x - gx0) / cw)), min(N - 1, int((y - gy0) / ch))), []).append((x, y))
    seed = max(cells, key=lambda k: len(cells[k]))
    seen, stack = {seed}, [seed]
    while stack:
        cx, cy = stack.pop()
        for dx in range(-7, 8):
            for dy in range(-7, 8):
                k = (cx + dx, cy + dy)
                if k in cells and k not in seen:
                    seen.add(k)
                    stack.append(k)
    cl = [q for k in seen for q in cells[k]]
    x0, x1 = min(q[0] for q in cl), max(q[0] for q in cl)
    y0, y1 = min(q[1] for q in cl), max(q[1] for q in cl)
    padx, pady = (x1 - x0) * 0.02, (y1 - y0) * 0.02
    x0, x1, y0, y1 = x0 - padx, x1 + padx, y0 - pady, y1 + pady
    inside = lambda x, y: x0 <= x <= x1 and y0 <= y <= y1
    parts = []
    meta = []
    names = sorted(set(polys) | set(texts) | set(solids))
    for l in names:
        g = [f'<g data-layer="{l}" fill="none" stroke="{lay[l]}" stroke-width="1" vector-effect="non-scaling-stroke">']
        d = []
        n = 0
        for pts in polys.get(l, []):
            if not any(inside(x, y) for x, y in pts[:: max(1, len(pts) // 4)] + [pts[-1]]):
                continue
            d.append("M" + "L".join(f"{x:.0f} {-y:.0f}" for x, y in pts))
            n += 1
        if d:
            g.append('<path vector-effect="non-scaling-stroke" d="' + "".join(d) + '"/>')
        for q in solids.get(l, []):
            if inside(*q[0]):
                g.append(f'<path fill="{lay[l]}" stroke="none" d="M' + "L".join(f"{x:.0f} {-y:.0f}" for x, y in q) + 'Z"/>')
        nt = 0
        for x, y, h, rot, s in texts.get(l, []):
            if not inside(x, y):
                continue
            s = s.replace("&", "&amp;").replace("<", "&lt;")
            r = f" rotate({-rot:.0f})" if rot else ""
            g.append(f'<text transform="translate({x:.0f} {-y:.0f}){r}" font-size="{max(h,30):.0f}" fill="{lay[l]}" stroke="none">{s}</text>')
            nt += 1
        if n or nt or solids.get(l):
            g.append("</g>")
            parts.append("".join(g))
            meta.append(dict(name=l, color=lay[l], paths=n, texts=nt))
    w, h = x1 - x0, y1 - y0
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {-y1:.0f} {w:.0f} {h:.0f}" '
           f'font-family="Arial,Helvetica,sans-serif">' + "".join(parts) + "</svg>")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, slug + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    return dict(slug=slug, title=title, note=note, source=rel, width=round(w), height=round(h),
                layers=sorted(meta, key=lambda m: -(m["paths"] + m["texts"])), bytes=len(svg.encode("utf-8")))


def main():
    out = []
    for v in VIEWS:
        try:
            r = convert(*v)
        except Exception as ex:
            print("skip", v[0], ex)
            continue
        if r:
            out.append(r)
            print(f'{r["slug"]:48s} {r["bytes"]/1e3:7.0f} kB  {len(r["layers"])} layers')
    json.dump(out, open(os.path.join(OUT, "views.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    sys.exit(main())
