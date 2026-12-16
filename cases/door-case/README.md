# Door case: door 304 moves 30 cm aft

A teaching case on R/V Gunnerus. One owner request during detail design is followed through every document it touches: an open issue, revised and released drawings, a new part in the bill of materials and a stability check. The steps are one possible way to handle such a change.

> **Synthetic case data.** The project, document numbers, revisions, dates, issue and part records are a mock-up made for teaching. They do not describe changes made to R/V Gunnerus, they do not reflect the complexity of a real change process, and they do not show how the software tools developed in SEUS are used or what they can do. The drawing geometry comes from the Gunnerus drawings in this repository; the shelf position is illustrative.

**Case page:** [`pages/door-case.html`](../../pages/door-case.html), on the website under *Cases*, with a step-by-step simulation of the change.

**Companion document:** [`SEUS_Gunnerus_door_case_report.pdf`](SEUS_Gunnerus_door_case_report.pdf), *Moving door 304: a change management case on R/V Gunnerus* (Gaspar, 2026), 23 pages. It writes the page out in full, places the case in the multi-structure PLM data model, and compares change handling with separate tools and with a central PLM.

## Case data

| Item | Value |
| --- | --- |
| Mock-up project | P000007 Test Gunnerus |
| Change | Door 304, A-deck, 30 cm aft, for a new galley shelf |
| Open issue | ISS00000095 "Door 304 to be moved 30cm AFT", category Correction, engineering department, linked to door plan D000071 |
| Revised drawings | Door plan D000071 rev. a and A-deck accommodation arrangement D000073 rev. a, released 17 June 2024; rev. 0 obsolete |
| New part | 001228 Door magnet, single part in the engineering BOM, SFI 512, Development / Draft until the supplier is chosen; keywords #Adoor, #Magnet |
| Fire and safety plan | D000080 rev. a, released 19 June 2024; rev. 0 obsolete |
| Stability | Stability model D000090 rev. a: door opening and compartment connections moved, intact and damage stability recomputed, no change in results |

## Change sequence

1. Project baseline: documents with PDF and DWG, category, keywords and SFI class; statuses Draft → Review → Released, previous revision Obsolete.
2. Owner request: new galley shelf, door 304 moves 30 cm aft.
3. Open issue ISS00000095 linked to the door plan.
4. Revision a of the door plan and the A-deck arrangement, Draft → Review.
5. Release on 17 June 2024; revision 0 set to Obsolete.
6. Door magnet added as part 001228, SFI 512.
7. Fire and safety plan revised and released, 19 June 2024.
8. Stability check: new revision of the stability model, results compared.

The named document states follow general PLM practice and are not taken from a specific tool.

## Task dependencies (accommodation arrangement)

| Predecessor | Relation | Reason |
| --- | --- | --- |
| General arrangement | SS | Concept-design GA is enough to start |
| Steel structure drawings | SS | Cut-outs and stiffener positions are agreed together |
| Structural fire integrity | FS | Walls and ceilings depend on the fire class |
| Door plan | FS | Size, opening direction and fire class approved first |

FS: finish–start. SS: start–start.

## Sources

Based on the Gunnerus door case developed by Jisang Ha (NTNU) and the door case training material prepared by Inguna Strazdina (NTNU) within SEUS. The data model follows Stade, D., Idjen, M. and Brandenburg, E. (2025), *Multi-structure product data management in ship design*, COMPIT 2025.

## Citation and licence

Cite the case as Ha, J. & Gaspar, H. M. (2026), *Gunnerus Case*, NTNU (see the [main README](../../README.md)), and the companion document as Gaspar, H. M. (2026), *Moving door 304: a change management case on R/V Gunnerus*, NTNU, Ålesund. CC BY-NC 4.0.

*Part of the Gunnerus repository, co-funded by the European Union through the SEUS project, Horizon Europe grant agreement No 101096224.*
