# Citations & Data Sources

Every number in this project traces to a source. This file is the full
attribution record: what we use, where it came from, and the terms it came
under. Per-molecule provenance is also stored inline in the data itself —
every supplemental molecule in `system/data/supplemental/*.json` carries a
`source_type` and a `source_ref` naming its origin.

## How to cite this project

> Flavor Lab — deterministic flavor-pairing graph and recipe breakdown
> engine. Eugene Zhou (ezhou89), 2026. https://github.com/ezhou89/flavor-lab

If you reuse results from this project, cite the original sources below as
well — most of the data here is theirs, not ours.

## Data-use statement

The core dataset (FlavorDB) is licensed **CC BY-NC-SA 3.0 — non-commercial,
with attribution, share-alike**. Derived data in this repository therefore
inherits a non-commercial constraint: **nothing built on the FlavorDB-derived
graph may be used commercially without separate permission from the
FlavorDB authors.** This project is research-first by design. Code in
`mcp-server/` is MIT (see its `LICENSE`); that license covers code only,
never the data.

**License policy for this file:** stated licenses are recorded exactly as
their sources give them. A source with no stated license is recorded
plainly as "no license stated — used for research; cited here" —
downloadable, no terms attached, and no explicit do-not-use means usable
for research, with citation regardless.

## Primary dataset

### FlavorDB — Cosylab, IIIT-Delhi

- **What we use:** the entire native graph — 935 ingredient entities, 1,788
  flavor molecules, 60,208 ingredient–molecule links — fetched read-only
  from the FlavorDB API (`https://cosylab.iiitd.edu.in/flavordb/`) on
  2026-12-04. Also the source of the molecule sets behind the supplemental
  substitution and derived entities (see below).
- **License:** CC BY-NC-SA 3.0 — research use with attribution; no
  commercial use without separate permission.
- **Citation status:** the database is cited here by name, lab, and URL as
  recorded in project files. A formal paper citation (authors / journal /
  DOI) is **not recorded** in project files and is not asserted here.

### PubChem — National Center for Biotechnology Information (NCBI), U.S. National Library of Medicine

- **What we use:** compound identity verification — PubChem CIDs, formulas,
  InChIKeys, and IUPAC names attached to supplemental molecules (e.g. the
  two new molecules added for fish sauce: (Z)-1,5-octadien-3-one,
  CID 6429343; o-aminoacetophenone, CID 11086; monosodium glutamate,
  CID 23689119, with its flavor-active moiety L-glutamate, CID 33032).
- **License:** public domain (U.S. federal government resource).

### USDA FoodData Central — SR Legacy (April 2018)

- **What we use:** nutrient profiles behind the nutrition (N) half of the
  two-way scoring in recipe breakdowns.
- **License:** public domain (U.S. federal government data).

## Supplemental entities — published papers

Each supplemental entity in `system/data/supplemental/` was built from a
named paper, with per-molecule `source_ref` tags quoting the exact table or
tier the value came from.

### Fish sauce (supplemental entity 10006)

Lapsongphon, N.; Yongsawatdigul, J.; Cadwallader, K. R. "Identification and
characterization of the aroma-impact components of Thai fish sauce."
*Journal of Agricultural and Food Chemistry* 2015, 63(10), 2628–2638.
DOI: https://doi.org/10.1021/jf5061248
(PubMed 25730550.)

- **What we use:** 14 aroma-impact compounds with odor-activity-value (OAV)
  tiers from the paper's AEDA/SHDA and stable-isotope-dilution results.
  Exact per-compound OAVs were not recovered (full text paywalled) — only
  the published tiers are recorded; no numbers were invented.
- **License:** no license stated — used for research; cited here.
  (© the authors / American Chemical Society.) Individual data points are
  used here for research with per-molecule citation.

### Pandan (supplemental entity 10001)

Li, S.; Luo, Y.; Chen, X.; Wu, Z. et al. "Comprehensive Characterization of
Aroma Profile of 'Glutinous Rice' Flavor in *Pandanus amaryllifolius* Roxb.
Using HS-SPME-GC-O-MS and HS-GC-IMS Technology Coupled with OAV."
*Foods* 2025, 14, 935.
DOI: https://doi.org/10.3390/foods14060935

- **What we use:** the 13 key odorants common to fresh, sun-dried, and
  freeze-dried pandan leaves (Table 3), with OAV ranges — including
  2-acetyl-1-pyrroline, the dominant odorant (OAV 718–1080).
- **License:** no license stated — used for research; cited here.
  (Published open access in MDPI *Foods*.)

## Supplemental entities — composition & regulatory sources

### HFCS and corn syrup (supplemental entities 10003, 10005)

- White, J. S. (2008), *American Journal of Clinical Nutrition* — Tables 1
  and 2, as cited in our data as "White 2008; AJCN Table 1 / Table 2."
  **Citation status:** full article title and DOI are **not recorded** in
  project files and are not asserted here.
  **What we use:** HFCS-55 composition (55% fructose, 42% glucose) and
  relative-sweetness values (sucrose = 100) for the HFCS and corn-syrup
  composition-derived entities.
  **License:** no license stated — used for research; cited here.
- *International Journal of Obesity* paper cited in our data by manuscript
  identifier "Nature ijo201473." **Citation status:** authors, title, and
  DOI are **not recorded** in project files and are not asserted here.
  **What we use:** maltose as the principal glucose oligomer in corn syrup.
  **License:** no license stated — used for research; cited here.
- 21 CFR 184.1866 — U.S. Code of Federal Regulations, "High fructose corn
  syrup" (GRAS listing). Public domain (U.S. federal regulation).
  **What we use:** corroboration of the HFCS-55 composition figures.

## Methodological foundations

- **Ahn et al. (2011)** — the flavor-network / shared-compound food-pairing
  framework this project's pairing method follows. Project files record the
  associated data license as CC BY 4.0. **Citation status:** full title,
  venue, and DOI are **not recorded** in project files and are not asserted
  here.
- **FlavorGraph** — graph approach referenced in the project scope.
  Project files record its code license as Apache 2.0. **Citation status:**
  authors, paper title, and repository URL are **not recorded** in project
  files and are not asserted here.

## Consulted but not ingested

Honesty about what is *not* in the data:

- **FooDB** (foodb.ca; license recorded in project files as CC BY-NC 4.0) —
  named in the gap-closure plan as a source route and checked for both the
  pandan (2026-12-06) and fish-sauce (2026-12-07) closures. No recoverable
  FooDB entry was found for either food, and FooDB was unreachable from the
  build machine. **No FooDB data is used anywhere in this project as of
  2026-12-07**; both closures were sourced from the papers cited above.
- **Recipe1M** (research-only license) — referenced in planning documents
  as a future co-occurrence signal. **No Recipe1M data has been ingested.**

## Project-derived data

- **Gold set** (`system/data/gold-set.json`, v. gold-2026-12-07-v2) — 49
  known pairings whose expected overlap counts were verified by this
  project against the FlavorDB snapshot above (expectations first verified
  2026-12-03; see the file's changelog). Not an external source.
- **Substitutions & derived entities** (`substitutions.json`,
  `vegetable-oil-blend.json`) — mappings onto native FlavorDB entities
  (e.g. bell pepper → Capsicum, entity 362; vegetable-oil blend = union of
  Corn Oil 57, Soybean Oil 290, Canola Oil 380). Covered by the FlavorDB
  citation and license above; every mapping is source-tagged in the data.
