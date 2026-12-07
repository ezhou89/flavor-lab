# Phase 2 — Candidate Ingredient Lists for Approval (2026-12-05)

Pulled at Eugene's request (2026-12-05) from published sources only. Nothing runs until he approves these lists. Mapping notes are exact-match only against the local FlavorDB snapshot (935 entities); unmapped items stay flagged as gaps — never guessed, never silently substituted.

## 1. Doritos Nacho Cheese (US, 9.25 oz)
Source: Open Food Facts, product 0028400516464 — https://world.openfoodfacts.org/product/0028400516464/doritos-nacho-cheese-flavored
Label (40 ingredients, as published):
corn, vegetable oil (corn, canola, soybean, and/or sunflower oil), corn maltodextrin, less than 2% of: cheddar cheese (milk, cheese cultures, salt, enzymes), salt, whey, monosodium glutamate, buttermilk, romano cheese (milk, cheese cultures, salt, enzymes), tomato powder, lactose, spices, onion powder, potassium chloride, corn flour, natural and artificial flavor, artificial color (yellow 6, yellow 5, red 40), lactic acid, citric acid, sugar, garlic powder, skim milk, red and green bell peppers, disodium inosinate, disodium guanylate.

Mapping preview (from phase2-mapping-prep-2026-12-04.md, exact-match):
- Maps: Corn (56, 200 molecules), Cheese (62, 117) — cheddar/romano both resolve to generic Cheese unless Eugene wants a specific entity; Tomato (364, 271), Onion (348, 180), Garlic (259, 143), Capsicum (362, 218) for bell peppers.
- Thin (include-but-flag recommended): Salt (778, 4 molecules), Sugar (781, 5).
- Gaps (no exact FlavorDB match): vegetable oils, maltodextrin, whey, MSG, buttermilk, lactose, "spices" (unspecified), natural/artificial flavor, colors, lactic/citric acid as standalone entities, disodium inosinate/guanylate, potassium chloride, corn flour (vs Corn), skim milk (vs Milk 88 — substitution needs his confirm).
- Core pair: Corn ∩ Cheese = 39 shared (rank #404/934 for Corn).

Variant note: EU/other Doritos formulations differ (e.g. paprika extract appears in the 125g EU list). This US list has no paprika — the paprika question from the prep file is moot for this variant.

## 2. Heinz Tomato Ketchup (US standard)
Source: US retail label text, consistent across Kroger/Hannaford/Food Lion listings (e.g. https://www.kroger.com/p/heinz-tomato-ketchup/0001300000605?fulfillment=PICKUP&searchType=default_search).
Label (8 ingredients, as published):
TOMATO CONCENTRATE FROM RED RIPE TOMATOES, DISTILLED VINEGAR, HIGH FRUCTOSE CORN SYRUP, CORN SYRUP, SALT, SPICE, ONION POWDER, NATURAL FLAVORING.

Mapping preview:
- Maps: Tomato (364, 271), Vinegar (322, 49), Onion (348, 180).
- Thin: Salt (778, 4). Sugar (781, 5) is NOT on this label (sweeteners are HFCS + corn syrup — neither maps exactly; flagged gaps unless Eugene confirms Sugar as proxy, which would be a substitution).
- Gaps: HFCS, corn syrup, "spice" (unspecified), "natural flavoring" (black box by design).
- Core pair: Tomato ∩ Vinegar = 35 shared (rank #439/934 for Tomato).
- Note: FlavorDB Ketchup entity 880 (5 molecules) exists but is misleading as a headline — decomposition above is the honest route.

## 3. Soy Sauce — Kikkoman Traditionally Brewed (US)
Source: Kikkoman USA official product page — https://kikkomanusa.com/products/soy-sauce-non-gmo/
Label (4 ingredients, as published):
Water, Soybeans, Wheat, Salt.
(Some foodservice specs add sodium benzoate <0.1% as preservative; the retail Non-GMO line lists the clean four. Eugene to pick which label to use.)

Mapping preview:
- Maps: Soybean (289, 225), Wheat (452, 112).
- Thin: Salt (778, 4). Water is not a FlavorDB flavor entity — excluded from counts, named as such.
- Core pair: Soybean ∩ Wheat = 104 shared (rank #114/934 for Soybean) — strongest of the three cores.

## Approval asks (one line each)
1. Lists OK as the canonical inputs? (Doritos US 9.25oz / Heinz US standard / Kikkoman retail 4-ingredient)
2. Thin entities (Salt, Sugar where present): include-but-flag in pairwise matrix (recommended) or exclude?
3. Substitutions: none without your confirm — current open ones: skim milk→Milk, cheddar/romano→generic Cheese, HFCS/corn syrup→Sugar. Approve any, or leave all as gaps?
4. Kikkoman label: clean 4-ingredient retail, or foodservice spec with sodium benzoate?

No breakdown visuals run until these are answered.
