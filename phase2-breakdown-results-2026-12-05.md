# Phase 2 Breakdown Results (2026-12-05)

Run at Eugene's go ("Sure let's try", 2026-12-05) on the approved lists in `phase2-ingredient-lists-2026-12-05.md`. Defaults applied where his approval didn't specify: thin entities include-but-flag; NO substitutions (all unmapped stay gaps); Kikkoman retail 4-ingredient label. Engine: `~/workspace/flavor-research/system/` (deterministic, exact-match only; fuzzy candidates flagged, never used). Counts only — FlavorDB has no OAV data.

## Soy sauce (Kikkoman: water, soybeans, wheat, salt)
- Mapping: Water (794, Additive), Wheat (452), Salt (778, thin) exact. "Soybeans" (plural, as labeled) is FUZZY in the resolver; entity name is "Soybean" (289) — pair run with the entity name, noted here as a name-form normalization, not an ingredient substitution.
- **Soybean ∩ Wheat = 104 shared (rank #114/934 for Soybean)** — the fermentation base pair, strongest core of the three breakdowns.
- Water/Salt pairs all = 4 (thin entities; headline would be meaningless — pairwise leads).

## Heinz ketchup (US: tomato concentrate, distilled vinegar, HFCS, corn syrup, salt, spice, onion powder, natural flavoring)
- Mapping: Tomato (364), Vinegar (322), Salt (778, thin), Onion (348) exact. Gaps: HFCS, corn syrup, natural flavoring (unmapped); "spice" fuzzy (candidates Allspice/Rice — not used).
- Pairwise: **Tomato ∩ Onion = 118** (strongest pair — the surprise of this run), Tomato ∩ Vinegar = 35, Vinegar ∩ Onion = 21, all Salt pairs ≤4.
- Shared-by-all = 1 molecule (CID 644104) — thin Salt collapses it; pairwise matrix is the story, as predicted in prep.

## Doritos Nacho Cheese (US 9.25oz, 40-ingredient label)
- Mapping: Corn (56), Cheddar Cheese (65), Salt (778, thin), Whey (788), Buttermilk (61), Romano Cheese (80), Tomato (364), Onion (348), Sugar (781, thin), Garlic (259) exact. (Prep file assumed generic Cheese; Cheddar/Romano/Whey/Buttermilk in fact exact-match — correction noted.)
- Fuzzy, not used: spices (→Allspice/Rice), skim milk (→Skimmed Milk), vegetable oil (→Vegetable juice), maltodextrin (→Valerian). Unmapped gaps: bell peppers, monosodium glutamate. (Capsicum 362 exists for peppers but using it would be a substitution — not done without Eugene's confirm.)
- Strongest pairs: **Corn ∩ Tomato = 130**, Onion ∩ Garlic = 120, Tomato ∩ Onion = 118, Cheddar ∩ Romano = 116, Corn ∩ Onion = 105, Tomato ∩ Garlic = 108, Corn ∩ Garlic = 102, Corn ∩ Cheddar = 49, Corn ∩ Romano = 36.
- Shared-by-all = 0 (thin Whey/Salt/Sugar) — pairwise leads.

## Reading (counts only, no OAV)
- The "why is this delicious" signal in all three sits in the savory allium/tomato/fermentation pairs, not the headline ingredient pairs (corn-cheese 49 and tomato-vinegar 35 are mid-pack).
- Thin additives (Salt 4, Sugar 5, Whey 4-ish pairs) carry no pairing signal in FlavorDB — flagged, not headlined.
- Next step options: charts per breakdown (pairwise matrix visual), confirm/deny the flagged substitutions (Skimmed Milk, Capsicum for bell peppers), or dogfood one pairing in the kitchen.
