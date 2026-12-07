# Phase 2 substitution impact preview — Doritos (prepared 2026-12-05, research stage)

Status: **preview only — nothing has been re-run into the charts.** The published
Phase 2 results (`phase2-breakdown-results-2026-12-05.md`) and pairwise matrices
(`system/output/breakdowns/`) still use NO substitutions: skim milk and bell
peppers stay flagged gaps. This file answers, deterministically, what would
change if Eugene confirms either flagged substitution, so the confirm/deny call
is one line with known consequences.

Engine: local FlavorDB snapshot (`system/data/flavordb.sqlite`, 935 entities,
2026-12-04). Counts only — FlavorDB has no OAV data. Every number below is a
set intersection over PubChem IDs, cross-checked two ways on the same DB:
direct SQLite query and `uv run flavor-system pair <A> <B>`.

## 1. Capsicum for bell peppers — MATERIAL: changes the headline

- Entity: Capsicum (362), alias "capsicum", synonyms "Sweet Pepper",
  natural source *Capsicum Annuum* (the bell-pepper species), 218 molecules.
- Overlaps with the 10 mapped Doritos entities:
  - Tomato ∩ Capsicum = **138** (engine: rank #21/934 for Tomato)
  - Corn ∩ Capsicum = **130** (engine: rank #6/934 for Corn)
  - Onion ∩ Capsicum = 108
  - Garlic ∩ Capsicum = 101
  - Cheddar Cheese ∩ Capsicum = 43
  - Romano Cheese ∩ Capsicum = 33
  - Buttermilk 5, Sugar 5, Salt 4, Whey 4 (thin-entity noise)
- Consequence if approved: Tomato∩Capsicum (138) becomes Doritos' **new top
  pair**, displacing Corn∩Tomato (130) as the headline "why is this delicious"
  cell, and Corn∩Capsicum (130) ties the current top. The hot block in the
  matrix gains a fourth member (corn–tomato–onion–garlic–capsicum).
- Caveat that stays his call: "Capsicum" in FlavorDB is the species-level
  entity (sweet pepper), not a bell-pepper-specific cultivar entry. Approving
  it is a species-level substitution, labelled as such on-chart.

## 2. Skimmed Milk for skim milk — IMMATERIAL: changes nothing numerically

- Entity: Skimmed Milk (93), alias "milk-skimmed", 5 molecules (thin entity).
- Overlaps with all 10 mapped Doritos entities: **0 across the board**
  (Corn 0, Cheddar 0, Salt 0, Whey 0, Buttermilk 0, Romano 0, Tomato 0,
  Onion 0, Sugar 0, Garlic 0).
- Consequence if approved: one extra dead thin row/column in the matrix,
  same visual story as Salt/Whey. No pair ranking changes. Approving or
  denying it is purely a labelling-hygiene call.

## Recommendation framing (decision stays Eugene's)

- Skimmed Milk: either way is fine; deny keeps the exact-match rule cleanest
  at zero cost to the story.
- Capsicum: this is the real call. Approve = richer, species-level matrix
  with a new top pair (138) and a labelled substitution. Deny = current
  charts stand as-is, bell peppers remain a named gap.

If Capsicum is approved, the re-run is mechanical: add entity 362 to the
Doritos mapped set, regenerate `doritos.md`/`.svg` via `make_matrices.py`,
and stamp the substitution on-chart. No other breakdown is affected
(Heinz and soy sauce have no bell-pepper/skim-milk label items).
