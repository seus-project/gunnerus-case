# Website files

The website <https://seus-project.github.io/gunnerus-case/> is served by GitHub Pages straight from the root of this repository (Settings > Pages > Build and deployment > Deploy from a branch: `main`, folder `/ (root)`). There is no build step: the pages in the root read the data files where they are in the repository. `.nojekyll` in the root tells GitHub Pages to serve the files as they are.

## Pages (repository root)

| Page | Contents | Reads |
| --- | --- | --- |
| `index.html` | Overview: GA profile, main particulars, drawing gallery, shipbuilding data, SEUS cases, documents, GA metadata, discrepancies, credits and citation. | `metadata/gunnerus_metadata.json`, `cases/cases.json` |
| `documents.html` | Data explorer: documents by lifecycle folder, document type, SFI group or origin, with thumbnails and metadata, and the data tables (tanks, equipment, engine room, openings, differences) with CSV downloads. Links: `#doc=<id>`, `#tanks`, `#equipment:<no>`, `#differences`. | `metadata/catalogue.json`, `data/shipbuilding_data.json` |
| `door-case.html` | Cases: change management and the door case, with a step-by-step simulation of a synthetic change. | `cases/door-case/SEUS_Gunnerus_door_case_report.pdf` (link) |
| `sarc.html` | Stability: hull model and preliminary ship data and stability booklet. | nothing; built from `metadata/catalogue.json` |
| `explorer.html` | 3D explorer: pick a part of the 3D model to see its equipment, specification lines, drawings, GA metadata and weight group. Links such as `explorer.html#part=part03` or `#item=72` open a part or item directly. | `derived/3d/gunnerus.glb`, `assets/explorer/explorer.json` |
| `views.html` | 2D CAD: layered views of ten drawings (general arrangement, construction plans, midship section, shell expansion, tank arrangement, engine room, freeboard plan, fire zone plan), with layer switches, label search and zoom. | `assets/views/` |

## Files in this folder

| Path | Contents |
| --- | --- |
| `explorer/explorer.json` | The cross-reference index behind the 3D explorer (about 60 kB), made by `tools/build_explorer_data.py`. |
| `views/` | The SVG views and `views.json`, made by `tools/build_views.py` from the DXF exports of the drawings (in the Gunnerus Open Data Set). |
| `thumbs/*.webp` | Previews of the documents, made by `data/tools/build_metadata.py` from the PDFs. |
| `cases/*.webp` | Thumbnails of the cases, one per case, named in `cases/cases.json` (`thumb`). About 1200 px wide. |
| `page.css`, `seus.css` | Styles of the pages. |
| `ga-profile.webp`, `cad-2d.webp`, `model-3d.webp`, `sarc-hull.webp` | Images on the Overview. |
| `ntnu-logo.svg`, `img/` | Logos, and the "Co-funded by the European Union" emblem for the footer. |

The scripts that make these files are in [`tools/`](../tools/) and [`data/tools/`](../data/tools/). The views and the explorer index need the DXF exports of the drawings, which are in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus); copy them next to the DWG files before rerunning.

## Adding a case to the website

Add the case folder and an entry in [`cases/cases.json`](../cases/cases.json), and put its thumbnail in `assets/cases/`. The Overview reads the list; no change to `index.html` is needed.

## Local preview

Serve the repository root and open it in a browser:

```sh
python3 -m http.server 8000   # then http://localhost:8000/
```
