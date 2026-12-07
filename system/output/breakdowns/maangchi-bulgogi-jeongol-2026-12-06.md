# Chef breakdown #1 — Maangchi's Bulgogi stew (Bulgogi-jeongol)

- **Source:** Emily Kim (@maangchi), https://www.maangchi.com/recipe/bulgogi-jeongol
  (posted 2007-07-12, updated 2025-11-29). Serves 2 (stated).
- **Method:** summarized in own words — beef marinated in soy sauce, garlic,
  sugar, black pepper and sesame oil; vegetables, mushrooms and tofu arranged
  in a shallow pot; broth poured in and boiled at the table; finished with
  fish sauce, chrysanthemum greens, optional egg. Full recipe text NOT
  reproduced (credit + link back; monitoring only, no follow/contact).
- **Run:** 2026-12-06. Regression gate PASS (Parmesan 165 / ∩Pear 37 /
  ∩Hazelnut 19 / ∩Vanilla 53). Script:
  `system/scripts/maangchi_bulgogi_jeongol.py` (re-runnable);
  matrix: `system/output/breakdowns/maangchi-bulgogi-jeongol-2026-12-06.svg`.

## Broth variant

The recipe offers chicken/beef broth OR homemade anchovy kelp stock. D is
computed on the anchovy kelp stock (Maangchi's own
https://www.maangchi.com/recipe/myeolchi-dasima-yuksu — ~10 cups from 8 large
dried anchovies, 15 g dried kelp, 227 g Korean radish, 2 green onions, 85 g
onion, 12 cups water). The jeongol uses 2.5–3 cups; 2.75 cups (650 g) used,
pro-rata stock solids: anchovy ~5.5 g, kelp ~4.1 g. Stock aromatics
(radish/onion/green onion) are strained out and excluded from D. For N the
stock is treated as a water carrier (nutrients stay mostly in the strained
solids) — flagged as an N gap, not hidden.

## Mapping (13 quantified + tofu supplement)

| Ingredient | Grams | FlavorDB entity | Kind | Molecules |
|---|---|---|---|---|
| Beef tenderloin | 227 | Beef (270) | generic | 92 |
| Soy sauce | 30 | Soybean Sauce (291) | form-variant | 19 |
| Garlic | 9 | Garlic (259) | exact | 143 |
| Sugar | 12 | Sugar (781) | exact — thin | 5 |
| Black pepper | 0.6 | Pepper (339) | generic | 223 |
| Sesame oil | 9 | Sesame (299) | form-variant † | 130 |
| Napa cabbage | 180* | Cabbage (353) | generic | 173 |
| Mushroom | 150* | Mushroom (246) | exact | 227 |
| Carrot | 60* | Carrot (368) | exact | 191 |
| Green onion | 110* | Welsh onion (472) | generic | 94 |
| Fish sauce | 10 | — | UNMAPPED | — |
| Kelp (in stock) | 4.1† | Kelp (137) | exact | 104 |
| Anchovy (in stock) | 5.5† | Anchovy (720) | exact — thin | 3 |
| Chrysanthemum greens | 30* | Garland chrysanthemum (535) | exact | 93 |
| Tofu | — | Tofu (823) | exact, method-only | 9 |
| Egg (optional) | — | — | UNMAPPED | — |

\* culinary-average estimate, flagged. † pro-rata from the stock recipe.
† Sesame oil → Sesame seed is a form-variant caveat: oil carries a different
molecule profile than the seed; the pair counts involving sesame oil are an
upper estimate of the oil's own contribution.

## Deliciousness (D)

- **D-mean 69.5 (strong) · D-weighted 56.4 · top Black pepper ∩ Carrot = 135 ·
  participation 91%** (10/11 D-ingredients in at least one pair ≥ 20; the
  exception is soy sauce, max pair 12).
- Top pairs: Black pepper ∩ Carrot 135, Napa cabbage ∩ Carrot 118,
  Sesame oil ∩ Mushroom 112, Napa cabbage ∩ Mushroom 109, Mushroom ∩ Carrot
  108, Garlic ∩ Napa cabbage 106, Garlic ∩ Carrot 106. The top 15 pairs are
  all vegetable/seasoning — no beef pair cracks the top 30.
- **Beef is flavor-quiet:** best pair Beef ∩ Mushroom 41; Beef ∩ Soy sauce
  = 5. The marinade's core pair is nearly molecule-silent. The graph
  measures aroma-molecule overlap, not salt/umami taste — soy sauce and fish
  sauce work through taste, which the graph cannot see. D understates them.
- **Tofu supplement (method-only, no quantity):** mean shared 7.3 across
  D-ingredients (max 9, with soy sauce). Like heavy cream in the orzo pilot:
  its role is texture/protein, not flavor.

## The degenerate 93-molecule core (model limitation)

Verified by direct set comparison: Garland chrysanthemum's entire 93-molecule
set is a subset of EVERY other vegetable/seasoning in the dish (garlic,
pepper, carrot, cabbage, mushroom, sesame, kelp). Welsh onion's 94 molecules
are a subset of garlic, pepper, carrot and cabbage. All nine vegetable /
seaweed entities share a common 93-molecule core. The repeated 93/94 cells in
the matrix are one shared set, not independent strong pairings — **D-mean
69.5 is inflated by this degenerate core; the effective distinct signal is
smaller.** Same degeneracy flagged for Welsh onion in the Hainan run. This is
a graph-quality finding, not a recipe finding: nested small entities inflate
pairwise means wherever they appear.

## Nutrition (N), per serving

- 422 kcal · protein 29.2 g · fat 25.6 g · sat fat 8.9 g · carbs 21.1 g ·
  fiber 4.8 g · sugars 11.6 g · sodium 940.6 mg
- **N-index 53.4** (fiber 17, protein 58, sodium 59, satfat 55, sugars 77)
- **Both-high: NO** (D strong, N < 60).
- Plant diversity: 9 plants + 1 fungus + 1 seaweed.
- **N is an upper estimate:** fish sauce has no USDA FDC entry, so its
  sodium is excluded — real sodium (and therefore a lower N) is higher than
  940.6 mg. Fiber is the weakest component (4.8 g/serving).

## Gap findings → closure queue

- **Fish sauce — UNMAPPED, both D and N.** Highest-value closure item: it
  appears in 2 of the 5 pilot dishes (this + the ttukbaegi variant) and has
  no FlavorDB entity and no USDA entry. The layer pilot already flagged it
  as the missing bridge ingredient.
- **Egg — UNMAPPED.** No FlavorDB entity ("Eggplant" and "Egg roll" are not
  eggs). Optional in this recipe, so it costs nothing here, but it blocks
  any egg-forward breakdown.
- **Sesame oil — form-variant caveat.** Oil vs seed molecule profiles differ;
  a real sesame-oil entity (or an oil-layer rule) would tighten every
  sesame pair in the matrix.
- **Anchovy (3 molecules), Sugar (5) — thin.** Listed, not scored.
- **Broth-as-ingredient — no entity.** Recipe-mode run logged "chicken
  broth" as fuzzy; the stock workaround (anchovy + kelp as separate
  ingredients) is a modelling choice, not a mapping.
- **Correction:** the recipe-mode run logged "beef tenderloin" as unmapped;
  this breakdown resolves it to Beef (270), generic. Queue entry superseded.
