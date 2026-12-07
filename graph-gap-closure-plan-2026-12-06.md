# Flavor Graph Gap-Closure Plan — 2026-12-06

**Status:** v1 — pandan pilot executing. Authorized by Eugene (voice, 2026-12-06).
Substitution approval WAIVED for this work; every substitution MUST be tagged by
source, with "sourced molecule" vs "substituted entity" vs "derived" vs
"composition" distinguished. Nothing invented; sparse coverage is fine, skimping is not.

## 1. Goal and finish line ("done")

The effort is DONE when all of the following hold — a goal to finish, not an
open-ended trawl:

1. **Closable gaps closed or documented.** Every gap in the inventory (§2)
   is either (a) a supplemental entity/link in the layer, or (b) documented
   as non-closable with a stated reason. No gap left in an unexamined state.
2. **100% source-tagging.** Every supplemental molecule link carries
   `source_type` + `source_ref`. Every substituted entity is recorded in the
   substitutions table. Zero untagged supplemental rows (enforced by the build).
3. **Regression gate green.** Parmesan baseline reproduces exactly after every
   layer change (165 / 37 / 19 / 53, hazelnut nested in pear). The gate runs
   on the native layer only, so supplemental additions can never move it — a
   gate failure means the native DB was touched and the build is rejected.
4. **Intensity coverage measured.** % of supplemental *evidence* molecules
   (sourced/composition; derived-entity molecules excluded — they reuse native
   molecules and carry no new intensity evidence) with any intensity datapoint
   (OAV range, detection threshold, relative abundance, relative sweetness)
   is computed and reported per layer version. Target: ≥50% of evidence
   molecules carry ≥1 intensity datapoint; pandan pilot is at 100% (13/13 OAV
   ranges). Intensity coverage is a separate metric from molecule-count
   coverage — never conflated.
5. **Spot-check protocol executed (§6)** with 0 discrepancies.
6. **Breakdown re-run.** Doritos / Heinz / soy sauce / Hainan re-run with the
   supplemental layer; mapped-ingredient % reported before vs after; remaining
   gaps logged to the closure queue (§7).
7. **Layer versioned and rollback-safe.** Supplemental layer lives in its own
   SQLite file + JSON sources (§4). Deleting `data/supplemental.sqlite` (or
   one JSON file + rebuild) restores the exact Phase 1 graph. Native
   `flavordb.sqlite` is never written by this work.

## 2. Gap inventory and disposition

| Gap | Native state | Disposition |
|---|---|---|
| Pandan | No entity; 2-AP absent from molecule table | **PILOT — supplemental entity 10001**, 13 key odorants from Li et al. 2025 (OAV > 1, common to all 3 treatments), 12/13 molecules already in FlavorDB, 2-AP (CID 522834) new |
| MSG | No entity; L-glutamate (CID 33032) exists as molecule, linked to 2 entities | Supplemental entity 10002, molecule = L-glutamate; non-volatile tastant, OAV N/A (recorded as such, not invented) |
| HFCS | No entity; fructose (5984) + glucose (5793) absent from molecule table | Supplemental entity 10003, composition-derived: fructose + glucose (+ maltose for the 3% higher saccharides is NOT added — see note); source: HFCS-55 55/42 split (White 2008; AJCN Table 1; 21 CFR 184.1866) |
| Corn syrup | No entity; glucose absent, maltose (439341) present | Supplemental entity, composition-derived: glucose + maltose; source: AJCN Table 1 (corn syrup = 100% glucose + oligomers) |
| Skimmed Milk | Native entity 93 EXISTS, 5 molecules | **No substitution.** Use native entity 93 as-is; thin (5) → low-information flag. Phase 2 Skimmed Milk→Milk substitution question resolved: NOT substituted. |
| Capsicum / bell peppers | Native Capsicum entity 362 EXISTS, 218 molecules | **Tagged substitution:** bell pepper → Capsicum 362, kind "substituted entity", genus-level stand-in for *Capsicum annuum* bell pepper. No new entity. |
| Generic oils ("vegetable oil") | Corn Oil 46, Canola Oil, Soybean Oil exist; Cooking Oil 901 thin (4) | Supplemental entity 10004 "Vegetable Oil (blend)", **derived**: union of Corn Oil (57) + Canola Oil (380) + Soybean Oil (290) molecule sets — matches "vegetable oil (corn, canola, soybean)" label wording |
| Maltodextrin | No entity | **Non-closable, documented.** Starch hydrolysate, flavor-inert carrier; no volatile flavor molecules exist to source. Stays a flagged gap with reason, not an entity. |
| Whey | Native entity 788, 4 molecules | Thin by nature → low-information, not a gap. No action. |
| Salt, Sugar | Native, 4–5 molecules | Thin by nature → low-information, not gaps. No action. |
| Scallion / Welsh onion | Degenerate: all 94 molecules also in ginger/garlic/rice | **Disambiguation, not more molecules.** Resolve to the most specific FlavorDB entity; record the degeneracy in the entity note. Do not add molecules. |
| "Spice", "natural flavoring", colors | No entity (proprietary black boxes) | **Permanent gaps.** Never closable; stay flagged on every breakdown. |

## 3. Source tiers (in priority order)

