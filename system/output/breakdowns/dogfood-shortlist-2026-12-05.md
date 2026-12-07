# Flavor dogfood shortlist — from the Dec 5 pairwise matrices (prepared 2026-12-05)

Source: the three verified pairwise matrices in this folder (`doritos.md`,
`heinz-ketchup.md`, `soy-sauce.md`) — FlavorDB local snapshot, shared-molecule
counts only, no OAV data. Nothing new was computed for this sheet; it only
ranks what the matrices already say into tests you can run in a kitchen.
Thin entities (†, <10 molecules) and unmapped label items stay flagged gaps,
per the grounding rule. No substitutions applied.

## The three tests (pick one, or none)

### 1. Tomato + onion (118 shared) — Heinz's real engine
- **What the matrix says:** tomato∩onion = 118 is Heinz's strongest pair,
  dwarfing tomato∩vinegar = 35. The label's headline (tomato + vinegar)
  is not where the overlap lives.
- **Kitchen test:** two small batches of a plain tomato base, same salt:
  A) tomato + finely diced onion, slow-sweated; B) tomato + vinegar,
  no onion. Taste blind if you can. Prediction from counts only:
  A reads rounder/more "ketchup-like" than B.
- **Why it's a good first dogfood:** cheap, fast, and it tests the
  system's most counterintuitive claim.

### 2. Corn + tomato (130) with the onion–garlic block (120) — Doritos' savory web
- **What the matrix says:** corn∩tomato = 130 is Doritos' top pair;
  onion∩garlic = 120, tomato∩onion = 118, corn∩onion = 105,
  corn∩garlic = 102. Corn∩cheddar is only 49 — the headline
  "nacho cheese" pairing is weaker than the allium/tomato web.
- **Kitchen test:** a dry seasoning or quick salsa in two versions:
  A) corn + tomato + onion + garlic; B) corn + cheddar only.
  Prediction: A tastes more complete/"Doritos-like" without any cheese.
- **Caveat printed on the chart stands:** bell peppers and MSG are gaps
  (see substitution call below), so A is an approximation, not a clone.

### 3. Cheddar + romano (116) — the cheese pair that actually overlaps
- **What the matrix says:** cheddar∩romano = 116, the strongest
  cheese–cheese cell; both pair weakly with corn (49 / 36).
- **Kitchen test:** taste cheddar alone, romano alone, then a 50/50 blend
  on the same plain base (cracker or corn chip). Prediction: the blend
  reads as one coherent flavor rather than two competing ones.
- **Why include it:** zero cooking, isolates one cell of the matrix.

## The two substitution calls (optional, default = no)

Both were left as gaps in the Dec 5 run. Flipping either re-runs that
breakdown with the substitution labelled as such — counts would change,
and the chart would say so.

1. **Skimmed Milk → Milk** (Doritos gap list includes "skim milk").
   Approving adds a dairy row/column to the Doritos matrix next to
   whey† (4 molecules) and buttermilk (16). Denying keeps it a gap.
2. **Capsicum → bell peppers** (Doritos gap list includes "bell peppers";
   FlavorDB's Capsicum entity exists). Approving adds a pepper
   row/column; denying keeps it a gap.

## What this sheet does not claim

Shared-molecule count is not deliciousness — no OAV, no concentration,
no cooking chemistry. These are hypotheses ranked by overlap, which is
exactly what the dogfood tests are for. Results either way are useful:
a miss tells us where count-only ranking breaks.
