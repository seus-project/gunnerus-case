# Gunnerus Case

**The design and construction material of the research vessel R/V Gunnerus, published openly for research and teaching: production drawings, a 3D model, engineering documents, a stability model, data tables, metadata, and teaching cases built on them.**

[![Website](https://img.shields.io/badge/website-Gunnerus%20Case-a85c17.svg)](https://seus-project.github.io/gunnerus-case/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25335414.svg)](https://doi.org/10.5281/zenodo.25335414)
[![Licence: CC BY-NC 4.0](https://img.shields.io/badge/licence-CC%20BY--NC%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)

**Website: <https://seus-project.github.io/gunnerus-case/>**, no software needed. Six tabs: Overview, Data explorer, Cases, Stability, 3D explorer and 2D CAD.

| At a glance | |
| --- | --- |
| Drawings | 15 production drawings, each as DWG and A0 PDF |
| 3D model | Hull and superstructure as a light glTF (3.5 MB) in [`derived/`](derived/README.md); the full CAD model (Rhino, STEP, 1.1 GB) stays in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus) |
| Documents | Weight, tonnage and freeboard calculations, specification, equipment and document lists |
| Stability | Outer hull model and a preliminary ship data and stability booklet in [`sarc/`](sarc/README.md) |
| Data | Tanks, equipment, openings and documents as CSV and JSON in [`data/`](data/README.md), with the places where sources disagree |
| Metadata | One record per document, and the general arrangement as structured data, in [`metadata/`](metadata/README.md) |
| Cases | [`cases/`](cases/README.md): the door case, one synthetic change followed step by step |
| Guides | [`docs/`](docs/SEUS_Gunnerus_repository_guide.pdf): repository guide in PDF, for readers away from the computer or as a report appendix |
| Licence | CC BY-NC 4.0 |

## Purpose

This repository is part of [SEUS (Smart European Shipbuilding)](https://seus-project.eu/), a Horizon Europe project, grant agreement No 101096224, coordinated by NTNU, that develops an integrated digital platform for European shipyards. Developing and testing such tools needs complete, real ship data, and the design and construction material of a vessel is normally proprietary. NTNU owns and operates R/V Gunnerus and holds her drawings, so one real ship can be shown in full.

It is the SEUS edition of the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus) by NTNU Shiplab. It keeps the drawings, the 3D model, the engineering documents and the metadata, leaves out the operational data measured at sea, and adds the stability material, the data tables, the website and the cases. It is published as an open case for:

- research on ship design, digital ship models and digital shipbuilding tools
- teaching and student projects
- benchmarking, validation and reproducible experiments
- testing CAD, PLM and exchange formats on a complete vessel

Everything published here traces back to drawings by the vessel's designer, **polarkonsult**. Some sheets are polarkonsult originals; others are derivative works by **C-JOB** and NTNU. The hull model and stability booklet are by **SARC**. All of it is published by **NTNU**, with the aim of serving maritime research and education while keeping polarkonsult's commercial interests intact (see [Licence](#licence)).

## Documents in PDF

| Document | Content |
| --- | --- |
| [Repository guide](docs/SEUS_Gunnerus_repository_guide.pdf) | Open data repositories in general, the contents of this one, the website tabs, the value of real design and construction drawings, and the terms of use. 14 pages. |
| [Door case companion document](cases/door-case/SEUS_Gunnerus_door_case_report.pdf) | *Moving door 304: a change management case on R/V Gunnerus*: the Cases page written out, the PLM data model behind it, and change handling with separate tools and with a central PLM. 23 pages. |

## Data access

**Browse or download single files** on GitHub, or from the drawing gallery on the [website](https://seus-project.github.io/gunnerus-case/#drawings).

**Clone the repository** (about 100 MB):

```sh
git clone https://github.com/seus-project/gunnerus-case.git
```

**Full CAD model.** The Rhino and STEP models of hull and superstructure (about 1.1 GB, stored with Git LFS) are not part of this repository. They are in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus), folder `extended/CJOB/3d models/`. The light glTF model in [`derived/`](derived/README.md) is made from them.

**Download a release.** Each tagged [release](https://github.com/seus-project/gunnerus-case/releases) is a fixed version you can cite. Releases are archived on Zenodo: version 1.0.3 is [doi:10.5281/zenodo.25335414](https://doi.org/10.5281/zenodo.25335414).

## Contents

### Drawings

Each drawing is supplied as `.dwg` and a plotted A0 `.pdf`. DXF exports of the same drawings are in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus). The folders are named after the design office each drawing comes from.

| Drawing | Folder | Scale | Sheet date |
| --- | --- | --- | --- |
| [General arrangement](polarkonsult/GA%20Gunnerus%20Rev1.pdf) (`GA Gunnerus Rev1`) | [`polarkonsult/`](polarkonsult/README.md) | 1:100 | 2026-08-19 |
| [Tank plan](polarkonsult/Tank%20Plan%20Rev1.pdf) (`Tank Plan Rev1`) | [`polarkonsult/`](polarkonsult/README.md) | 1:50 | 2026-08-19 |
| [Lines plan](polarkonsult/Lines%20Plan%20Rev0.pdf) (`Lines Plan Rev0`) | [`polarkonsult/`](polarkonsult/README.md) | 1:100 | 2026-08-19 |
| [Profile and plan](polarkonsult/Profile%20and%20Plan%20Rev0.pdf) (`Profile and Plan Rev0`) | [`polarkonsult/`](polarkonsult/README.md) | 1:50 / 1:25 / 1:10 | 2026-08-31 |
| [Midship section](polarkonsult/Midship%20Section%20Rev0.pdf) (`Midship Section Rev0`) | [`polarkonsult/`](polarkonsult/README.md) | 1:50 | 2026-08-31 |
| [Shell expansion](polarkonsult/Shell%20Expansion%20Rev0.pdf) (`Shell Expansion Rev0`) | [`polarkonsult/`](polarkonsult/README.md) | 1:50 | 2026-08-31 |
| [Engine room arrangement](extended/CJOB/Engine%20Room%20Arrangement%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:100 | 2026-08-31 |
| [Construction plan, deck and double bottom](extended/CJOB/Construction%20Plan%20Deck%20and%20Double%20Bottom%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:50 | 2026-09-11 |
| [Construction plan, longitudinal section](extended/CJOB/Construction%20Plan%20Longitudinal%20Section%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:50 | 2026-09-25 |
| [Construction plan, transverse section](extended/CJOB/Construction%20Plan%20Transverse%20Section%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:50 | 2026-09-25 |
| [Draught and hullmarks](extended/CJOB/Draught%20and%20Hullmarks%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:50 | 2026-09-11 |
| [Freeboard plan](extended/CJOB/Freeboard%20Plan%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:150 | 2026-09-25 |
| [Retractable telescopic diver's platform arrangement](extended/CJOB/Retractable%20Telescopic%20Diver's%20Platform%20Arrangement%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:25 | 2026-09-25 |
| [Safety fire zone plan](extended/CJOB/Safety%20Fire%20Zone%20Plan%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:100 | 2026-09-11 |
| [Tank arrangement](extended/CJOB/Tank%20Arrangement%20Rev0.pdf) | [`extended/CJOB/`](extended/CJOB/README.md) | 1:100 | 2026-09-11 |

The folder READMEs describe what each sheet shows. [`polarkonsult/README.md`](polarkonsult/README.md) covers the six polarkonsult sheets. [`extended/CJOB/README.md`](extended/CJOB/README.md) covers the nine C-JOB sheets, with their C-JOB document numbers.

### Models, documents and data

| Folder | Contents |
| --- | --- |
| [`extended/CJOB/docs/`](extended/CJOB/docs/README.md) | C-JOB engineering documents: weight calculation (411.79 t light ship), gross and net tonnage calculation, freeboard calculation, specification, list of main equipment, list of project documents. Licensed CC BY-NC 4.0 like the rest. |
| [`sarc/`](sarc/README.md) | SARC (PIAS) material: outer hull as IGES for CADMATIC, preliminary ship data and stability booklet (PDF), PIAS brochure. LOCOPIAS and the internal geometry will follow. |
| [`data/`](data/README.md) | **Shipbuilding data**: tanks, equipment, openings and documents compiled from the drawings into CSV and JSON, with a list of where sources disagree. Browse it on the website under *Data*. |
| [`metadata/`](metadata/README.md) | The general arrangement drawing as structured JSON. See [Metadata](#metadata). |
| [`derived/`](derived/README.md) | A 3.6 MB glTF of the C-JOB model with parts grouped by SFI group and equipment matched to the C-JOB list, plus older, approximate material from vessel.js (2020): a textured visual model and a ship specification with hull offsets. For visualisation and teaching, not a source for dimensions. |
| [`cases/`](cases/README.md) | SEUS cases built on Gunnerus: user cases, student work, training material. See [SEUS cases](#seus-cases). |
| `index.html`, `documents.html`, `door-case.html`, `sarc.html`, `explorer.html`, `views.html`, [`assets/`](assets/README.md) | The [website](https://seus-project.github.io/gunnerus-case/), served by GitHub Pages from the repository root. |
| [`tools/`](tools/) | Scripts that make the 2D CAD views and the 3D explorer index. |
| [`docs/`](docs/SEUS_Gunnerus_repository_guide.pdf) | **Repository guide** (PDF): open data repositories in general, the contents of this one, the website tabs and the terms of use, for readers away from the computer or as an appendix to a report. |
| [`images/`](images/README.md) | Images used in this README. |

### Formats and conventions

| Format | Notes |
| --- | --- |
| `.dwg` | Native AutoCAD drawing (AC1032, AutoCAD 2018 format). The authoritative source. |
| `.pdf` | Plotted A0 sheet, for quick viewing. |

- **Units.** Drawing units are millimetres. Waterlines are labelled `WL <mm>` above the baseline.
- **Frames.** Frames are numbered from 0 at the aft perpendicular to 60 at the forward perpendicular, at 500 mm spacing. Lettered sub-frames amidships account for the extra length (33.90 m between perpendiculars), so frame number × 500 mm is not a position in metres.
- **Sheet dates** are the dates of the issue published here, not the original design dates. The vessel has been in service since 2006.
- **Licence on the sheets.** Every title block carries the terms *open use for research/teaching and other non-commercial activities, commercial use not permitted without approval (CC BY-NC 4.0)*.

## SEUS cases

[`cases/`](cases/README.md) holds material made in SEUS on top of the Gunnerus drawings. Each case has its own folder, a README and a line in [`cases/cases.json`](cases/cases.json), which the website reads.

| Case | What it is |
| --- | --- |
| [Door case](cases/door-case/README.md) | One owner change (door 304 on the A-deck moves 30 cm aft), synthetic, followed step by step: open issue, revised drawings, a new classified part and the stability check. Web page with a step-by-step simulation of the change. |

To add a case, follow [`cases/README.md`](cases/README.md).

## Metadata

[`metadata/gunnerus_metadata.json`](metadata/gunnerus_metadata.json) makes the content of the general arrangement drawing available without opening a CAD file. It covers vessel identity and drawing reference, main dimensions, capacities, a 26-entry tank list, 38 spaces across five decks, and an inventory of 14 items of equipment.

Entries are classified by **SFI group**, the standard maritime technical and cost classification. Where the mapping is unambiguous, they are cross-referenced to a **DNV VIS/GMOD v3.10a** top-level node, so the data can be joined against other SFI- or VIS-coded datasets. Every block records which part of the drawing it was read from.

The file is derived from the general arrangement alone, not from class documents or the stability book. [`metadata/README.md`](metadata/README.md) documents the structure, units, the `null` convention and the known limitations.


## The vessel

[R/V Gunnerus](https://www.ntnu.edu/gunnerus) is a research vessel owned and operated by the Norwegian University of Science and Technology (NTNU). In service since 2006 and based in Trondheim, she supports research and teaching in biology, technology, geology, archaeology, oceanography and fisheries, with dynamic positioning, cranes and winches for deploying sampling equipment and underwater robotics. NTNU's [vessel pages](https://www.ntnu.edu/gunnerus) carry booking information, technical specifications and live position tracking.

![R/V Gunnerus at sea, seen from starboard](images/gunnerus-photo-2014.jpg)

*R/V Gunnerus in 2014, before she was lengthened. Photo: Fredrik Skoglund.*

Main particulars as stated on the lines plan:

| Property | Value |
| --- | --- |
| Name | R/V Gunnerus (*FF Gunnerus*, call sign LNVZ) |
| Owner and operator | NTNU |
| Designer | polarkonsult |
| Length overall | 36.25 m |
| Length between perpendiculars | 33.90 m |
| Breadth, moulded | 9.60 m |
| Depth to 1-deck | 4.287 m |
| Depth to A-deck | 6.687 m |
| Draught, normal operating | 2.50 m |
| Draught, maximum loaded | 2.787 m |
| Deadweight at T = 2.786 m | 169 t |
| Rise of floor | 585 mm |
| Rake of keel | 1140 mm |
| Class | DNV +1A1 Ice C E0 R2 |

## Known issues

Values are kept as printed on each sheet, not silently corrected. Known differences and gaps:

| Issue | Details |
| --- | --- |
| Deadweight | 164 t on the GA drawing; 169 t on the lines plan and engine room arrangement. |
| Depth to A-deck | 6.60 m on the GA drawing; 6.687 m on the lines plan and engine room arrangement. |
| Built year | 2005 on the freeboard plan; 2006 on the safety fire zone plan. 2006 is correct. |
| Shell expansion file | One file holds two sheets: 1/2 starboard side, 2/2 port side. |
| Tank list in the metadata | Does not reconcile with the capacity totals. Use `Tank Plan Rev1` (tanks 1–15, 202.42 m³ net) instead. |
| Propulsion in the metadata | Inferred from geometry and wrong. The engine room arrangement identifies PM azimuth drives, port and starboard. |
| Missing C-JOB deliverables | The freeboard calculation (`25.1142-000-020`) is now in [`extended/CJOB/docs/`](extended/CJOB/docs/README.md). The shell expansion drawing (`25.1142-100-123`) is only included as the polarkonsult version. |
| Main equipment list: duplicates | Items 77 and 85 are both a main deck crane, and items 78 and 86 both a CTD crane. Items 47 and 49 are both named "Port Side PM Azimuth Drive"; item 76 lists the same drives again as "Azipod 500 kW". |
| Main engine rating | 450 kW in the list of main equipment (item 72); 475 kW on the engine room arrangement. |

Found another one? [Report a data error](https://github.com/seus-project/gunnerus-case/issues/new?template=data-error.yml).

## Related projects

The Gunnerus data is used in [vessel.js](https://vesseljs.org/), NTNU Shiplab's open-source JavaScript library for ship design and simulation ([source](https://github.com/shiplab/vesseljs)). Its examples include:

- [Gunnerus browser](https://github.com/shiplab/vesseljs/blob/dev/examples/Gunnerus_Browser.html) and [complete Gunnerus example](https://github.com/shiplab/vesseljs/blob/dev/examples/Gunnerus_Complete_Example.html): the 3D model with the ship specification
- [**OpenBridge simulator demo**](https://shiplab.github.io/openbridge/index.html): pilot Gunnerus through Trondheim harbour from an OpenBridge bridge interface, with the WASD keys. Also for [Ålesund](https://shiplab.github.io/openbridge/alesund.html), and [Ålesund with AIS traffic](https://shiplab.github.io/openbridge/alesund_with_ais.html). By Felipe Ferrari, supervised by Henrique M. Gaspar and Ícaro A. Fonseca; interface by the Ocean Industries Concept Lab (OpenBridge); Gunnerus model by IHB NTNU; Trondheim terrain by Trondheim municipality ([source](https://github.com/shiplab/openbridge)).
- [Manoeuvring](https://github.com/shiplab/vesseljs/blob/dev/examples/manoeuvring.html) and [Trondheim](https://github.com/shiplab/vesseljs/blob/dev/examples/trondheim.html) simulations
- [From concept to simulation](https://github.com/shiplab/vesseljs/tree/dev/examples/observable_examples/from_concept_to_simulation_intro), a course that takes Gunnerus through each step of a digital design process

These examples date from 2020, before this data set was published. Their Gunnerus model and data are simplified approximations made for software demonstrations, and they do not match the drawings here precisely. The visual model and ship specification from those examples are also in [`derived/`](derived/README.md), marked as such.

## Notice: educational use and EU co-funding

This data set is provided for education, research and software demonstration. It is not certified or class-approved and must not be used for construction, operation, loading or any regulatory or safety-critical purpose. Documents derived from it, such as the SARC ship data booklet in [`sarc/`](sarc/README.md), are preliminary calculations on a reconstructed model and are not a stability booklet.

This Gunnerus repository is co-funded by the European Union through the SEUS project, Horizon Europe research and innovation programme, grant agreement No 101096224. Views and opinions expressed are those of the author(s) only and do not necessarily reflect those of the European Union or the granting authority. Neither the European Union nor the granting authority can be held responsible for them.

PIAS is a ship design and naval architecture software suite developed by SARC in the Netherlands; academic licences are arranged through the university. See [`sarc/README.md`](sarc/README.md).

## Licence

The material in this repository is licensed under **[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/)**. The full text is in [LICENSE](LICENSE).

**Exceptions:** the photo `images/gunnerus-photo-2014.jpg` (Fredrik Skoglund) is not covered by the CC licence; credit the photographer. The C-JOB engineering documents in [`extended/CJOB/docs/`](extended/CJOB/docs/README.md) carry a CC BY-SA 4.0 notice in their page footers; for this SEUS edition the whole repository, those documents included, is released under CC BY-NC 4.0 by agreement of the SEUS partners.

- **Non-commercial use is open.** You may use, share and adapt the material for research, teaching and other non-commercial activities.
- **Commercial use needs approval** from [polarkonsult](https://www.polarkonsult.com/).
- **As is.** The material is provided without warranty, responsibility or liability of any kind. Use it at your own risk.

**polarkonsult's rights.** polarkonsult remains free to use Gunnerus-related data and to continue using or adapting the design commercially. Publishing under CC BY-NC 4.0 does not transfer ownership and does not restrict polarkonsult's own use of the material.

**Referring to this initiative.** NTNU may refer to this open data initiative and to polarkonsult's contribution in communication and dissemination material.

**Software.** CC BY-NC 4.0 is intended for data, drawings and documentation, not source code. Scripts or software added later will go in a clearly separated folder with their own software licence.

### Attribution

When you use the material, include an attribution such as:

> Gunnerus open data, courtesy of polarkonsult, published by NTNU.
> Licensed under CC BY-NC 4.0 — https://creativecommons.org/licenses/by-nc/4.0/

If you modified the material, state that changes were made.

## Citation

If you use this data set in a publication, please cite it, and the original Gunnerus Open Data Set it builds on. GitHub's **Cite this repository** button (in the sidebar) gives APA and BibTeX entries from [`CITATION.cff`](CITATION.cff).

Ha, J., & Gaspar, H. M. (2026). *Gunnerus Case: drawings, 3D model, metadata and SEUS cases* (Version 1.0.3) [Data set]. NTNU. [https://doi.org/10.5281/zenodo.25335414](https://doi.org/10.5281/zenodo.25335414)

```bibtex
@misc{seus_gunnerus_case,
  author       = {Ha, Jisang and Gaspar, Henrique M.},
  title        = {Gunnerus Case: drawings, 3D model, metadata and {SEUS} cases},
  year         = {2026},
  version      = {1.0.3},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25335414},
  url          = {https://doi.org/10.5281/zenodo.25335414},
  note         = {Smart European Shipbuilding (SEUS), Horizon Europe grant No 101096224. Based on the Gunnerus Open Data Set, doi:10.5281/zenodo.22983657. Drawings and design data courtesy of polarkonsult; derivative drawings, 3D model and engineering documents by C-JOB and NTNU; published by NTNU. CC BY-NC 4.0}
}
```

The original data set: Ha, J., & Gaspar, H. M. (2026). *Gunnerus Open Data Set*. Zenodo. [doi:10.5281/zenodo.22983657](https://doi.org/10.5281/zenodo.22983657).

## Corrections and error reports

Corrections are welcome. To report a wrong value, a mismatch between sheets or a broken file, [open a data error issue](https://github.com/seus-project/gunnerus-case/issues/new?template=data-error.yml) and say which drawing and which part of the sheet it concerns. Changes between releases are listed in [CHANGELOG.md](CHANGELOG.md).

## Acknowledgements

The drawings and design data are courtesy of [polarkonsult](https://www.polarkonsult.com/), the designer of R/V Gunnerus. The derivative drawings, 3D model and engineering documents in `extended/CJOB/` were made by [C-JOB](https://c-job.com/) with NTNU. The Gunnerus data set is organised by Jisang Ha and Henrique M. Gaspar and published by [NTNU](https://www.ntnu.edu/).

The SEUS cases in `cases/` are made by the SEUS project team at NTNU and its partners. See each case README for its authors.

The Gunnerus Case is listed with the other SEUS outputs on the project website: [seus-project.eu](https://seus-project.eu/resources.html#gunnerus-case).

*This Gunnerus repository is co-funded by the European Union through the [SEUS project](https://seus-project.eu/), Horizon Europe Framework Programme (HORIZON), grant agreement No 101096224.*
