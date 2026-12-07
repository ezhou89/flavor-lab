# Two-Way Scoring Pilot — every breakdown gets BOTH scores (2026-12-06)

Eugene's call (voice, 2026-12-06): add two-way scoring as a formal design
rule. Chef recipes → nutrition lens; nutritionist recipes → flavor lens;
recipes high on both get a distinct "both-high" flag.

**Status: PILOT RUN, gate green.** Regression re-run first (Parmesan
165/37/19/53, PASS). Reproduce:
`uv run python system/scripts/two_way_scoring_pilot.py`
JSON: `system/output/two-way-scoring-pilot-2026-12-06.json`
Rule recorded in: `flavor-system-scope-and-plan-2026-12-04.md` (§ Two-way scoring).

## The scores (definitions, short version)

- **D (deliciousness):** mean pairwise shared molecules across mapped
  ingredients with >5 molecules. Bands (descriptive, from observed runs):
  <20 thin, 20–60 moderate, 60–100 strong, >100 exceptional.
- **N (nutrition):** USDA FoodData Central SR Legacy per-100g values
  (local copy `system/data/usda_sr_legacy/`, downloaded 2026-12-06),
  scaled by as-added grams, per serving. N-index = mean of five capped
  FDA-DV components (fiber 28g, protein 50g, sodium 2,300mg, sat fat 20g,
  total sugars 50g). Equal weights = stated convention, not a measurement.
  Plant diversity counted separately, never folded in.
- **Both-high:** D-band strong/exceptional AND N-index ≥ 60 (pilot threshold).

## Pilot 1 — nutritionist side: Kylie's High-Fiber Rice

High-Fiber Rice with Quinoa, Black Beans & Corn (Kylie Sakaida,
@nutritionbykylie, Substack 2026-09-22 + IG reel 2026-09-13).
Servings: 4 assumed (author does not state; community comment estimate).

- **D: 110.4 mean, band EXCEPTIONAL, participation 100%.**
  Top pair White rice∩Black beans = 132. Quinoa pairs are all exactly 94 —
  its 94 molecules are entirely nested inside every other ingredient, so
  quinoa contributes ZERO unique molecules: its role here is nutritional,
  not flavor.
- **N: 65.4 per serving** (291 kcal, 8.7g protein, 4.4g fiber, 46mg sodium,
  0.3g sat fat). Components: fiber 16, protein 17, sodium 98, satfat 98,
  sugars 98. Plant diversity: 6.
- **Both-high: YES** — first flagged recipe in the system.
- **Top flavor add: 10g ginger.** Lifts D-mean 110.4 → 114.0 at ~0 kcal
  (mean shared vs base ingredients 122.8; strongest vs cilantro 140, lime
  137). Garlic (→107.6), cumin (→109.3), onion (→107.9) all dilute the
  mean slightly — they add absolute molecules but below the dish's mean.
- **Gaps:** water is a carrier (excluded from D). No unmapped ingredients —
  black beans mapped to generic Beans (284), cilantro to Coriander (254),
  lime juice to Lime (241, form variant). All tagged in the script.

### Honest flag — author's per-serving claims don't reconcile
The author/IG summary claims "20g fiber and 30g+ protein per serving."
Computed from her own published quantities (USDA values): the WHOLE POT
holds ~17.6g fiber and ~34.8g protein — i.e. ~4.4g fiber and ~8.7g protein
per serving at 4 servings. Her figures match the batch totals, not a
serving. The N-score uses the computed values, not the claim. If her full
Substack post lists different quantities, the score re-runs from those.

## Pilot 2 — chef side: Half Baked Harvest orzo

One Skillet Creamy Sun-Dried Tomato Chicken and Orzo (6 servings stated).
Source: halfbakedharvest.com.

- **D: 70.5 mean, band STRONG, participation 100%.**
  Top pair Oregano∩Black pepper = 149. D-weighted is only 38.9 — the
  mass-weighted read: bulk ingredients (chicken∩orzo = 14, chicken∩garlic
  = 19) are flavor-quiet; the flavor web lives in the small-mass
  seasonings (oregano, paprika, pepper, lemon, sun-dried tomato).
- **N: 51.5 per serving** (452 kcal, 24.2g protein, 13.6g sat fat,
  2.3g fiber, 597mg sodium). Components: fiber 8, protein 48, sodium 74,
  satfat 32, sugars 95. Plant diversity: 13.
- **Both-high: NO** (D strong, N 51.5 < 60).
- **Top nutrition swap: heavy cream → whole milk, same 238g.**
  Cream is nearly flavor-inert (5 molecules; mean shared vs other
  ingredients 4.2), so the swap preserves flavor AND improves it:
  whole milk mean shared 38.0, while sat fat drops 54.8g → 4.4g and
  kcal 809 → 145 per 238g. Yogurt (plain whole milk) is second:
  mean shared 13.6, 145 kcal, 5.0g sat fat — but texture/curdling is a
  real-world caveat the graph cannot see; tempering required.
  Evaporated milk (1.7) and skimmed milk (0.1) are worse than cream
  on flavor — do not swap.
- **Gaps:** olive oil UNMAPPED (no olive-oil entity; "Cooking oil" 901
  judged too generic to use — flagged, not forced). Cream/salt/red
  pepper flakes are thin (≤5 molecules), listed not scored. Kosher salt
  quantity unstated — 1 tsp assumed, sodium 2,325mg as table-salt
  equivalent upper estimate (Diamond Crystal would be ~half). White wine
  excluded from nutrition (alcohol assumed cooked off). Orzo mapped to
  generic Pasta (484); sun-dried tomato → Tomato (364, form variant);
  Dijon → Mustard (356); paprika → Capsicum (362, genus stand-in).
  All tagged in the script. Gap findings logged to closure queue.

## Known limitations (flagged, not hidden)

1. **N-index rewards absence of negatives.** The Kylie rice scores 65.4
   with fiber at only 16/100, carried by near-perfect sodium/satfat/sugar
   components. V2 candidate: a fiber-density floor or per-100-kcal fiber
   term. Not changed mid-pilot.
2. **Author claims are not data.** The Kylie per-serving discrepancy above
   is the case study for why the system computes from quantities.
3. **Texture/cooking behavior is invisible.** Milk-for-cream is a graph
   win and a kitchen risk (thinner sauce, curdle risk). The graph scores
   molecules, not mouthfeel — the heat/texture layer is the future fix.
4. **USDA values are the as-added, raw/dry basis.** Cooking losses,
   leaching into water, and fat rendering are not modeled (open-system
   caveat from the recipe-percentage pilot).

## What changed where

- `flavor-system-scope-and-plan-2026-12-04.md` — new § Two-way scoring
  (rule + N definition + limits).
- `system/scripts/two_way_scoring_pilot.py` — re-runnable pilot (NEW).
- `system/output/two-way-scoring-pilot-2026-12-06.json` — full numbers (NEW).
- `system/data/usda_sr_legacy/` — USDA SR Legacy CSVs food.csv,
  food_nutrient.csv, nutrient.csv (NEW, reusable for all future N-scores).
- `system/data/closure-queue.jsonl` — 4 new gap findings (olive oil
  unmapped; cream/salt/red-pepper-flakes thin). One bad entry (water
  logged as unmapped) was removed — water is a carrier, not a gap — and
  the script fixed so carriers never log. Note: the pilot script ran
  twice during verification, so heavy cream appears twice in the
  append-only queue; harmless duplicate, not two findings.
