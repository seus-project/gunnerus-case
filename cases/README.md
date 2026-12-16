# SEUS cases

Material made in SEUS (Smart European Shipbuilding) on top of R/V Gunnerus: user cases, student projects, training material and models. Each case lives in its own folder here and is listed in [`cases.json`](cases.json), which is what the [website](../pages/README.md) reads.

| Case | What it is |
| --- | --- |
| [`door-case/`](door-case/README.md) | One owner change (door 304 moves 30 cm aft), synthetic, followed step by step: issue, revisions, new part, stability check. Web page and companion document in PDF. |

## Add a case

1. Copy [`_template/`](_template/README.md) to a new folder named in lower case with hyphens, for example `cases/galley-refit/`.
2. Put the files in it. Prefer open formats next to native ones (PDF, STEP, IFC, glTF, CSV).
3. Fill in the README: who made it, when, with which tools, what it shows, which Gunnerus drawings it uses and the licence.
4. Add an entry to [`cases.json`](cases.json) (title, short summary, authors, date, tags, `thumb`, `folder`, `files`).
5. Put a thumbnail (WebP, about 1200 px wide) in `pages/assets/cases/`.
6. Keep single files below 25 MB, the limit for uploads through the GitHub website. Zip larger files.

Work made by students for SEUS is published with the consent of its authors. Name the authors in the README and in `cases.json`.

## Licence

The default is the licence of the rest of this repository, CC BY-NC 4.0, because most cases show or build on Gunnerus drawings (courtesy of polarkonsult). A case that contains no Gunnerus material can state a different licence, for example CC BY 4.0, in its README.