1. **FooDB** (CC BY-NC 4.0, research) — food→compound lists. STATUS 2026-12-06:
   direct access from this VM is BLOCKED (foodb.ca returns 403 via browser,
   connection failure via curl; bulk JSON dump 86.66 MB exists at
   foodb.ca/downloads but the link is unreachable from here). Retrying FooDB
   is a queued task, not a blocker: the pilot proceeds paper-sourced.
2. **Published GC-MS / GC-O-MS papers** (open access preferred) — compound
   lists + OAV/thresholds with full citation (authors, journal, year, table).
3. **PubChem PUG REST** — identity verification for every CID (name, formula,
   IUPAC, InChIKey). A molecule enters the layer only after its CID resolves.
4. **Label / regulatory composition** (AJCN, CFR, USDA) — only for
   composition-derived entities (HFCS, corn syrup); tagged `composition`, never
   presented as GC-MS-measured.

### Tagging taxonomy (`source_type`)
- `sourced` — molecule measured in the food by GC-MS/GC-O-MS (paper) or
  listed for the food in FooDB.
- `substituted` — a whole native entity standing in for a missing ingredient
  (bell pepper → Capsicum 362).
- `derived` — molecule set computed from native entities (oil blend union).
- `composition` — molecule set from label/regulatory composition, not aroma
  measurement (HFCS, corn syrup).
- Every row also carries `source_ref` (citation string) and the layer version.

## 4. Supplemental layer design

- **Files:** `system/data/supplemental/*.json` — one JSON per entity, plus
  `substitutions.json`. Human-readable, version-controlled, the source of truth.
- **Built DB:** `system/data/supplemental.sqlite` — generated by
  `flavor-system supplement` (rebuildable, deletable). Tables: `entities`
  (IDs 10001+), `entity_molecules` (with `source_type`, `source_ref`),
  `molecules` (only CIDs absent from native DB), `intensity` (metric,
  value_min, value_max, unit, source), `substitutions` (label →
  resolved entity, kind, source), `meta` (layer version, built_at, counts).
- **Engine:** `pairing.connect()` ATTACHes the supplemental DB when present.
  `molecule_set` / `top_pairings` / `pair_rank` / `resolve_entity` take
  `layer="all"` (default, native ∪ supplemental) or `layer="native"`.
  The regression gate always runs `layer="native"`. Recipe mode resolves
  supplemental entities and marks them `[supplemental]`; substitutions are
  surfaced as `[substituted]` with the stand-in named.
- **Rollback:** delete `supplemental.sqlite` → exact Phase 1 graph.
  Delete one JSON + rebuild → that entity drops out. Native DB untouched.

## 5. Acceptance criteria — "bulletproof / world-class"

- Gate green after every change (native-only regression, exact numbers).
- 100% source-tagging of supplemental rows (build fails otherwise).
- No molecule enters without a PubChem-verified CID.
- No intensity number without a cited source; OAV ranges recorded as ranges,
  never collapsed to a single invented point.
- Supplemental entities are distinguishable in every output (charts, profiles,
  recipe reports print the layer + source).
- Every closure states its evidence type (`sourced`/`substituted`/`derived`/
  `composition`) so a reader can tell measured aroma from composition math.
- Spot-check (§6) clean. Breakdown re-run (§1.6) reported.

## 6. Spot-check protocol

Per layer version: random 10% sample of supplemental links (min 5), re-verified
against the cited source (paper table / FooDB entry / PubChem / composition
reference). Each check records: link, source consulted, match Y/N. **0
discrepancies allowed** — any mismatch blocks the version and the link is
removed or corrected before release.

## 7. Chef-breakdown feedback loop (dogfood = graph validity test)

Eugene 2026-12-06: dogfood for chef breakdowns does NOT mean recipes he would
cook. It means using breakdowns to test the validity of the graph itself.

Loop: **breakdown → gap finding → closure queue → graph update → re-run
breakdown counts.**

- Every recipe breakdown logs unmapped / thin / degenerate ingredients as gap
  findings (ingredient, breakdown it came from, category).
- Findings append to `system/data/closure-queue.jsonl` (one JSON object per
  finding, with source breakdown + date).
- Closure work consumes the queue in priority order (frequency across
  breakdowns first, then Hainan/Phase 2 gaps).
- After a graph update, affected breakdowns are re-run and the before/after
  mapped-% is reported — the loop is only closed when the re-run numbers move.
- Chef shortlist (separate work, done 2026-12-06): 7 accounts, top picks
  Half Baked Harvest, Ambitious Kitchen, Maangchi —
  `~/workspace/flavor-research/chef-account-shortlist-2026-12-06.md`.

## 8. Execution sequence

1. Pandan pilot (this run): 13 key odorants + OAV ranges, layer v1, gate,
   before/after counts (esp. chicken∩pandan for Hainan).
2. MSG, HFCS, corn syrup, oil blend (this run as far as reachable).
3. Capsicum substitution record + Skimmed Milk disposition (this run).
4. Maltodextrin / whey / salt / sugar / scallion documented (this run).
5. FooDB access retry (queued): pull bulk JSON when reachable; re-run FooDB
   lookups for every gap + every queue item.
6. Spot-check v1 + breakdown re-run → close the loop, report completion
   against §1.
