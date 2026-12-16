# SARC: PIAS hull model and ship data

Website page: [`pages/sarc.html`](../pages/sarc.html) (*SARC case*).

Material from **SARC** (the Netherlands) for the SEUS edition of the Gunnerus open data. SARC rebuilt the outer hull of R/V Gunnerus in PIAS from the open Gunnerus 3D data and produced a first, reduced ship data and stability booklet. This folder is for SARC material only, so that the loading computer software (LOCOPIAS) and later PIAS files can be added next to it.

> **Educational and research use only.** The material here is preliminary, built on a reconstructed model of the vessel. It is not a stability booklet, it is not approved by any flag state or class society, and it must not be used for construction, operation, loading or any regulatory or safety-critical purpose. The Gunnerus repository is co-funded by the European Union through the SEUS project, Horizon Europe grant agreement No 101096224; views and opinions are those of the authors only and do not necessarily reflect those of the European Union or the granting authority.

## About PIAS

PIAS is a ship design and naval architecture software suite developed by SARC in the Netherlands. It supports the full design process, from hull form design to hydrostatics, intact stability and damage stability (both deterministic and probabilistic). For use on board, SARC offers LOCOPIAS, the onboard loading software based on PIAS. More information: https://www.sarc.nl/pias

## For academics and students

PIAS can be used for educational purposes. Academic licences are arranged through the university. Students and staff who would like to use PIAS for teaching or study should contact their own faculty or department, which can arrange access with SARC. For more information about SARC and PIAS, visit https://www.sarc.nl

## Contents

| Path | Content | Status |
| --- | --- | --- |
| [`docs/Gunnerus_ship_data_booklet_SARC_4353.5.pdf`](docs/Gunnerus_ship_data_booklet_SARC_4353.5.pdf) | Ship data and stability calculations, SARC project 4353.5, first issue 8 December 2026 (hydrostatics at three trims, cross curves, tank volumes, loading conditions with IS Code 2008 criteria). A notice page was added in front; the SARC pages are unchanged. | Preliminary |
| [`docs/PIAS_brochure.pdf`](docs/PIAS_brochure.pdf) | PIAS brochure from SARC. | Information |
| [`hull/gunnerus.2CADMATIC.igs`](hull/gunnerus.2CADMATIC.igs) | Outer hull surfaces from PIAS/Fairway as IGES, for CADMATIC (written 1 December 2026). Frame stations from −2 to 60 at 500 mm spacing in [`hull/gunnerus.2CADMATIC.framelist.txt`](hull/gunnerus.2CADMATIC.framelist.txt). | Outer hull only |
| [`hull/gunnerus.2CADMATIC.remarks.txt`](hull/gunnerus.2CADMATIC.remarks.txt) | Conversion log: PIAS component names were shortened to the eight characters IGES allows (270 entries). | Information |
| [`hull/gunnerus.2CADMATIC.cfg`](hull/gunnerus.2CADMATIC.cfg) | Import settings used for the IGES export. | Information |
| [`hull/Gunnerus_hull_Fairway.png`](hull/Gunnerus_hull_Fairway.png) | The hull in PIAS Fairway. | Picture |

Still to come from SARC: the internal geometry (bulkheads, decks, compartments), which is under review, with the matching CADMATIC files; and the LOCOPIAS loading computer software for Gunnerus.

## Notes on the booklet

- **Model basis.** The hull was reconstructed in Fairway from the open IGES model, which had gaps and also contained internal structure. Section 2.2.5 of the booklet describes how this was handled.
- **Depth.** The booklet gives a moulded depth of 4.137 m. The drawings in [`polarkonsult/`](../polarkonsult/README.md) give 4.287 m. The two may refer to different baselines after the lengthening; this has not been clarified yet.
- **Frame numbering.** The booklet explains the frame spacing and numbering after the lengthening (section 2.2.2). Frame numbers in other files of this repository may not match.
- **Page count.** The notice page and a different PDF rendering mean page numbers in the footer (for example "Page 5 of 76") can differ from the PDF page count.

## Licence and credit

CC BY-NC 4.0 like the rest of this repository. Credit SARC, NTNU and the SEUS project. PIAS and LOCOPIAS are products of SARC; the licence of this repository does not cover the software.
