# Flavor Graph Layers — Design + Pilot
**Date:** 2026-12-06 (built 2026-12-07)
**Authorized by:** Eugene, voice calls 2026-12-06
**System:** `~/workspace/flavor-research/system/` (deterministic, stdlib-only, `uv`)
**Layer file:** `system/data/layers.json` (`layers-2026-12-06-v1`) — 5 evidence dishes, 149 derived tags
**Shortlist matrix:** `chef-account-shortlist-v2-categories-2026-12-06.md` (20 accounts, 45 cuisine×context cells)

## 0. The idea in one line

Tag every ingredient with the cuisine / context / technique of the dishes it
actually appears in — sourced only from evidence — then cluster by layer
combination. Bridges, signatures, and empty cells fall out of the tags, and
the empty cells are the graph's work queue.

## 1. Schema — layer tagging

### 1.1 Vocabulary (fixed enums, from the v2 shortlist)

- **Cuisine:** American, Japanese, Korean, Thai, Mexican, Chinese, Vietnamese, Italian
- **Context:** home cooking, fine dining, street food, baking & dessert, BBQ & grilling, meal prep, soups & stews, seafood, plant-based
- **Technique:** one-pot, grilling & live-fire, fermentation, slow-cooked & braised, raw & cured, frying, baking, steaming, smoking

Vocabulary is enforced in code (`layers.py::load_layers`): an out-of-vocabulary
value fails validation. Adding a value needs a version bump and a note.

### 1.2 Tag record

A tag is derived, not stored: every ingredient of an evidence dish gets one tag
per non-null layer axis of that dish's cell.

```
tag = { entity_id, entity_name, ingredient_name, axis, value,
        dish_id, resolution, source }
```

