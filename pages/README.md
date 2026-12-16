# Showcase page

Source for the GitHub Pages site that presents this repository, <https://seus-project.github.io/gunnerus-case/>. It is deployed by [`.github/workflows/pages.yml`](../.github/workflows/pages.yml), which assembles the site from these places:

| Site path | Copied from |
| --- | --- |
| `/` (pages, thumbnails, logo) | this folder, `pages/` |
| `/metadata/gunnerus_metadata.json` | [`metadata/gunnerus_metadata.json`](../metadata/README.md) |
| `/assets/gunnerus.glb`, `/assets/gunnerus-parts.json` | [`derived/3d/`](../derived/README.md) |
| `/assets/cases.json` | [`cases/cases.json`](../cases/README.md) |

## Files in this folder

| Path | Contents |
| --- | --- |
| `index.html` | Overview: GA profile, main particulars, drawing gallery, shipbuilding data, SEUS cases, documents, GA metadata, discrepancies, credits and citation. The 3D model is only on `explorer.html`. |
| `explorer.html` | The ship explorer: pick a part of the 3D model to see its equipment-list items, specification lines, drawings, GA metadata and weight group; a *Coverage* view lists all 127 items of the C-JOB list of main equipment and where each appears. Links such as `explorer.html#part=part03` or `#item=72` open a part or item directly. |
| `assets/explorer/explorer.json` | The cross-reference index behind the explorer (about 60 kB). Made by `tools/build_explorer_data.py` from files in this repository; rerun it when the drawings, documents, metadata or 3D parts change. |
| `documents.html` | Data explorer: documents (browse by lifecycle folder, document type, SFI group or origin, with thumbnails and metadata) and the shipbuilding data tables (tanks, equipment, engine room, openings, differences), with CSV downloads. Reads `assets/catalogue.json` and `assets/data.json`. Links: `#doc=<id>`, `#tanks`, `#equipment:<no>`, `#differences`. |
| `door-case.html` | Door case: door 304 moves 30 cm aft, with a step-by-step simulation of a synthetic change. |
| `sarc.html` | SARC case: PIAS hull for CADMATIC, ship data booklet, particulars and loading conditions, SARC and PIAS. Reads nothing; built from `metadata/catalogue.json`. |
| `views.html` | Layered views of the construction drawings, tank arrangement, engine room and shell expansion, with layer switches, label search and zoom. Reads `assets/views/*.svg`. |
| `assets/views/` | The SVG views and `views.json`, made by `tools/build_views.py` from the DXF exports of the drawings (in the Gunnerus Open Data Set). |
| `assets/page.css` | Shared styles of the site pages. |
| `tools/build_views.py` | Converts DXF drawings to layered SVG (needs `ezdxf`). The freeboard, fire zone and general arrangement drawings are too heavy and are left out. |
| `tools/build_explorer_data.py` | Builds `assets/explorer/explorer.json`. Needs `pdftotext` (poppler). Explains how each kind of link is made; the keyword patterns for drawing labels and the hand-made links are at the top of the script. |
| `assets/cases/*.webp` | Thumbnails of the SEUS cases, one per case, named in `cases/cases.json` (`thumb`). About 1200 px wide. |
| `assets/thumbs/*.webp` | First-sheet previews of the 15 drawings, rendered from the PDFs and trimmed. |
| `assets/ntnu-logo.svg` | NTNU logo (colour, horizontal). |
| `assets/img/eu-cofunded.svg` | "Co-funded by the European Union" emblem for the footer. Replace with the official file from the EU visual identity pack if preferred. |

The 3D model is kept in [`derived/`](../derived/README.md), not here, so there is only one copy.

## Adding a case to the page

Add the case folder and an entry in [`cases/cases.json`](../cases/cases.json), and put its thumbnail in `assets/cases/`. The *SEUS cases* section reads the list; no change to `index.html` is needed.

## Local preview

Serve the repository root and open `/pages/`:

```sh
python3 -m http.server 8000   # then http://localhost:8000/pages/
```

When a file is not next to the page, the page falls back to the repository copy: `../derived/3d/gunnerus.glb` for the 3D model, `../metadata/` for the metadata and `../cases/cases.json` for the case list.
