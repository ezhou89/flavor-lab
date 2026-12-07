# Dogfood Test #1 — Is tomato+onion really Heinz's engine? (prepared 2026-12-05)

Why this test: Phase 2's surprise finding. In Heinz ketchup the strongest
pairwise overlap is **Tomato ∩ Onion = 118**, not the headline
Tomato ∩ Vinegar = 35 (`system/output/breakdowns/heinz-ketchup.md`). The same
118 pair also sits in Doritos' hot block. Counts only, no OAV — so the math
says "these share a lot of molecules"; only Eugene's palate says whether that
reads as delicious. Per the scope doc: dogfood-first (Rick Rubin rule),
his kitchen verdict is ground truth for taste claims, verdict feeds the
visual's subjective layer, no preference tracking.

## The test (one pan, three spoons, ~20 minutes)

Base: one batch of plain cooked tomato (e.g. canned crushed tomato simmered
10 min with a pinch of salt — keep it deliberately boring; no sugar, no herbs).

Split into three warm ramekins:
- **A — Control:** tomato base alone.
- **B — The 118:** tomato base + finely minced onion sweated soft in a little
  neutral oil, stirred in (roughly 1 part onion to 4 parts tomato by volume).
- **C — The 35:** tomato base + distilled white vinegar, a teaspoon at a time
  to a clearly tart-but-not-harsh level (note how many teaspoons).

Taste A → B → C, then B → C back-to-back. Water between. Same temperature.

## What to record (dual lens, per scope)

Objective (does the pairing math show up on the palate?):
- Does B taste more "complete / savory / round" than A in a way C doesn't?
- Does C read as brighter/sharper but thinner than B?
- Any pair that tastes like *more than the sum* — and which?

Subjective (his voice, for the visual):
- "If you like ___ you'd love B / if you hate ___ you'll hate C" — one line each.
- Would you cook B again on purpose? Yes/no, one line why.

## Honesty notes

- Shared-molecule counts (118 vs 35) measure chemical overlap in FlavorDB,
  not perceived intensity. A null result (B ≈ A) is a real finding: it would
  say count-overlap alone doesn't predict deliciousness for this pair, which
  is exactly what the dogfood loop exists to learn.
- Onion preparation matters (raw vs sweated vs caramelized are different
  chemistry in the pan; FlavorDB's Onion entity is one entry). Sweated-soft
  is the closest kitchen analogue to "onion powder" on the Heinz label —
  note any deviation he chooses.
- No molecules, counts, or OAV values are claimed beyond the Phase 2 run.

## After the verdict

- Verdict + one-line subjective take get appended to the Heinz breakdown
  visual as its subjective layer (objective chart unchanged).
- If B wins: next candidate test is Corn ∩ Tomato (130, Doritos' top pair)
  or Onion ∩ Garlic (120). If B flops: the count-vs-taste gap itself becomes
  the content ("the math said 118, my mouth said no").
