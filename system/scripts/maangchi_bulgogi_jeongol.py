"""Chef breakdown #1 — Maangchi's Bulgogi stew (Bulgogi-jeongol).

Source: Emily Kim @maangchi, https://www.maangchi.com/recipe/bulgogi-jeongol
(posted 2007-07-12, updated 2025-11-29). Serves 2 (stated).
Method summarized in own words; ingredient list used for computation only.
Monitoring only: no follow, no contact. Credit + link back.

Broth variant: the recipe offers chicken/beef broth OR homemade anchovy kelp
stock. D is computed on the anchovy kelp stock (Maangchi's own
https://www.maangchi.com/recipe/myeolchi-dasima-yuksu, makes ~10 cups from
8 large dried anchovies, 15g dried kelp, 227g Korean radish, 2 green onions,
85g onion, 12 cups water). The jeongol uses 2.5-3 cups of stock; 2.75 cups
(650g) used, pro-rata stock solids: anchovy ~5.5g, kelp ~4.1g. Stock
aromatics (radish/onion/green onion) are strained out and excluded from D.
For N the stock is treated as a water carrier (nutrients stay mostly in the
strained solids) — flagged as an N gap, not hidden.

Mapping kinds (per the two-way scoring pilot taxonomy):
  exact / generic / form-variant / unmapped. No substitutions.
  - Soy sauce -> Soybean Sauce (291): form-variant (same food, FlavorDB name).
  - Black pepper -> Pepper (339): generic (same as pilot).
  - Sesame oil -> Sesame (299): form-variant, FLAGGED — oil vs seed is a
    real caveat; oil carries a different molecule profile than the seed.
  - Napa cabbage -> Cabbage (353): generic (cultivar -> species).
  - Green onion -> Welsh onion (472): generic (same Allium fistulosum group;
    Hainan run flagged Welsh onion as degenerate — all 94 molecules nested
    in ginger/garlic/rice individually).
  - Beef tenderloin -> Beef (270): generic (cut -> species).
  - Tofu: method-only, no quantity — pairwise supplement only, no D-weight,
    excluded from N. Flagged.
  - Fish sauce: UNMAPPED (no FlavorDB entity) + no USDA FDC entry — a gap
    in both D and N. Known: the layer pilot flagged fish sauce as the
    missing bridge ingredient.
  - Egg (optional): UNMAPPED, excluded. Flagged.

Grams: published quantities where given; standard culinary averages FLAGGED.
Regression gate first: uv run flavor-system regression (PASS 2026-12-06).
Reproduce: uv run python system/scripts/maangchi_bulgogi_jeongol.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flavor_system.pairing import connect, molecule_set  # noqa: E402
from two_way_scoring_pilot import (  # noqa: E402
    load_usda, nutrition_totals, n_index, deliciousness, d_band,
)

ROOT = Path(__file__).resolve().parents[1]

# name, grams, gram_note, fdc_id, entity_id, kind, plant
# plant=True counts toward plant diversity; fungi/seaweed counted separately.
RECIPE = {
    "name": "Bulgogi stew (Bulgogi-jeongol)",
    "source": "Maangchi (Emily Kim), https://www.maangchi.com/recipe/bulgogi-jeongol",
    "servings": 2,
    "servings_note": "2 servings stated on recipe",
    "ingredients": [
        ("Beef tenderloin", 227, "8 oz, sliced thinly", 169545, 270, "generic", False),
        ("Soy sauce", 30, "2 tbsp shoyu", 174277, 291, "form-variant", True),
        ("Garlic", 9, "3 cloves", 169230, 259, "exact", True),
        ("Sugar", 12, "1 tbsp granulated", 169655, 781, "exact", True),
        ("Black pepper", 0.6, "1/4 tsp", 170931, 339, "generic", True),
        ("Sesame oil", 9, "2 tsp toasted", 171016, 299, "form-variant", True),
        ("Napa cabbage", 180, "4 leaves, culinary avg FLAGGED", 169979, 353, "generic", True),
        ("Mushroom", 150, "8-12 assorted, culinary avg FLAGGED; white button as proxy",
         169251, 246, "exact", "fungus"),
        ("Carrot", 60, "1 small, culinary avg FLAGGED", 170393, 368, "exact", True),
        ("Green onion", 110, "7-8 stalks, culinary avg FLAGGED", 170005, 472, "generic", True),
        ("Fish sauce", 10, "2 tsp; UNMAPPED, no FDC entry", None, None, "unmapped", False),
        ("Kelp (in stock)", 4.1, "pro-rata from Maangchi stock recipe (15g per 10-cup batch; 2.75 cups used)",
         None, 137, "exact", "seaweed"),
        ("Anchovy (in stock)", 5.5, "pro-rata from Maangchi stock recipe (~20g per 10-cup batch; 2.75 cups used)",
         None, 720, "exact", False),
        ("Chrysanthemum greens", 30, "a fistful, culinary avg FLAGGED", 169995, 535, "exact", True),
        ("Anchovy kelp stock", 650, "2.75 cups; N carrier (nutrients stay in strained solids), flagged",
         None, None, "carrier", False),
    ],
}

# Tofu: method-only (appears in "arrange the ingredients", no quantity).
# Pairwise supplement vs D-ingredients; no mass, no N.
TOFU_ENTITY = 823


def main():
    foods, vals = load_usda()
    con = connect()
    recipe = RECIPE
    d = deliciousness(con, recipe)
    # Carrier (stock liquid) is not a gap — drop it from the unmapped list.
    d["unmapped"] = [(nm, k) for nm, k in d["unmapped"] if k != "carrier"]
    totals, per_serving, notes = nutrition_totals(recipe, foods, vals)
    n, comps = n_index(per_serving)
    plants = len({name for name, _g, _n, _f, _e, _k, plant in recipe["ingredients"] if plant is True})
    fungi = len({name for name, _g, _n, _f, _e, _k, plant in recipe["ingredients"] if plant == "fungus"})
    seaweed = len({name for name, _g, _n, _f, _e, _k, plant in recipe["ingredients"] if plant == "seaweed"})
    both_high = d["band"] in ("strong", "exceptional") and n >= 60

    print(f"\n{'=' * 70}\n{recipe['name']}\nSource: {recipe['source']}")
    print(f"Servings: {recipe['servings']} ({recipe['servings_note']})")
    print("\n-- Deliciousness (D) --")
    print(f"D-ingredients ({len(d['d_ingredients'])}): " +
          ", ".join(f"{nm} ({m} mol)" for nm, _e, _g, _k, m in d["d_ingredients"]))
    print(f"Thin, not scored: {[(nm, e, m) for nm, e, m in d['thin']]}")
    print(f"Unmapped gaps: {d['unmapped']}")
    for a, b, s, _gi, _gj in sorted(d["pairs"], key=lambda p: -p[2]):
        print(f"  {a} ∩ {b} = {s}")
    print(f"D-mean {d['d_mean']:.1f} | D-weighted {d['d_weighted']:.1f} | "
          f"top {d['d_top'][0]}∩{d['d_top'][1]}={d['d_top'][2]} | "
          f"participation {d['participation']:.0f}% | band {d['band']}")

    # Tofu supplement (no mass -> no weight; pairwise counts only)
    tofu_set = molecule_set(con, TOFU_ENTITY)
    print("\n-- Tofu supplement (method-only, no quantity; pairwise counts only) --")
    tofu_pairs = []
    for nm, e, _g, _k, _m in d["d_ingredients"]:
        s = len(tofu_set & molecule_set(con, e))
        tofu_pairs.append((nm, s))
        print(f"  Tofu ∩ {nm} = {s}")
    print(f"Tofu: 9 molecules; mean shared vs D-ingredients "
          f"{sum(s for _, s in tofu_pairs) / len(tofu_pairs):.1f}")

    print("\n-- Nutrition (N), per serving --")
    for k in ("kcal", "protein_g", "fat_g", "satfat_g", "carb_g", "fiber_g", "sugars_g", "sodium_mg"):
        print(f"  {k}: {per_serving[k]:.1f}")
    print(f"Plant diversity: {plants} plants + {fungi} fungus + {seaweed} seaweed")
    print(f"N components: " + ", ".join(f"{k} {v:.0f}" for k, v in comps.items()))
    print(f"N-index: {n:.1f}  |  both-high: {both_high}")
    for note in notes:
        print(f"  FLAG: {note}")

    out = {
        "recipe": recipe["name"],
        "source": recipe["source"],
        "servings": recipe["servings"],
        "d_mean": round(d["d_mean"], 1), "d_weighted": round(d["d_weighted"], 1),
        "d_band": d["band"], "d_top": d["d_top"][:3],
        "d_ingredients": [(nm, e, g, k, m) for nm, e, g, k, m in d["d_ingredients"]],
        "participation": round(d["participation"], 0),
        "thin": [(nm, e, m) for nm, e, m in d["thin"]],
        "unmapped": d["unmapped"],
        "pairs": [(a, b, s) for a, b, s, _, _ in d["pairs"]],
        "tofu_pairs": tofu_pairs,
        "per_serving": {k: round(v, 1) for k, v in per_serving.items()},
        "plant_diversity": {"plants": plants, "fungi": fungi, "seaweed": seaweed},
        "n_components": {k: round(v, 1) for k, v in comps.items()},
        "n_index": round(n, 1), "both_high": both_high,
        "flags": notes,
    }
    out_path = ROOT / "output" / "breakdowns" / "maangchi-bulgogi-jeongol-2026-12-06.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nJSON saved: {out_path}")


if __name__ == "__main__":
    main()
