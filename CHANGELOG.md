# Changelog

Notable changes to the SEUS Gunnerus Case. Versions follow the tagged releases. This repository is the SEUS edition of the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus) (concept DOI 10.5281/zenodo.22983657); the history of that data set up to version 1.0.3 is in its own changelog.

## [Unreleased]

### Added

- `metadata/catalogue.json`, `metadata/documents/` and `data/document_metadata.csv`: a metadata record for each of the 30 drawings, documents, models and SARC files, built by `data/tools/build_metadata.py`, with the SARC ship particulars and loading conditions.
- `documents.html` (tab "Data explorer"): a proto-PDM view: browse by lifecycle folder, type, SFI group or origin, with thumbnails, metadata and file links. `pages/explorer.html` (tab "3D explorer"): the 3D model of R/V Gunnerus, where each drawing links to its record in Documents, to its repository folder and, for the construction drawings, to the layers in Construction views. The site tab "Layout" is now "Repository". The lifecycle folders and SFI groups are a proposal.
- `cases/`: SEUS cases built on Gunnerus, each in its own folder with a README and an entry in `cases/cases.json`, with a template and instructions for adding more.
- `cases/door-case/` and `door-case.html`: the door case as a web page with a step-by-step simulation (no slides). Door 304 on the A-deck moves 30 cm aft, followed step by step in a synthetic mock-up project: open issue, revised drawings, a new part, the stability check, with a companion document in PDF.
- `sarc/`: SARC material for PIAS: the outer hull as IGES for CADMATIC, a preliminary ship data and stability booklet (PDF, with a notice page), the PIAS brochure. Educational use only; LOCOPIAS and the internal geometry will follow.
- `data/`: Shipbuilding data compiled from the drawings (24 tanks and compartments, 127 items of equipment, 43 engine room items, 56 openings, 25 documents) as CSV and JSON, with `discrepancies.csv` for places where sources disagree, and the script that builds it.
- `extended/CJOB/docs/`: the C-JOB freeboard calculation (`25.1142-000-020`) and the list of project documents.
- Website: a *Data* page (documents, tanks, equipment, openings, differences), a *Views* page with the construction drawings, tank arrangement and engine room as layered views from the DXF files, and a Data section on the main page.
- Website: a *SEUS cases* section that lists the cases from `cases/cases.json`, and an EU funding acknowledgement in the footer.

### Changed

- The website is served from the repository root (GitHub Pages: deploy from branch `main`, root): the pages are in the root, their images and scripts in `assets/`, the build scripts in `tools/`. The pages read the data files where they are in the repository, so the Pages workflow and the `pages/` folder are gone.
- One licence for the whole edition: CC BY-NC 4.0, including the C-JOB engineering documents (their page footers still carry the CC BY-SA 4.0 notice of the original issue).
- Website restyled to the SEUS palette. The ship explorer no longer shows measured channels.
- README, `CITATION.cff` and `.zenodo.json` rewritten for the SEUS edition; the DOI of the original data set is kept as a reference, and a new DOI is assigned at the first release.

### Removed

- DXF exports of the drawings and the full 3D CAD model (Rhino and STEP, 1.1 GB, Git LFS). Each drawing stays as DWG and A0 PDF, and the light glTF model stays in `derived/`. The removed files are in the [Gunnerus Open Data Set](https://github.com/shiplab/gunnerus). All files are now below 25 MB, so the repository can be maintained through the GitHub website.

- `operational/` (wave-shielding experiment and power and energy profile of 2023), which is not part of SEUS.
- `virtual/` (the cruise-week replay data for the virtual bridge) and `metadata/signals/` (the 53-signal crosswalk), which only make sense with the operational data.
- Website pages for them (`power-energy.html`, `signals.html`, `virtual.html`) and the operational section of the main page.
- `images/gunnerus-header.png` and `images/make_header.py`, because the banner showed operational data.
