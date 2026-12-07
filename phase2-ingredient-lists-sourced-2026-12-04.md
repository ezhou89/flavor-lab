# Flavor Pairing System — Phase 2 ingredient lists, sourced for approval (2026-12-04)

**Status: CANDIDATES FOR EUGENE'S APPROVAL — nothing here is asserted as a brand's formulation.**
This answers pick #1 in `phase2-mapping-prep-2026-12-04.md` ("Lloyd-sourced published lists for his approval first") so the choice is one tap: approve these, swap a variant, or replace with package labels he provides. No breakdown visuals run until he approves a list per breakdown (plus his Phase 1 graph review). Sourced 2026-12-04 via web search; retailer pages carry the standard disclaimer that actual packaging may differ.

## 1. Doritos — Nacho Cheese (US)

Published ingredient list (consistent across Kroger/Dillons/Fry's/Fred Meyer listings of the Frito-Lay variety packs, crawled within the last 1–5 days):

> Corn, Vegetable Oil (Corn, Canola, Soybean, and/or Sunflower Oil), Corn Maltodextrin, and Less than 2% of: Cheddar Cheese (Milk, Cheese Cultures, Salt, Enzymes), Salt, Whey, Buttermilk, Whey Protein Concentrate, Potassium Salt, Onion Powder, Tomato Powder, Spices, Monosodium Glutamate, Romano Cheese (Cow's Milk, Cheese Cultures, Salt, Enzymes), Natural and Artificial Flavors, Dextrose, Lactose, Lactic Acid, Citric Acid, Garlic Powder, Sugar, Red and Green Bell Peppers, Skim Milk, Artificial Color (Yellow 6, Yellow 5, Red 40), Yeast Extract, Disodium Inosinate, Disodium Guanylate.

Sources:
- http://www.kroger.com/p/fritolay-classic-mix-chips-variety-pack/0002840073740?fulfillment=PICKUP&storecode={store_code}
- http://www.dillons.com/p/doritos-and-cheetos-mix-chips-variety-pack/0002840067947?fulfillment=PICKUP&storecode={store_code}
- https://us.openfoodfacts.org/product/0028400090896/nacho-cheese-doritos (1 oz bag; near-identical list, older crawl)

FlavorDB mapping status (exact-match only, from the Phase 2 prep):
- Maps: Corn (56), Cheese (62 — Cheddar/Romano would need his call on whether generic Cheese is the intended entity), Tomato (364, via Tomato Powder — form difference to flag), Onion (348, via Onion Powder), Garlic (259, via Garlic Powder), Sugar (781, thin — 5 molecules), Salt (778, thin — 4 molecules), Capsicum (362, candidate for bell peppers — his call, no silent substitution).
- No exact match (flagged gaps): Vegetable Oil (Corn/Canola/Soybean/Sunflower), Corn Maltodextrin, Whey, Buttermilk, MSG, "Spices" (unspecified blend), Natural/Artificial Flavors, Dextrose, Lactose, acids, colors, Yeast Extract, Disodium Inosinate/Guanylate, Paprika (not named on this label; the prep's paprika question may be moot for US Nacho Cheese).

Open calls for Eugene: variant = Nacho Cheese US (assumed — the canonical Doritos); whether "Spices" stays an unnamed gap; generic Cheese vs a specific cheese entity if one exists.

## 2. Heinz Tomato Ketchup (US)

Published ingredient list (identical across many US retailer listings crawled within the last 1–2 days, and matching Kraft Heinz's own Salsify product-data export):

> Tomato Concentrate From Red Ripe Tomatoes, Distilled Vinegar, High Fructose Corn Syrup, Corn Syrup, Salt, Spice, Onion Powder, Natural Flavoring.

Sources:
- https://sites.salsify.com/b5a4c279-e76e-43e9-8e5a-1b9c7c1db73a/39922111-88d2-44fd-a5ce-78e910f5f658/product/10013000016640/10013000016640/ (Kraft Heinz US retail product data — strongest source)
- https://giantfoodstores.com/groceries/product/heinz-tomato-ketchup-20-oz-btl/129868
- https://us.openfoodfacts.org/product/0013000004664/heinz-tomato-ketchup

Excluded as unreliable: an alibaba.com "2026 formula revealed" article claiming a reformulation (cane sugar replacing HFCS, etc.) — content-farm pattern, contradicts the manufacturer export and every retailer label. Not used.

FlavorDB mapping status:
- Maps: Tomato (364, via Tomato Concentrate), Vinegar (322), Salt (778, thin), Onion (348, via Onion Powder).
- No exact match (flagged gaps): High Fructose Corn Syrup, Corn Syrup, "Spice" (unspecified), Natural Flavoring. (Sugar 781 exists but is NOT on this label — do not substitute it for the syrups without his call.)
- Note: Ketchup entity 880 (5 molecules) stays unused for the breakdown, per the prep — decomposition is the honest path.

Open calls for Eugene: US formulation assumed (HFCS/corn syrup); UK/EU Heinz uses sugar instead — his call if he wants a different market. "Spice" stays an unnamed gap unless he wants it dropped from the matrix entirely.

## 3. Soy sauce — Kikkoman (US, traditionally brewed)

Brand was never specified in the scope; Kikkoman is the canonical default and its US label is the cleanest possible breakdown. His call to confirm or swap (e.g. a Japanese shoyu, tamari, or a Chinese soy sauce would change the wheat/soybean story).

Published ingredient list (Kikkoman USA official product pages, crawled within hours):

> Water, Soybeans, Wheat, Salt.

Sources:
- https://kikkomanusa.com/products/soy-sauce-non-gmo/
- https://kikkomanusa.com/products/soy-sauce-non-gmo/soy-sauce-non-gmo-2-qt/
- https://www.kroger.com/p/kikkoman-soy-sauce/0004139000001

Variant note: some Kikkoman SKUs add sodium benzoate (<0.1% preservative) and/or lactic acid (Open Food Facts / industrial spec sheets); the current US retail non-GMO line lists just the four. If he wants the preservative-bearing SKU, say so — it adds one unmapped additive row.

FlavorDB mapping status:
- Maps: Soybean (289), Wheat (452), Salt (778, thin).
- No exact match: Water (not a flavor entity — expected; exclude from matrix or name as gap, his call).
- Core already computed: Soybean ∩ Wheat = 104 shared — strongest of the three breakdowns.

## What approval unlocks

Per breakdown, on his go: parse the approved list → exact-match map → pairwise matrix with thin entities flagged (prep recommendation) → chart + "Why is this delicious?" dual lens. Unmapped items stay flagged gaps in every visual. Picks #2 (thin entities include-but-flag vs exclude) and #3 (paprika/oil — largely moot on these labels; oils remain unmapped in Doritos) still stand as asked in chat.
