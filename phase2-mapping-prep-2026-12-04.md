# Flavor Pairing System — Phase 2 mapping prep (2026-12-04, Lloyd background prep)

**Why this exists:** Phase 1 is built and the regression gate passes (verified 2026-12-04: Parmesan 165 / ∩Pear 37 / ∩Hazelnut 19 nested / ∩Vanilla 53; apple+cinnamon 111, tomato+basil 116 — matches the chat delivery). Phase 2 breakdowns are locked as **Doritos, Heinz ketchup, soy sauce** (scope doc `flavor-system-scope-and-plan-2026-12-04.md`; guacamole out, margherita dropped, Parmesan+vanilla out — Eugene's calls 2026-12-04). Note: the tracking entry "Build started — first test set locked" still lists the superseded set (Doritos, margherita pizza, guacamole) — the scope doc + README + chat are correct; do not build from the tracking line.

Phase 2 cannot run as three direct entity lookups. Checked against the local FlavorDB snapshot (`~/workspace/flavor-research/system/`, 935 entities) on 2026-12-04:

## What maps, what doesn't

| Breakdown as named | Direct FlavorDB entity? | Finding |
|---|---|---|
| Doritos | **No exact match** | Branded product — expected. Must decompose to ingredients. |
| Soy sauce | **No exact match** | Must decompose (soybean + wheat core maps cleanly, see below). |
| Heinz ketchup / ketchup | **Ketchup = entity 880, Additive, only 5 molecules** | Direct use is misleading: every top pairing is 5/5 shared, and `recipe "ketchup"` returns "only one ingredient mapped — no overlaps." A 5-molecule chart cannot answer "why is this delicious?" Must decompose (tomato-based). |

Thin-additive warning (affects all three): Sugar = 5 molecules (entity 781), Salt = 4 (778), Chili (Dish) = 3 (833). Any "shared by ALL ingredients" count that includes a thin additive collapses to ≤5 and headlines the wrong thing. Phase 2 visuals should lead with the **pairwise matrix**, with thin entities flagged as thin, never an all-shared headline.

## Decomposition cores that DO map (exact-match only, per determinism rules)

All counts below are DB set intersections from the local snapshot — same inputs, same outputs. No OAV data exists in FlavorDB; counts only.

- **Doritos core — corn + cheese:** Corn (56, Maize, 200 molecules) ∩ Cheese (62, Dairy, 117) = **39 shared** (rank #404/934 for Corn). Real but modest — honest chemistry, not a top-tier overlap. Full seasoning (oils, spice blends, flavorings) still needs a sourced ingredient list; candidates checked: Capsicum (362, 218) maps, Garlic (259, 143) maps, Onion (348, 180) maps, Turmeric (341, 130), Cumin (332, 149), Mustard (356, 134), Clove (331, 177), Pepper (339, 223) map; **Paprika — no exact match; Oil / Olive oil — no exact match; Black pepper — no exact match (use Pepper 339 only if Eugene confirms that's the intended entity; never silently substitute).**
- **Heinz ketchup core — tomato + vinegar (+ sugar):** Tomato (364, 271) ∩ Vinegar (322, 49) = **35 shared** (rank #439/934 for Tomato); Tomato ∩ Sugar = 5 (all 5 of Sugar's molecules); Vinegar ∩ Sugar = 4; shared-by-all-three = 4. The tomato↔vinegar pair is the story; sugar/salt/spices are thin or need sourcing. Ties back to the tomato standalone, as noted in chat.
- **Soy sauce core — soybean + wheat:** Soybean (289, Legume, 225) ∩ Wheat (452, Cereal, 112) = **104 shared** (rank #114/934 for Soybean) — the strongest of the three cores by count and rank. Salt (4 molecules) would collapse an all-shared count if included; keep it pairwise/flagged.

## What Eugene still needs to pick (after Phase 1 review — nothing here runs visuals yet)

1. **Ingredient source per breakdown:** package label / published ingredient list to parse (which Doritos variant? Heinz formulation as sold where?), or Lloyd-sourced published lists for his approval first? Unmapped items stay flagged as gaps either way — never guessed.
2. **Thin entities in or out of the headline:** include Sugar/Salt/Ketchup-880 as flagged thin rows in the pairwise matrix, or exclude thin additives from counts and name them as gaps? (Recommendation: include-but-flag; excluding silently would hide real ingredients.)
3. **Paprika / oil handling:** leave as unmapped gaps (determinism-clean), or confirm a substitute entity? No silent substitution either way.

## What this prep does NOT do

- No breakdown visuals, charts, or "why delicious" narratives generated — those wait for (a) Eugene's Phase 1 graph review and (b) the picks above.
- No branded formulation asserted as fact. Ingredient lists above are mapping candidates, not claims about what Doritos/Heinz actually contain.
- No web fetch beyond the already-approved FlavorDB access; all checks ran on the local snapshot.

Files: engine `~/workspace/flavor-research/system/` (README has run commands); Phase 1 profiles `system/output/profiles/{apple,cinnamon,tomato,basil,lemon}.md` + `.svg`; scope `~/workspace/flavor-research/flavor-system-scope-and-plan-2026-12-04.md`.