- **Evidence dish** = a recipe or label with a citable source (URL + access
  date, or a dated file for Eugene's own recipes). No source, no tag.
- **Resolution kinds:** `exact` (name/alias/synonym match in native or
  supplemental DB) · `alias` (FlavorDB alias-basket match, e.g. black pepper →
  Pepper 339 via 'pepper-blackpepper') · `form-variant` (same food, different
  form: powder, dried, preserved, noodle, flour) · `substituted` (different
  food standing in, tagged, per Eugene's Dec 6 waiver) · `unmapped` (no entity;
  produces no tag — produces a closure-queue finding instead).
- **Tag strength** = number of distinct evidence dishes supporting it. One
  dish = one supporting source; a tag backed by 3 dishes is stronger than one
  backed by 1. No strength is claimed from a single dish beyond "attested".
- **Flags propagate with the tag:** thin entities (≤5 molecules: Salt 4, Sugar
  5, Water 4), degenerate entities (Welsh onion: all 94 molecules shared with
  ginger/garlic/rice), and substituted resolutions are flagged wherever the tag
  is reported. A flagged bridge is not presented as a discovery.

### 1.3 Insight types (computed, not asserted)

- **BRIDGE** — an ingredient tagged in ≥2 distinct cells. A versatile
  connector. Bridge strength = number of cells.
- **SIGNATURE** — an ingredient tagged in exactly 1 cell. Cell-defining.
- **EMPTY CELL** — a (cuisine × context) cell from the 45-cell matrix with zero
  evidence dishes, hence zero tagged ingredients. Logged to the closure queue
  as a finding (`category: empty-cell`).

### 1.4 Versioning & rollback

`layers.json` is versioned (`layers-2026-12-06-v1`). The layer system writes
nothing to `flavordb.sqlite` or `supplemental.sqlite`. Rollback = delete
`layers.json` (tags gone, DBs untouched). The regression gate runs native-only
and is unaffected by layer work — verified PASS after this build (§6).

### 1.5 Vocabulary gaps found by the pilot (design debts, not silently fixed)

- **Poaching** is not a technique value. Hainan chicken is poached (25–30 min
  at 85–90 °C); it was mapped to `slow-cooked & braised` as nearest value,
  with the gap flagged. A `poaching` value needs a v2 vocabulary bump.
- **No "pantry staple" context.** Kikkoman soy sauce is a brewed pantry
  staple, not a dish — its context is null. The context vocabulary assumes
  dishes. Either add a `pantry / condiment` context or keep null-context
  entities as technique-only tags (current behavior).
- **No processed/snack context.** Doritos and Heinz are industrial products;
  their ingredients cannot be layer-tagged by dish, so they don't contribute
  tags — only their already-known pair counts. Ingredient-origin tagging
  (e.g. corn → American) is a separate, unsolved design question: origin is
  not the same as "appears in this dish", and conflating them would invent
  tags. Left open.
- **Stir-fry** is not a technique value; pad thai (wok stir-fry) was mapped to
  `frying` with a note. Either add `stir-fry` or document frying as covering it.
- **Wood smoke** is a process, not an ingredient. Hickory/cherry smoke
  compounds are absent from the graph entirely (also noted in the v2 file for
  binchotan). Logged as a process gap, not an ingredient gap.

## 2. Pilot — three cells

Evidence dishes (all resolved against native + supplemental DBs):

| Cell | Dish | Source | Mapped |
|---|---|---|---|
| Korean × home cooking × fermentation | Maangchi tongbaechu-kimchi | maangchi.com/recipe/tongbaechu-kimchi, updated 2025-03-03 | 13/16 (81.2%) |
| Thai × street food × frying | Hot Thai Kitchen pad thai | hot-thai-kitchen.com, Pailin Chongchitnant | 14/18 (77.8%) |
| American × BBQ & grilling × smoking | Malcolm Reed smoked pulled pork butt | royaloak.com reprint + rub components per themeatsmokingguy.com | 14/16 (87.5%) |

Two further evidence items feed the bridge/signature math but are not matrix
cells: Hainan chicken (Chinese × home cooking × slow-cooked, 6/6 = 100%,
pandan now mapped via supplemental v1) and Kikkoman soy sauce (Japanese ×
null context × fermentation, 4/4 = 100%).

### 2.1 Korean × home cooking × fermentation (kimchi)

Mapped 13/16. Unmapped: water dropwort (minari), **fish sauce**, fermented
salted shrimp (saeujeot).
Top pairs inside the cell (shared molecules): Ginger ∩ Carrot 140,
Capsicum ∩ Carrot 138, Ginger ∩ Capsicum 129, Rice ∩ Capsicum 123,
Rice ∩ Ginger 122. (Capsicum counts are via substitution — gochugaru stands
in as Capsicum 362; Capsicum is molecule-rich at 218, so counts run high.
Ranks are the safer read; the pilot reports counts only, as the system does.)

### 2.2 Thai × street food × frying (pad thai)

Mapped 14/18. Unmapped: palm sugar, **fish sauce**, **eggs**, bean sprouts.
Top pairs: Rice ∩ Peanut 134, Rice ∩ Vegetable Oil (blend) 126,
Peanut ∩ Capsicum 124, Rice ∩ Capsicum 123, Rice ∩ Tamarind 122.
Note: **eggs have no FlavorDB entity at all** (Egg roll 842 is a dish, not an
egg). A core ingredient of one of the world's most cooked dishes is invisible
to the graph.

### 2.3 American × BBQ & grilling × smoking (pulled pork)

Mapped 14/16. Unmapped: Killer Hogs The Hot Rub, Killer Hogs BBQ sauce
(proprietary composites — composition unpublished, not decomposed).
Top pairs: Pepper ∩ Capsicum 132, Apricot ∩ Capsicum 124,
Garlic ∩ Onion 120, Apricot ∩ Pepper 114, Onion ∩ Capsicum 108.
(Capsicum again via substitution — paprika stands in as Capsicum 362.)

### 2.4 Bridges (11 ingredients in ≥2 cells)

| Ingredient | Cells | Molecules | Flag |
|---|---|---|---|
| Garlic | 4 | 143 | — |
| Water | 4 | 4 | THIN — no signal |
| Capsicum | 3 | 218 | VIA SUBSTITUTION (gochugaru, chili flakes, paprika all stand in as Capsicum 362) |
| Rice | 3 | 199 | — |
| Salt | 3 | 4 | THIN — no signal |
| Chive | 2 | 126 | — |
| Ginger | 2 | 251 | — |
| Onion | 2 | 180 | — |
| Radish | 2 | 113 | — |
| Sugar | 2 | 5 | THIN — no signal |
| Welsh onion | 2 | 94 | DEGENERATE — not signal |

### 2.5 Signatures (20 ingredients in exactly 1 cell)

- **Korean × fermentation:** Cabbage, Carrot (+ unmapped: fish sauce, saeujeot, water dropwort)
- **Thai × street food:** Lime, Peanut, Shallot, Shrimp, Tamarind, Tofu, Vegetable Oil (blend) (+ unmapped: palm sugar, eggs, bean sprouts)
- **American × BBQ:** Apple Cider Vinegar, Apricot, Honey, Mustard, Pepper, Pork, Vinegar
- **Chinese × home cooking:** Chicken, Pandan
- **Japanese × fermentation:** Soybean, Wheat

### 2.6 Empty cells — 42 of 45

Only 3 of the 45 matrix cells have an evidence dish (Korean × home cooking,
Thai × street food, American × BBQ & grilling). The other 42 have zero tagged
ingredients and are logged to the closure queue as `empty-cell` findings.

**Account coverage ≠ graph coverage.** The shortlist covers 24/45 cells with
*accounts*; the graph covers 3/45 with *evidence*. An account in a cell is a
promise; a breakdown in a cell is the tag. Every new chef breakdown fills
cells — the matrix is the work queue, and the empty cells are now findings,
not just a table in the shortlist file.

## 3. Top 3 new insights

1. **Fish sauce is the missing bridge.** It appears in 2 of the 5 evidence
   dishes (kimchi and pad thai — Korean fermentation and Thai street food) and
   has no FlavorDB entity at all. The graph is blind to the defining connector
   of two cuisines. Closing fish sauce (FooDB / published GC-MS) is the
   highest-value single entity addition in the queue, because it would
   immediately become a verified 2-cell bridge.
2. **The gold set falsifies "shared count = pairing quality" (§5 below).**
   Strawberry ∩ Cream is 5 shared molecules — but that is 100% of Cream's 5
   molecules. Chocolate shares 100% of its 13 molecules with Strawberry,
   84.6% with Coffee, 92.3% with Orange. Raw counts are capped by thin
   entities (Cream 5, Chocolate 13, Salmon 6, Peanut Butter 9). The missing
   metric is proportion-of-smaller-entity, and the missing work is closing
   thin entities — counts become trustworthy only when the entities are
   complete. A second class of mismatches (Salmon ∩ Lemon 1, Banana ∩ Peanut
   Butter 1, Lemon ∩ Chicken 25) pairs on fat / acid / texture, not shared
   aroma at all — that is the case for the Recipe1M signal (§6) and the
   heat/taste layer (§8).
3. **Capsicum is a 3-cell bridge made entirely of substitutions.** Gochugaru,
   dried chili flakes, and paprika all stand in as Capsicum 362 because the
   graph has no real chili entity (Chili 833 is chili con carne, a dish).
   The bridge is real culinarily and artificial in the data. It is
   substitution debt: closing a real chili entity (FooDB/papers) would convert
   a flagged bridge into a verified one — and would move the top-pair counts
   in all three pilot cells.

## 4. Feedback loop (wired in)

`flavor-system layer log` appends findings to `system/data/closure-queue.jsonl`
(deduped by ingredient+category). This run logged **50 new findings**: 8
unmapped ingredients (fish sauce, saeujeot, water dropwort, palm sugar, eggs,
bean sprouts, Killer Hogs rub, Killer Hogs sauce) + 42 empty cells. Queue is
now 75 entries. The loop is: breakdown → gap finding → closure queue → graph
update (supplemental layer) → re-run breakdown counts. The recipe command
already logs the same way; the layer command is the second producer.

## 5. Evals / gold set — what makes "bulletproof" measurable

**File:** `system/data/gold-set.json` (`gold-2026-12-07-v1`, 49 entries).
**Check:** `flavor-system gold` (`src/flavor_system/gold.py`).

- **Composition:** ~50 known pairings — classics + weird — seeded with every
  pairing already verified in Dec 2026 runs (Parmesan/pear 37, hazelnut 19,
  vanilla 53; apple+cinnamon 111; tomato+basil 116; soybean∩wheat 104; tomato∩onion
  118; corn∩tomato 130; the Hainan and layer-pilot pairs) plus consensus
  classics and weird pairings (strawberry+cream, chocolate+chili,
  salmon+lemon, banana+peanut butter) whose counts were computed as baselines
  at seed time.
- **Pass criteria (hard):** count equals the recorded baseline exactly.
  Deterministic DB — any graph change that moves a count FAILS until the
  baseline is version-bumped with an explanatory note. (Soft: band
  high≥40 / medium 15–39 / low <15 — mismatches are WARNINGS, not failures.)
- **First run:** 0 count failures, 18 band warnings. The warnings are the
  insight (§3.2): the band model is weak, counts are capped by thin entities,
  and the proportion view (shared / smaller entity's molecule count) rescues
  most mismatches. The gold set's job is regression, not taste — taste lives
  in the curation layer (§7).
- **Unresolved (4):** Mozzarella, Balsamic Vinegar, Watermelon, Feta Cheese
  have no FlavorDB entity — logged to the closure queue as entity work. Their
  4 gold entries are excluded until the entities exist.
- **Rule going forward:** `flavor-system gold` runs on every graph change
  (supplement build, layer change, FooDB ingestion). A red gold set blocks the
  change from being called done.

## 6. Second signal — Recipe1M co-occurrence

Molecule overlap says "could pair"; real-recipe co-occurrence says humans
"actually pair" them. The comparison is the insight engine:

- **Agreement (both high):** confirmed pairings — the chemistry story and the
  human story coincide.
- **High overlap, low co-occurrence:** novel pairings — chemistry says it
  should work, nobody cooks it yet. Candidates for the "weird" content lane.
- **Low overlap, high co-occurrence:** overrated-by-chemistry pairings — they
  work for reasons outside shared aroma (fat, acid, texture, contrast,
  tradition). These are the cases the heat/taste layer (§8) must explain.
- **Design:** Recipe1M (Salvador et al. 2017, MIT — research-only license,
  fine for this work). Ingest recipe ingredient lists → co-occurrence matrix
  over ~1M recipes → normalize (Jaccard or PMI — TBD at build time, documented
  then) → join against molecule-overlap counts per pair → classify into the
  three buckets above. Disagreements are flagged as insight candidates, never
  silently resolved in either direction.
- **Micro-pilot (this run):** the method was piloted on the 5-dish evidence
  corpus as a stand-in (Recipe1M itself is not yet acquired — see open items).
  18 pairs tested: 7 AGREE-high (garlic–ginger, garlic–onion, ginger–rice,
  garlic–rice, capsicum–rice, garlic–Welsh onion, ginger–Welsh onion), 0
  outright disagreements, 11 mixed (single-dish occurrences — co-occurrence
  of 1/5 cannot adjudicate anything). Honest read: at n=5, only agreements
  are interpretable; the pipeline mechanics work, but real adjudication needs
  Recipe1M scale. **Open:** acquire Recipe1M (official site distribution;
  FooDB was 403 from this VM, so verify access before promising a date).

## 7. Curation as training signal

His keep/kill decisions — and kills as negative examples — feed back into the
graph as a preference layer, so the graph learns his taste on top of chemistry.

- **Storage:** `system/data/curation.jsonl` — one JSON object per decision:
  `{date, source, item_type, item_a, item_b, decision: keep|kill, note}`.
  Seeded with the 3 explicit decisions on record: keep apple+cinnamon, keep
  tomato+basil, **kill Parmesan+Vanilla** ("rejected as rage bait despite 53
  shared molecules").
- **Weighting (implemented in `src/flavor_system/curation.py`):** kills
  EXCLUDE the pairing from recommendation lists and are negative eval cases
  (the graph must not surface a killed pairing in top-N). Keeps break exact
  ties in favour of kept items. Taste never overrides chemistry: a keep cannot
  overtake a pairing with a higher shared count. The preference layer never
  touches molecule counts — it only re-ranks lists.
- **Verified:** a synthetic ranking (Vanilla 53, Cinnamon 40, Pear 37) comes
  back as Cinnamon (keep), Pear — Vanilla removed. `ask top` applies the
  layer automatically.
- **Scope guard:** only his explicit curation decisions are recorded. No
  preference tracking of anything else — no inferred taste, no click/hover
  signals, no implicit feedback. A decision with no source does not exist.

## 8. Cooked / heat layer

Raw-ingredient molecules change under heat (Maillard, caramelization, fat
rendering) plus taste dimensions beyond aroma (umami, heat, sour). This is a
second layer over the raw graph: heat-transformed molecule sets per technique.

- **Schema (designed, not yet built):** a heat-transform record is
  `{entity_id, technique, added: [molecules], removed: [molecules],
  changed: [molecules with direction], source: paper, confidence}`.
  `added`/`removed` are molecule names with PubChem CIDs verified before
  ingestion (same rule as the supplemental layer). Technique values come from
  the layer vocabulary (grill, fry, slow-cook, ferment, smoke, bake, steam).
  Fermentation is a transform too (microbial, not thermal) and uses the same
  record shape.
- **Worked example — garlic, raw → roasted (sourced):** Seo & Joo 2007,
  *J. Korean Soc. Food Sci. Nutr.* 36(3): garlic roasted with soybean oil at
  180 °C for 5 min — total sulfur compounds fell to **20%** of raw; **10
  pyrazines** newly generated (2-methylpyrazine, 2,6-dimethylpyrazine,
  2-ethyl-5-methylpyrazine, 3-ethyl-2,5-dimethylpyrazine, …), none present in
  raw garlic or the oil — generated from thermal interaction of sugars and
  flavor precursors. With sesame oil, diallyl disulfide disappeared
  completely while diallyl sulfide / methyl allyl disulfide / dimethyl
  trisulfide rose. Corroborated by the review in *Exp. Ther. Med.* 2019
  (10.3892/etm.2019.8394): heating decomposes thiosulfinates (allicin
  family); nitrogen compounds (pyridines, pyrazines) are generated; black
  garlic is aldehyde-dominant. **The honest limit:** the example is
  directional (compound classes + named pyrazines), not a full transformed
  molecule set — CIDs for the pyrazines must be verified via PubChem before
  ingestion, and a complete raw→roasted set needs the paper's full compound
  table, not the abstract.
- **Why it matters:** the same ingredient raw vs grilled vs fermented is a
  different pairing object. Garlic-raw pairs on sulfur; garlic-roasted pairs
  on pyrazines (coffee, chocolate, toasted notes). The heat layer is what lets
  the graph answer "what pairs with *roast* garlic" instead of "what pairs
  with garlic".
- **Content engine (Eugene's call):** each heat transformation is a content
  idea — same ingredient raw vs grilled vs fermented = three cards, each with
  its own pairing map. The heat layer and the card pipeline are the same work.
- **Open:** build the transform store (one ingredient first — garlic, the
  worked example above); define the pairing computation over transformed sets
  (transformed set replaces the raw set for that technique, with the raw set
  kept as the fallback); decide whether transformed sets get their own gold
  entries.

## 9. Query layer

The graph is askable — a small structured interface so any agent can query
without touching SQL. Implemented in `src/flavor_system/ask.py`:

```
flavor-system ask top <ingredient> [--cell cuisine:context[:technique]]
    top pairings, optionally restricted to entities tagged in one cell;
    curation applied (kills removed, keeps marked)
flavor-system ask bridge --cell-a <cell> --cell-b <cell>
    ingredients tagged in BOTH cells
flavor-system ask missing <ingredient> [<ingredient> ...]
    which of these are unmapped / thin / fuzzy in the graph
```

Verified this run:

- `ask top Garlic --cell Korean:"home cooking":fermentation` →
  Onion 120 (#1), Chive 113 (#2), Cabbage 106 (#9), Carrot 106 (#10).
- `ask bridge --cell-a "Korean:home cooking" --cell-b "Thai:street food"` →
  Rice, Garlic, Chive, Radish, Capsicum, Water.
- `ask missing "fish sauce" "palm sugar" "garlic" "eggs"` →
  garlic mapped (143); fish sauce, palm sugar, eggs UNMAPPED.

Deliberately small: three query forms, structured arguments, no natural-language
parsing. New query forms get added only when an agent actually needs them.

## 10. Recipe-percentage model — ratios decide what comes through

Eugene's call (voice, 2026-12-06): percentages must work in the food graph
too, for recipes. His example: a curry at 1:1000 ratio to rice loses its
flavor. He wants reverse-engineering back and forth with existing recipes:
what should be accented, and which notes a recipe actually brings out.
Mirrors the coffee blend model; one structural difference: a blend is a
closed system (percentages sum to 100% and stay put), a recipe is an open
system (water evaporates, fat renders, heat destroys and creates molecules),
so recipe weights are **starting ratios, not conserved quantities**. The
weighted profile is the pot at assembly; the heat layer (§8) models the move.

### 10.1 Definitions (share-only until OAV lands)

- **Weight:** mass fraction w(i) = grams(i) / total grams. Quantities come
  only from real recipes; unit→gram conversions use standard culinary
  averages and are flagged on every row they touch.
- **Voice:** voice(i) = w(i) × |molecules(i)|. A molecule's weight = the sum
  of the mass fractions of the ingredients containing it.
- **Total weight** ranks ubiquity (molecules in many ingredients);
  **unique voice** ranks distinctiveness (molecules only one ingredient
  brings). Both are reported; neither alone is the accent.
- **Punch-above-mass** = voice% ÷ mass%. >1 means the ingredient's chemistry
  outweighs its bulk.
- **Intensity:** percentage × OAV, when OAV data exists. Without OAV, the
  model is share-only — relative contribution, not perceived intensity —
  and is labelled as such on every output.
- **Accent classes:** dominant (high voice share), accent (low mass, high
  unique voice), buried (molecules exist but mass fraction crushes them),
  silent (in the recipe but 0 unique molecules — pure reinforcement).

### 10.2 Reverse-engineer mode

Parse an existing recipe's quantities → weighted profile → highlight what
dominates, what is buried, and what the graph cannot see. The gaps are
reported **with** the highlights, never omitted: a recommendation from the
graph alone over-accents what the graph can see and misses what it cannot
(ketchup: tomato/onion, while sweetness is invisible).

### 10.3 Pilot results (2026-12-06, full write-up in
`recipe-percentage-pilot-2026-12-06.md`)

- **Hainan master stock** (4,662.8 g pot): chicken 84.50% of voice at 31.61%
  of mass — the stock IS chicken. Ginger is the accent engine: 1.29% of mass,
  6.59% of voice, 122 unique molecules, 5.11× punch-above-mass. Water is the
  carrier: 64.34% of mass, 5.25% of voice, 0 unique. Scallion contributes
  nothing unique (0 unique molecules — degenerate, as flagged Dec 6).
  Garlic is buried by mass (143 molecules, 0.75% voice). **Pandan is the OAV
  contrast case:** share-only says invisible (0.012 unique voice vs ginger's
  1.570, ~130× quieter), but 2-AP's OAV is 718–1080 — by OAV, plausibly the
  loudest single aroma in the pot. Share-only and OAV give opposite answers
  for the same ingredient; the share-only model is a floor, not the answer.
- **Heinz ketchup, reverse-engineered:** mapped union 345 molecules (347
  with the supplemental HFCS/corn-syrup layer). Tomato is the base (137
  unique, 39.7% of union); **onion powder is the lever** (60 unique
  molecules from the #7 ingredient by weight — a small increase moves the
  most uniques); vinegar is the brightness lever (12 unique). Native view:
  4 of 8 label positions unmapped, including #3 HFCS and #4 corn syrup by
  weight. The supplemental layer makes the sweeteners visible (3 sugar
  molecules) but the remaining gap is a **dimension gap, not an entity
  gap** — sweetness is taste, and the graph has no sweetness-intensity
  measure.
- **The 1:1000 illustration:** at 0.1% mass, a 250-molecule ingredient's
  voice share is ≈0.13% against rice — even the most molecule-rich
  ingredient disappears at 1:1000. Formula arithmetic on his stated ratio,
  not a measured claim.
- **Common-core fragility:** no molecule is in all 9 pot ingredients; the
  12-molecule core from the Dec 6 Hainan doc holds only for the five main
  ingredients. Common-core size is a property of the ingredient set, not of
  the dish.

### 10.4 Non-linearities (same list as the coffee model)

Cooking moves the weights (leaching, rendering, Maillard — raw sets don't
contain the created compounds); masking; logarithmic perception; thin
entities cap everything they touch; conversion error (±10–20% on small
items) does not change any dominance ranking in the pilot — the gaps between
ranks are 5–100×.

### 10.5 Calibration & content

His palate is ground truth (same loop as coffee §7 curation). Content angle:
**"the ratio dial"** — same recipe, different ratios, taste the shift.
Next build: a `recipe accent` engine command; OAV integration per molecule
when OAV data lands; Recipe1M quantities as a second signal for typical
ratios.

## 11. What remains open

1. **FooDB access** — 403 from this VM; retry the bulk dump (86.66 MB,
   CC BY-NC 4.0) when access works. The pilot is paper-sourced throughout.
2. **Recipe1M acquisition** — download + ingest + co-occurrence matrix; verify
   access first (same VM-access risk as FooDB).
3. **Closure queue, next round** — 75 entries: fish sauce (highest value —
   would become a verified 2-cell bridge), eggs, palm sugar, bean sprouts,
   saeujeot, water dropwort, Killer Hogs composites, lactic/citric acid,
   lactose, disodium inosinate/guanylate, potassium chloride, corn flour;
   gold-set entity work (Mozzarella, Balsamic Vinegar, Watermelon, Feta
   Cheese); 42 empty cells.
4. **Thin-entity completion** — Cream (5), Chocolate (13), Salmon (6),
   Peanut Butter (9) cap every count they touch; closing them is what makes
   gold-set counts trustworthy.
5. **A real chili entity** — converts the Capsicum substitution bridge into a
   verified bridge and moves top-pair counts in all three pilot cells.
6. **Vocabulary v2** — poaching, stir-fry, pantry/condiment context; decide
   the processed/snack question (ingredient-origin tagging vs dish-evidence
   tagging).
7. **Heat-layer build** — transform store (garlic first), pairing over
   transformed sets, gold entries for transformed pairings.
8. **Graph coverage** — 3/45 matrix cells have evidence dishes. Each new chef
   breakdown fills cells; priority order from the v2 file: Japanese × street
   food, Korean × BBQ, Mexican × fine dining (hardest — may stay empty;
   document as such).
9. **Percentage-model build** — `recipe accent` engine command; OAV
   integration per molecule as OAV data lands; Recipe1M quantities as a second
   signal for typical ratios; ketchup form-variant flags (Tomato Concentrate
   vs fresh Tomato, Onion Powder vs Onion) as closure-queue candidates.

## 12. Verification performed

- `flavor-system layer report` — 5 dishes, 149 tags, all numbers above are
  its output (deterministic; re-runnable).
- `flavor-system gold` — 49 entries, 0 count failures, 18 band warnings.
- `flavor-system regression` — PASS (Parmesan 165 / 37 / 19 / 53) after all
  changes. The layer system touches no DB; the gate is native-only.
- `flavor-system layer log` — 50 new queue findings (8 unmapped + 42
  empty-cell), deduped against existing entries.
- Curation — synthetic ranking test: kill excludes, keep tie-breaks.
- Ask — all three query forms verified against live output above.
- Percentage model — pilot script reproduces the gate independently
  (165/37/19/53); `flavor-system regression` PASS after this work; pandan
  overlaps re-verified (Chicken∩Pandan 1, Ginger∩Pandan 4, Rice∩Pandan 3);
  Heinz union recomputed from the live DB (345 native, 347 with supplemental).
- Rollback — layer system is a single JSON file + code; deleting
  `data/layers.json` removes all tags. Native DB mtime unchanged (Dec 5);
  supplemental layer untouched by this work.

## Files

- `system/data/layers.json` — layer-tag store v1 (5 dishes, 149 derived tags)
- `system/src/flavor_system/layers.py` — loader/validator, clustering, queue logging
- `system/src/flavor_system/gold.py` + `system/data/gold-set.json` — eval set (49 entries)
- `system/src/flavor_system/curation.py` + `system/data/curation.jsonl` — preference layer (3 seeded decisions)
- `system/src/flavor_system/ask.py` — query layer (top / bridge / missing)
- `system/scripts/seed_gold.py` — gold-set seeder (re-runnable for version bumps)
- `system/scripts/recipe_percentage_pilot.py` — percentage-model computation (re-runnable)
- `flavor-research/recipe-percentage-pilot-2026-12-06.md` — pilot results (Hainan + Heinz)
- `system/data/closure-queue.jsonl` — 75 entries (50 new from this work)
- `system/README.md` — updated with the new commands
