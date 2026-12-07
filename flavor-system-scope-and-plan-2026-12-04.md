# Flavor Pairing System — Scope & Plan (2026-12-04)

Source: voice interview with Eugene, 2026-12-04 (one question at a time). This is the reference doc for both Eugene's review and Lloyd's build work. Interview plan + raw answers: flavor-system-interview-plan-2026-12-03.md (same folder).

## What it is
A Flavonomics-style flavor pairing system that works **forwards and backwards from one data product**:
- **Forward:** explore pairings, generate dish concepts, Flavonomics-style charts for any ingredient.
- **Backward:** reverse-engineer published dishes/recipes — e.g. a Michelin-star or celebrity chef posts a dish on Instagram, the system dissects it and highlights the flavor elements.
- **Mimicry:** combine items to make something taste like a different item (flavor bridges).
- **Learning:** deep flavor science throughout (Eugene: PhD in drug development — "right up my alley").
- Content is a first-class output, not an afterthought.

## Success criteria
1. A **working prototype Eugene can cook with** in his own kitchen (he tests things himself).
2. Something **polished enough to share publicly** — the content play.

## Audience
- **Dogfood first (Rick Rubin rule):** built for Eugene's palate. "If I don't like it, no one else will."
- No need to scale to a billion people. Goal: resonate with others interested in this the way he is.

## Depth & science
- **Go as deep as possible to start** — full chemistry: compounds, mechanisms, pairing scores. Curate/cut later so the story doesn't lose the plot.
- Flavonomics-style charts for any ingredient, backed by the underlying chemistry.
- No invented OAV numbers (standing rule from the Parmesan work).

## The core lens: "Why is this delicious?"
- Every breakdown — Michelin-star dish or junk/fast food — answers **why is this delicious**, with the flavor graph showing the answer.
- **Dual lens on every visual (his yes, 2026-12-04):**
  1. Objective: why it's delicious (science/pairing view).
  2. Subjective: "if you like X you might love this / if you hate XYZ you'll hate this" — taste is a subjective POV, and his voice is built in.

## Two-way scoring (design rule, Eugene 2026-12-06)
Every recipe breakdown gets **both** scores from now on — same dish, two reads.
The point: seed the graph so it shows how to make chefy food more nutritious
*and* how to make nutritious food more delicious.

- **Deliciousness (D)** — from the existing pairing engine: pairwise
  shared-molecule counts across mapped ingredients with >5 molecules (thin
  ingredients listed, not scored). Reported as D-mean (unweighted mean
  pairwise shared), D-weighted (mass-weighted, per the recipe-percentage
  model), top pair, and participation (% of ingredients in a ≥20-shared
  pair). Bands, descriptive from observed runs (Phase 2 top pairs 104–130;
  Hainan chicken∩rice 49): <20 thin, 20–60 moderate, 60–100 strong,
  >100 exceptional.
- **Nutrition (N)** — NEW, deterministic only. Computed from USDA FoodData
  Central SR Legacy per-100g values (local copy:
  `system/data/usda_sr_legacy/`, downloaded 2026-12-06), scaled by as-added
  grams, per serving. Components vs FDA Daily Values (2,000-kcal diet):
  fiber 28g, protein 50g, sodium 2,300mg, saturated fat 20g, total sugars
  50g. N-index = mean of five capped components (fiber/protein %DV capped
  at 100; sodium/satfat/sugars as 100 − %DV, floored at 0). Equal weights are
  a stated CONVENTION, not a measurement — components are always shown
  alongside the index. Plant diversity = count of distinct plant ingredients,
  reported as a count, not folded into the index.
- **What N does NOT measure:** micronutrients, processing level, glycemic
  response (no GI data in USDA SR), amino-acid completeness, cooking losses.
  Anything unmeasurable is a labeled gap, never a guessed number.
- **Rule 1 — chef recipes → nutrition lens:** identify the highest-flavor,
  lowest-nutrition ingredients and propose substitutions that preserve
  shared-molecule counts. (Pilot: heavy cream is nearly flavor-inert —
  5 molecules — so swapping it for whole milk preserves flavor while
  cutting saturated fat ~92%.)
- **Rule 2 — nutritionist recipes → flavor lens:** identify thin flavor
  pairs and propose additions that raise shared-molecule counts without
  breaking the nutrition profile. (Pilot: 10g ginger lifts the Kylie rice
  D-mean 110.4 → 114.0 at ~0 kcal.)
- **Rule 3 — both-high flag:** recipes with D-band strong or exceptional
  AND N-index ≥ 60 are flagged as a distinct category. Threshold is a pilot
  convention, stated, not a measurement.
- Pilot run + full numbers: `two-way-scoring-pilot-2026-12-06.md`;
  re-runnable: `uv run python system/scripts/two-way-scoring-pilot.py`.
  Known pilot limitation, flagged: the N-index rewards absence of negatives
  as much as presence of positives (a low-fiber dish can still score ~65 via
  near-perfect sodium/satfat/sugar components). V2 candidate: a fiber-density
  floor or per-100-kcal fiber term. Not changed mid-pilot.

