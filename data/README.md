# Shipbuilding data

The Gunnerus drawings and documents compiled into plain tables, so that tanks, equipment, openings and documents can be searched, compared and loaded into other tools (CADMATIC, CONTACT Elements, PIAS, spreadsheets) without reading the drawings by eye. The tables are the data behind the *Shipbuilding data* page of the website.

> The numbers are copied from the drawings and documents in this repository. They are preliminary, they have not been checked against the real vessel, and they must not be used for construction, operation or any regulatory or safety-critical purpose. Rows where sources disagree are listed in `discrepancies.csv`.

| File | Rows | What it holds | Source |
| --- | --- | --- | --- |
| [`tanks.csv`](tanks.csv) | 24 | Tanks and compartments with frames, net volume and mass from the C-JOB tank arrangement, matched to the SARC booklet volumes and centres of gravity. Column `match` says how a tank was matched; `sarc_over_cjob` is the volume ratio. | Tank arrangement (C-JOB), [`sarc/docs`](../sarc/README.md) |
| [`equipment.csv`](equipment.csv) | 127 | The list of main equipment with its group, quantity, the matching line in the specification, and the drawings where the equipment is labelled. | `extended/CJOB/docs/List of Main Equipment Rev0.pdf`, specification, drawing text |
| [`engine_room_equipment.csv`](engine_room_equipment.csv) | 43 | The equipment table on the engine room arrangement, with the matching line of the main list where the names agree (`name_match` is `exact` or `approximate`; check approximate ones by hand). | Engine room arrangement (C-JOB) |
| [`openings.csv`](openings.csv) | 56 | The freeboard schedules: air pipes, windows and scuttles, doors, ventilators, hatches and freeing ports. | Freeboard plan (C-JOB) |
| [`documents.csv`](documents.csv) | 25 | One register for every drawing, document, model and data file: origin, project document number, path, formats, licence, SFI-based group. | this repository |
| [`discrepancies.csv`](discrepancies.csv) | 13 | Places where two sources disagree: tank volumes and totals, moulded depth, engine rating, duplicated list entries, and the known issues from the main README. | all of the above |
| [`shipbuilding_data.json`](shipbuilding_data.json) | | All tables in one file. | |

## Things to know

- **Tank volumes.** C-JOB gives net volumes, SARC the modelled volumes. Most tanks agree within 3 %. The fresh water tank No 5 does not: 11.14 m³ against 18.659 m³. The new fuel oil tanks differ by 5 % (8.0 against 8.408 m³).
- **Matching.** Tanks are matched by number and side. The new fuel oil tanks are taken as SARC tanks 15 and the new grey and black water tanks as SARC tanks 14; this is an inference from position and volume, and the `match` column says so. Equipment names are matched automatically.
- **Dry spaces.** The cargo hold and the dry tank are in the C-JOB table but not in the SARC tank list, which only has liquid tanks.
- **Windows.** The window schedule has columns for toggles and hinges whose headings are hard to read from the drawing. They are kept as a remark, not as separate columns.
- **Frames.** Frame ranges such as `32...40` are as written on the drawing; letters (A to I) are the sub-frames amidships.

## Rebuild

```bash
pip install ezdxf        # and poppler (pdftotext) for the SARC volumes
python3 data/tools/build_shipbuilding_data.py
python3 data/tools/build_metadata.py   # metadata catalogue, thumbnails and document_metadata.csv
```

The script reads the DXF exports of the drawings, which are in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus) and not in this repository; copy them next to the DWG files before rebuilding. It also reads the explorer data (`pages/assets/explorer/explorer.json`) and the SARC booklet, and rewrites everything in this folder.

## Licence

CC BY-NC 4.0, like the rest of this repository. Credit C-JOB, NTNU, SARC and polarkonsult as described in the main README.

## document_metadata.csv

One row per document: number, revision, drawing date, PDF pages and size, CAD layers, entities, labels and extent, formats, total size and a one-line description. The full records are in `metadata/catalogue.json`.
