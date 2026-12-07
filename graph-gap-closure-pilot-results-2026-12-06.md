# Graph Gap-Closure — Pilot Results (v1, 2026-12-06)

Plan: `graph-gap-closure-plan-2026-12-06.md`. Layer: `supp-2026-12-06-v1`.
Build command: `flavor-system supplement` (rebuilds from `system/data/supplemental/*.json`).

## Layer contents (v1)

| Entity | ID | Molecules | Source type | Evidence |
|---|---|---|---|---|
| Pandan | 10001 | 13 | sourced | Li et al. 2025, Foods 14:935 (GC-O-MS + GC-IMS + OAV); 13 key odorants, OAV 13/13 |
| Monosodium Glutamate | 10002 | 1 (L-glutamate CID 33032) | sourced | PubChem CID 23689119; non-volatile, OAV N/A |
| High-Fructose Corn Syrup | 10003 | 2 (fructose 5984, glucose 5793) | composition | HFCS-55 55/42 (White 2008; AJCN Table 1; 21 CFR 184.1866); rel. sweetness 99/97 |
| Vegetable Oil (blend) | 10004 | 188 | derived | Union of native Corn Oil (57) + Canola Oil (380) + Soybean Oil (290) |
| Corn Syrup | 10005 | 2 (glucose 5793, maltose 439341) | composition | AJCN Table 1; Nature ijo201473 |

- Total links: **206, 100% source-tagged** (build rejects untagged rows).
- New molecules (absent from native DB): 3 — 2-acetyl-1-pyrroline (CID 522834),
  D-fructose (5984), D-glucose (5793).
- Substitutions recorded: 8 — bell pepper → Capsicum 362 (substituted entity);
  skim milk → Skimmed Milk 93, tomato/onion/garlic powder, tomato concentrate,
  distilled vinegar, soybeans (alias / form-variant).
- **Intensity coverage: 15/17 evidence molecules = 88.2%** (target ≥50%).
  The 2 without intensity data: L-glutamate (MSG — OAV N/A, non-volatile
  tastant) and alpha-maltose (corn syrup — no sweetness value reported for it).
  Both documented as N/A, not estimated.
- Native `flavordb.sqlite` untouched (mtime 2026-12-05, before this work).

## Regression gate

**PASS** after every build and after the hyphen-fix: Parmesan 165 / ∩Pear 37 /
∩Hazelnut 19 / ∩Vanilla 53, hazelnut nested in pear. Gate runs native-only,
so supplemental additions cannot move it.

## Pandan pilot — before / after

| Measure | Before (native only) | After (layer v1) |
|---|---|---|
| Pandan entity | unmapped (no entity) | 13 molecules, resolvable |
| Pandan top pairing | — | Apple, 9 shared (#1/939) |
| Chicken ∩ Pandan | — (unmapped) | **1** (butyraldehyde), rank #891/939 |
| Rice ∩ Pandan | — | **3** (hexanal, nonanal, phenylacetaldehyde) |
| Ginger ∩ Pandan | — | **4** (+ beta-cyclocitral) |
| Garlic ∩ Pandan | — | **2** |
| Hainan recipe mapped | 6/7 | **7/7** |

Honest read: the graph says pandan's role in Hainan chicken is NOT a
shared-molecule pairing with chicken (1 shared). Its contribution is a
distinctive aroma — 2-acetyl-1-pyrroline is unique to pandan in the graph —
plus overlap with rice (3) and ginger (4). That matches the culinary story
(pandan perfumes the stock/rice) rather than a chicken-pairing story.

## Breakdown re-runs — mapped % before → after

| Breakdown | Before (2026-12-05) | After (layer v1) | Gains |
|---|---|---|---|
| Doritos (25 label items) | 10/25 = 40% | **14/25 = 56%** | vegetable oil, MSG, bell peppers (substituted), skim milk (alias) |
| Heinz (8) | 4/8 = 50% | **6/8 = 75%** | HFCS, corn syrup |
| Soy sauce (4) | 3/3 flavor ingredients | **4/4** (water now maps to entity 794) | — (core pair soybean∩wheat 104 unchanged) |
| Hainan (7) | 6/7 | **7/7** | pandan |

Remaining gaps (logged to `system/data/closure-queue.jsonl` by the recipe
runs — the feedback loop is live): maltodextrin (documented non-closable),
lactose, potassium chloride, corn flour, lactic acid, citric acid, disodium
inosinate, disodium guanylate; permanent: "spice", "natural flavoring",
colors. Core pair counts from Dec 5 are unchanged (corn∩tomato 130,
tomato∩onion 118, soybean∩wheat 104) — the layer adds mappings, it does not
move existing numbers.

## Verification performed

- **Spot-check protocol (§6 of plan):** deterministic 10% sample of all 206
  links (every 10th, n=21) verified against cited sources — **PASS, 0
  discrepancies**. All 18 non-derived evidence links additionally verified
  1-by-1 — **PASS**.
- **Rollback test:** deleting `supplemental.sqlite` restores exact Phase 1
  behavior (pandan unresolvable, regression still PASS); restoring the file
  restores v1. **PASS**.
- **PubChem verification:** every supplemental CID resolved via PUG REST
  (name, formula, IUPAC, InChIKey). Two of my recalled CIDs were wrong and
  were caught by verification: 2-AP is CID 522834 (not 108101), MSG is CID
  23689119 (not 23672308). Fructose CID 5984 confirmed as D-(-)-Fructose.
- **Hyphen fix:** `resolve_entity` is now hyphen-insensitive ("high fructose
  corn syrup" matches "High-Fructose Corn Syrup"); regression re-run PASS.

## FooDB access status — BLOCKED this run

foodb.ca returns 403 via browser fetch and connection failure (HTTP 000) via
curl from this VM. The bulk JSON dump (86.66 MB, CC BY-NC 4.0) exists at
foodb.ca/downloads but its link is unreachable from here. **The pilot
proceeded paper-sourced (Li et al. 2025) as the plan allows.** Queued: retry
FooDB when access works; re-run FooDB lookups for every gap + queue item.
No FooDB data was used, and nothing was substituted for it.

## Completion-goal status (plan §1)

1. Closable gaps closed/documented: DONE for the brief's priority list
   (pandan, MSG, HFCS, corn syrup, skimmed milk, Capsicum, oils) + maltodextrin
   documented non-closable. Queue items from re-runs remain — next round.
2. 100% source-tagging: DONE (enforced by build).
3. Regression gate green: DONE (PASS, native-only).
4. Intensity coverage measured: DONE — 88.2%, above the ≥50% target.
5. Spot-check executed, 0 discrepancies: DONE.
6. Breakdown re-run with before/after: DONE (table above).
7. Layer versioned + rollback-safe: DONE (rollback test PASS).

**Remaining open:** FooDB access retry; closure-queue items (lactic acid,
citric acid, lactose, disodium inosinate/guanylate, potassium chloride, corn
flour); chef-breakdown loop consumption (queue now receives findings from
every recipe run — first findings already logged 2026-12-07).