## Data storytelling standard
- The **so-what comes first**. In a single snapshot the viewer must understand why it matters / what he's telling them.
- No fantastical data visualizations without a so-what. No slop.

## Output format
- **Polished visuals he'd post** — screen-first; the same visual doubles as his kitchen reference.
- Print version deferred (only if a real need shows up).

## Recipe generation mode
- **Target-flavor bridge:** pick a loved target profile (his example: pizza), and the system suggests swaps/pairings to make a healthy thing he hates eating taste more like it — science + his like/dislike filter visible.

## Data sources
- NC-licensed datasets (FlavorDB CC BY-NC-SA 3.0, FooDB CC BY-NC 4.0, Recipe1M research-only) — research-first; permission later only if commercializing (he doesn't expect to).
- Published recipes pulled in (APIs exist for this) — dissected as inputs.
- Graph theory to connect the dots (FlavorGraph code Apache 2.0; Ahn CC BY 4.0).

## Explicitly out of scope (for now)
- **No preference tracking / learning.** One-off creations each time; high volume for content and interest. Revisit only if he asks.
- Print/kitchen-sheet format (deferred, not killed).

## Work already done (pre-interview)
- Parmesan Flavonomics chart reproduced from FlavorDB entity 78 (165 molecules; 6/10 top notes present; arc degrees visual estimates). ~/workspace/flavor-research/parmesan/
- Overlaps scored 2026-12-03: Parmesan∩Pear 37 (111/787), ∩Hazelnut 19 (273/787, nested), ∩Vanilla 53 (75/787) — vanilla the stronger bridge. ~/workspace/flavor-research/pairing-2026-12-03/
- Hooks/formats deep dive (main chat, 2026-12-04): ~/workspace/goals/30m-liquid-in-3-years/files/flavor-food-hooks-deep-dive-2026-12-04.md — chart carousels (authority) vs serialized pairing experiments (growth) both identified; bridge format = "Day N Food Pairing Experiments."

## Infrastructure (proposed 2026-12-04, Eugene: "Yeah, that sounds good")
- **Build:** on Lloyd's VM in ~/workspace/flavor-research/. Python (uv) for data/graph/scoring; TypeScript (pnpm) for visuals later. Data as local files (SQLite/DuckDB) first — no server.
- **Deploy, phased:** (1) No deploy — visuals generated locally, delivered in chat; NC data stays local/research-only. (2) Muse Space (phone-openable web page, screen-first) once the prototype earns it. (3) Railway API + Postgres (Downfor pattern) only if it needs to be always-on or multi-user.
- **Test:** Lloyd's loop = regression vs the Parmesan baseline + cross-checks against FlavorDB's own pages. Eugene's loop = kitchen testing ("does the math hold?"); verdict feeds the visual's subjective layer, not a preference model.

## Determinism & anti-hallucination (Eugene's question, 2026-12-04)
- **Deterministic core:** all pairing claims come from database lookups + graph math computed by code (set intersections, shared-molecule counts, ranks) — same inputs, same outputs, reproducible. The LLM narrates and curates; it never invents molecules, counts, or OAV values.
- **Traceability:** every molecule traces to a FlavorDB entity ID + PubChem CID; every chart carries source links (as in the Parmesan/pairing files).
- **Reverse-engineering a recipe:** parse ingredients → map each to a FlavorDB entity (exact match, or explicitly flagged unmapped — never silently guessed) → compute overlaps from the graph. Unmapped ingredients are reported as gaps, not filled in.
- **Generation:** graph traversal with explicit, inspectable scoring rules (shared compounds, ranks), not free-form invention.
- **Validation:** Parmesan case as regression baseline; counts cross-checked vs FlavorDB pages; estimates labelled (arc degrees = visual estimates; Pear∩Hazelnut 103 = count-only). Eugene's kitchen verdict is the ground truth for taste claims.

## First test set (Eugene's picks, voice 2026-12-04)
- **Phase 1 — graph validity:** chemical profiles of 5 standalones, chosen so the pairings are combinations OF the standalones: **apple, cinnamon, tomato, basil, lemon**.
- **Phase 2 — dogfooding:** 2 classic pairings from the standalones (**apple + cinnamon**, **tomato + basil**) + 3 recipe breakdowns (**Doritos** — his pick over a hamburger, fewer ingredients; **Heinz ketchup** — his pick for #2; **soy sauce** — his pick for #3 ("That sounds interesting"); guacamole explicitly out, margherita pizza dropped, his calls 2026-12-04).
- Parmesan + vanilla explicitly OUT ("weird combination … rage bait clicks"). Classics first; "then we can get weird."

## Still open (not decided in the interview)
- Content format mix: chart carousels vs experiment series vs both; who cooks/tests on camera.
