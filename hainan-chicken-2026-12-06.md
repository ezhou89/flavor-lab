# Hainanese chicken — flavor-system run (2026-12-06)

Run in response to Eugene's master-stock question (main chat, 2026-12-06T01:06Z).
Deterministic local FlavorDB engine only (`~/workspace/flavor-research/system/`),
regression gate re-verified before the run: Parmesan 165 / ∩Pear 37 / ∩Hazelnut 19 /
∩Vanilla 53 — PASS. Counts only; FlavorDB has no OAV data, so nothing here is a
perceived-intensity claim.

## Ingredient mapping (exact-match only)

- chicken -> Chicken (entity 272, Meat, 131 molecules)
- ginger -> Ginger (entity 333, Spice, 251 molecules)
- scallion -> Welsh onion (entity 472, Vegetable, 94 molecules) — see flag below
- garlic -> Garlic (entity 259, Herb, 143 molecules)
- rice -> Rice (entity 55, Cereal, 199 molecules)
- pandan -> **NO exact FlavorDB entity. Gap, not substituted.** The system cannot
  quantify pandan's contribution; the master-stock recipe's pandan step stands on
  culinary tradition, not on this data.

## Pairwise shared molecules

| Pair | Shared | Note |
|---|---:|---|
| Chicken ∩ Rice | 49 | Rank #13/934 for Chicken — strongest chicken pair in the dish |
| Chicken ∩ Ginger | 34 | Rank #45/934 for Chicken |
| Chicken ∩ Garlic | 19 | Rank #158/934 for Chicken |
| Chicken ∩ Welsh onion | 12 | Rank #412/934 for Chicken — exactly the 12 all-ingredient molecules |
| Ginger ∩ Garlic | 104 | |
| Ginger ∩ Rice | 122 | |
| Garlic ∩ Rice | 103 | |
| Ginger ∩ Welsh onion | 94 | = all 94 Welsh-onion molecules (see flag) |
| Garlic ∩ Welsh onion | 94 | = all 94 (see flag) |
| Rice ∩ Welsh onion | 94 | = all 94 (see flag) |

Shared by ALL five mapped ingredients: 12 molecules — 2,3-butanedione,
2-Phenylethanol, 3-(Methylthio)propionaldehyde, 4-Hexen-3-One, betaine,
CID 644104, Cyclopentanone, Ethyl Vinyl Ketone, indole, methanethiol,
Propionaldehyde, thiamine.

## Flags (honesty notes)

- **Welsh onion (scallion) is degenerate in FlavorDB:** every one of its 94
  molecules also appears in Ginger, in Garlic, and in Rice individually, and its
  "top pairings" list is 94-shared across the board. Treat scallion pair counts
  as include-but-flag (same handling as Phase 2 thin entities) — do not read
  94 as "scallion pairs with everything."
- **Pandan is unmapped.** No number in this file says anything about pandan.
- Ginger (251) and Rice (199) are molecule-rich entities, so their raw overlap
  counts run high against everything; ranks (where given) are the safer read.

## What it suggests for the master stock (dogfood-first, Eugene's palate decides)

- The stock-into-rice move is the dish's strongest chicken pairing by the math
  (Chicken∩Rice 49, #13 of 934) — consistent with the recipe's skim-fat +
  stock-cooked rice being where the payoff lands.
- Ginger is the aromatic that actually overlaps the chicken (34 vs garlic 19,
  scallion 12) — if a batch tastes flat, ginger freshness/quantity is the first
  lever the data points to, before adding more garlic or scallion.
- A clean A/B dogfood test if he cooks it: rice cooked in stock vs rice cooked
  in water + skimmed fat only. The math predicts the stock version reads more
  "complete"; his verdict is ground truth, per the Rick Rubin rule.

## Reproduce

```bash
cd ~/workspace/flavor-research/system
uv run flavor-system regression
uv run flavor-system recipe "chicken,ginger,scallion,garlic,rice"
uv run flavor-system pair chicken rice
uv run flavor-system pair chicken ginger
```
