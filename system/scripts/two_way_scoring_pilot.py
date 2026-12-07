"""Two-way scoring pilot — every recipe breakdown gets BOTH scores.

Design rule (Eugene, 2026-12-06): deliciousness AND nutrition, computed
deterministically, gaps flagged, no invented numbers.

Deliciousness (D): from the FlavorDB pairing engine.
  - D-ingredients = exactly-mapped (or explicitly tagged generic/form-variant)
    ingredients with >5 molecules. Thin (<=5) ingredients are listed, not scored.
  - Pairwise shared-molecule counts across all D-ingredient pairs.
  - D-mean = unweighted mean pairwise shared; D-weighted = mass-weighted mean
    (weights = mass_i x mass_j, per the recipe-percentage pilot model).
  - D-top = strongest pair + count. D-participation = % of D-ingredients in at
    least one pair with >=20 shared molecules.
  - D-bands (descriptive, from observed runs: Phase 2 top pairs 104-130,
    Hainan chicken-rice 49): <20 thin, 20-60 moderate, 60-100 strong, >100
    exceptional. Bands describe observed data; they are not a measurement.

Nutrition (N): from USDA FoodData Central SR Legacy (2018-04 release,
downloaded 2026-12-06 to system/data/usda_sr_legacy/), per-100g values
scaled by as-added grams. Per-serving = batch total / stated servings.
  - Components vs FDA Daily Values (2,000-kcal diet): fiber 28g, protein 50g,
    sodium 2,300mg, saturated fat 20g, total sugars 50g (no added sugar in
    either pilot recipe; sugar load = total sugars, flagged as such).
  - N-index = mean of five capped components (equal weights = stated
    CONVENTION, not a measurement):
      fiber_pts  = min(100, fiber_g/28*100)
      protein_pts= min(100, protein_g/50*100)
      sodium_pts = max(0, 100 - sodium_mg/2300*100)
      satfat_pts = max(0, 100 - satfat_g/20*100)
      sugar_pts  = max(0, 100 - sugars_g/50*100)
    Components are always reported alongside the index.
  - Plant diversity = count of distinct plant ingredients (countable from the
    ingredient list; reported as a count, NOT folded into the index).
  - N does NOT measure: micronutrients, processing level, glycemic response
    (no GI data in USDA SR), amino-acid completeness, cooking losses.

Both-high flag: D-band strong or exceptional AND N-index >= 60.
Threshold is a pilot convention, stated here, not a measurement.

Mapping kinds (all tagged, per the Dec 6 substitution rule — approval waived,
source-tagging mandatory):
  exact          - FlavorDB entity matches the ingredient as named
  generic        - genus/family-level entity (e.g. Beans for black beans)
  form-variant   - same food, different form (e.g. sun-dried tomato -> Tomato)
  genus-standin  - Capsicum for paprika (same species, Capsicum annuum)
  unmapped       - no entity; stays a gap, never silently filled

Reproduce: uv run python system/scripts/two_way_scoring_pilot.py
(regression gate first: uv run flavor-system regression)
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from flavor_system.pairing import connect, molecule_set  # noqa: E402
from flavor_system.recipe import log_gap_findings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
USDA = ROOT / "data" / "usda_sr_legacy"

# nutrient_id -> key (USDA SR Legacy)
NUTRIENTS = {
    "1008": "kcal",
    "1003": "protein_g",
    "1004": "fat_g",
    "1005": "carb_g",
    "1079": "fiber_g",
    "2000": "sugars_g",
    "1093": "sodium_mg",
    "1258": "satfat_g",
}

# FDA Daily Values (2,000-kcal diet) used by the N-index
DV = {"fiber_g": 28.0, "protein_g": 50.0, "sodium_mg": 2300.0,
      "satfat_g": 20.0, "sugars_g": 50.0}


def load_usda() -> dict[int, dict]:
    """fdc_id -> {nutrient_key: per-100g value} from the local SR Legacy CSVs."""
    foods = {}
    with open(USDA / "food.csv", newline="") as f:
        for r in csv.DictReader(f):
            foods[int(r["fdc_id"])] = r["description"]
    vals: dict[int, dict] = {fid: {} for fid in foods}
    with open(USDA / "food_nutrient.csv", newline="") as f:
        for r in csv.DictReader(f):
            nid = r["nutrient_id"]
            if nid in NUTRIENTS:
                vals[int(r["fdc_id"])][NUTRIENTS[nid]] = float(r["amount"])
    return foods, vals


# --- recipe records -------------------------------------------------------
# grams: published quantities where given; standard culinary averages FLAGGED.
# fdc: USDA SR Legacy FDC ID. entity: FlavorDB entity id (None = unmapped).
# kind: mapping kind (see header). plant: counts toward plant diversity.
KYLIE_RICE = {
    "name": "High-Fiber Rice with Quinoa, Black Beans & Corn",
    "source": "Kylie Sakaida @nutritionbykylie, Substack 2026-09-22 + IG reel 2026-09-13",
    "servings": 4,  # author does not state; community comment estimate, FLAGGED
    "servings_note": "author does not state servings; 4 assumed from community comment",
    "ingredients": [
        # name, grams, gram_note, fdc_id, entity_id, kind, plant
        ("White rice", 185, "1 cup dry", 168877, 55, "exact", True),
        ("Quinoa", 85, "1/2 cup dry", 168874, 616, "exact", True),
        ("Black beans", 86, "1/2 cup cooked/canned drained; canned assumed ~= cooked boiled, flagged",
         173735, 284, "generic", True),
        ("Corn", 82, "1/2 cup canned drained", 169214, 56, "exact", True),
        ("Cilantro", 5, "small handful, ESTIMATE", 169997, 254, "generic", True),
        ("Lime juice", 30, "1 lime, ESTIMATE", 167747, 241, "form-variant", True),
        ("Water", 473, "2 cups; excluded from nutrition (0 kcal)", None, None, "carrier", False),
    ],
}

HBH_ORZO = {
    "name": "One Skillet Creamy Sun-Dried Tomato Chicken and Orzo",
    "source": "Half Baked Harvest (halfbakedharvest.com), 6 servings stated",
    "servings": 6,
    "servings_note": "6 servings stated on recipe",
    "ingredients": [
        ("Olive oil", 27, "2 tbsp", 171413, None, "unmapped", True),
        ("Chicken breast", 454, "1 lb boneless skinless", 171077, 272, "generic", False),
        ("Oregano", 1.7, "1 tsp dried", 171328, 337, "exact", True),
        ("Paprika", 2.3, "1 tsp", 171329, 362, "genus-standin", True),
        ("Red pepper flakes", 1.0, "1/2 tsp (range 1/4-1/2, upper used)", 170932, 833, "generic", True),
        ("Kosher salt", 6, "1 tsp ASSUMED (quantity unstated); table-salt equivalent sodium, upper estimate",
         None, 778, "exact", False),
        ("Black pepper", 0.5, "pinch, ESTIMATE", 170931, 339, "generic", True),
        ("Butter", 28, "2 tbsp salted", 173410, 60, "exact", False),
        ("Shallot", 40, "1 medium", 170499, 349, "exact", True),
        ("Garlic", 6, "2 cloves", 169230, 259, "exact", True),
        ("Orzo", 165, "1 cup dry, culinary avg FLAGGED", 169736, 484, "generic", True),
        ("White wine", 79, "1/3 cup; EXCLUDED from nutrition (alcohol cooks off), flagged",
         174837, 45, "exact", True),
        ("Heavy cream", 238, "1 cup", 170859, 780, "exact", False),
        ("Dijon mustard", 10, "2 tsp", 172234, 356, "form-variant", True),
        ("Parmesan", 27, "1/3 cup grated", 171247, 78, "exact", False),
        ("Spinach", 60, "2 cups fresh", 168462, 396, "exact", True),
        ("Sun-dried tomatoes", 54, "1/2 cup oil-packed drained, culinary avg FLAGGED",
         169384, 364, "form-variant", True),
        ("Lemon juice", 30, "juice of 1 lemon", 167747, 240, "form-variant", True),
    ],
}

# swap candidates for heavy cream (same 238g volume): entity id, USDA fdc id
CREAM_SWAPS = [
    ("Whole milk", 88, 171265),
    ("Evaporated milk", 919, 171276),
    ("Yogurt (plain, whole milk)", 94, 171284),
    ("Skimmed milk", 93, 171269),
]
# add candidates for the Kylie rice (small mass, ~0 kcal): entity id
RICE_ADDS = [
    ("Garlic", 259, 10),
    ("Ginger", 333, 10),
    ("Cumin", 332, 2),
    ("Onion", 348, 40),
]


def d_band(d_mean: float) -> str:
    if d_mean < 20:
        return "thin"
    if d_mean < 60:
        return "moderate"
    if d_mean < 100:
        return "strong"
    return "exceptional"


def nutrition_totals(recipe, foods, vals):
    """Batch nutrient totals from as-added grams; returns per-serving dict."""
    totals = {k: 0.0 for k in NUTRIENTS.values()}
    notes = []
    for name, grams, gnote, fdc, _ent, kind, _plant in recipe["ingredients"]:
        if name == "Kosher salt":
            # Quantity unstated in the recipe; 1 tsp assumed. Table-salt
            # equivalent sodium (2,325 mg/tsp) is an UPPER estimate —
            # Diamond Crystal kosher is ~half. Flagged, not hidden.
            totals["sodium_mg"] += 2325.0
            notes.append("Kosher salt: 1 tsp assumed (quantity unstated); "
                         "sodium 2,325 mg = table-salt equivalent, upper estimate")
            continue
        if fdc is None:
            notes.append(f"{name}: no FDC entry, excluded from nutrition ({gnote})")
            continue
        if name == "White wine":
            notes.append("White wine: excluded, alcohol assumed cooked off (flagged)")
            continue
        if name == "Water":
            continue
        v = vals.get(fdc, {})
        missing = [k for k in NUTRIENTS.values() if k not in v]
        if missing:
            notes.append(f"{name} (FDC {fdc}): no USDA value for {missing}")
        for k, per100 in v.items():
            totals[k] += per100 * grams / 100.0
    per_serving = {k: v / recipe["servings"] for k, v in totals.items()}
    return totals, per_serving, notes


def n_index(per_serving):
    comps = {
        "fiber": min(100.0, per_serving["fiber_g"] / DV["fiber_g"] * 100),
        "protein": min(100.0, per_serving["protein_g"] / DV["protein_g"] * 100),
        "sodium": max(0.0, 100 - per_serving["sodium_mg"] / DV["sodium_mg"] * 100),
        "satfat": max(0.0, 100 - per_serving["satfat_g"] / DV["satfat_g"] * 100),
        "sugars": max(0.0, 100 - per_serving["sugars_g"] / DV["sugars_g"] * 100),
    }
    return sum(comps.values()) / len(comps), comps


def deliciousness(con, recipe):
    """Pairwise shared-molecule matrix over D-ingredients (>5 molecules)."""
    d_ing = []
    thin, unmapped = [], []
    for name, grams, _gn, _fdc, ent, kind, _plant in recipe["ingredients"]:
        if ent is None:
            unmapped.append((name, kind))
            continue
        n = len(molecule_set(con, ent))
        if n <= 5:
            thin.append((name, ent, n))
        else:
            d_ing.append((name, ent, grams, kind, n))
    pairs = []
    for i in range(len(d_ing)):
        for j in range(i + 1, len(d_ing)):
            ni, nj = d_ing[i], d_ing[j]
            shared = len(molecule_set(con, ni[1]) & molecule_set(con, nj[1]))
            pairs.append((ni[0], nj[0], shared, ni[2], nj[2]))
    if pairs:
        d_mean = sum(p[2] for p in pairs) / len(pairs)
        wsum = sum(p[3] * p[4] for p in pairs)
        d_weighted = (sum(p[2] * p[3] * p[4] for p in pairs) / wsum) if wsum else 0.0
        top = max(pairs, key=lambda p: p[2])
        part = sum(1 for name, _e, _g, _k, _n in d_ing
                   if any(p[2] >= 20 and name in (p[0], p[1]) for p in pairs))
        participation = 100.0 * part / len(d_ing) if d_ing else 0.0
    else:
        d_mean = d_weighted = participation = 0.0
        top = None
    return {
        "d_ingredients": d_ing, "thin": thin, "unmapped": unmapped,
        "pairs": pairs, "d_mean": d_mean, "d_weighted": d_weighted,
        "d_top": top, "participation": participation, "band": d_band(d_mean),
    }


def main():
    foods, vals = load_usda()
    con = connect()
    out = {"recipes": {}}

    for recipe in (KYLIE_RICE, HBH_ORZO):
        print(f"\n{'=' * 70}\n{recipe['name']}\nSource: {recipe['source']}")
        print(f"Servings: {recipe['servings']} ({recipe['servings_note']})")
        d = deliciousness(con, recipe)
        totals, per_serving, notes = nutrition_totals(recipe, foods, vals)
        n, comps = n_index(per_serving)
        plants = len({name for name, _g, _n, _f, _e, _k, plant in recipe["ingredients"] if plant})
        both_high = d["band"] in ("strong", "exceptional") and n >= 60

        print("\n-- Deliciousness (D) --")
        print(f"D-ingredients ({len(d['d_ingredients'])}): " +
              ", ".join(f"{n} ({m} mol)" for n, _e, _g, _k, m in d["d_ingredients"]))
        print(f"Thin, not scored: {d['thin']}")
        print(f"Unmapped gaps: {d['unmapped']}")
        for a, b, s, _gi, _gj in sorted(d["pairs"], key=lambda p: -p[2]):
            print(f"  {a} ∩ {b} = {s}")
        print(f"D-mean {d['d_mean']:.1f} | D-weighted {d['d_weighted']:.1f} | "
              f"top {d['d_top'][0]}∩{d['d_top'][1]}={d['d_top'][2]} | "
              f"participation {d['participation']:.0f}% | band {d['band']}")
        print("\n-- Nutrition (N), per serving --")
        for k in ("kcal", "protein_g", "fat_g", "satfat_g", "carb_g", "fiber_g", "sugars_g", "sodium_mg"):
            print(f"  {k}: {per_serving[k]:.1f}")
        print(f"Plant diversity: {plants} distinct plants")
        print(f"N components: " + ", ".join(f"{k} {v:.0f}" for k, v in comps.items()))
        print(f"N-index: {n:.1f}  |  both-high: {both_high}")
        for note in notes:
            print(f"  FLAG: {note}")

        out["recipes"][recipe["name"]] = {
            "d_mean": round(d["d_mean"], 1), "d_weighted": round(d["d_weighted"], 1),
            "d_band": d["band"], "d_top": d["d_top"][:3],
            "participation": round(d["participation"], 0),
            "thin": [(n, e, m) for n, e, m in d["thin"]],
            "unmapped": d["unmapped"],
            "pairs": [(a, b, s) for a, b, s, _, _ in d["pairs"]],
            "per_serving": {k: round(v, 1) for k, v in per_serving.items()},
            "plant_diversity": plants,
            "n_components": {k: round(v, 1) for k, v in comps.items()},
            "n_index": round(n, 1), "both_high": both_high,
        }

        # gap findings -> closure queue (chef-breakdown feedback loop)
        mapping = {"mapped": [], "fuzzy_flagged": {},
                   "unmapped": [n for n, k in d["unmapped"] if k != "carrier"]}
        for name, grams, _gn, _fdc, ent, kind, _plant in recipe["ingredients"]:
            if ent is not None:
                # pseudo-entry for thin logging: (raw, ent-row-ish, kind)
                class E(dict):
                    pass
                e = E({"id": ent, "name": name})
                mapping["mapped"].append((name, e, kind))
        n_logged = log_gap_findings(con, recipe["name"], mapping)
        print(f"Gap findings logged to closure queue: {n_logged}")

    # --- swap analysis: HBH heavy cream ----------------------------------
    print(f"\n{'=' * 70}\nSWAP ANALYSIS — HBH heavy cream (238g) vs candidates")
    hb = HBH_ORZO
    d_hb = deliciousness(con, hb)
    others = [(n, e) for n, e, _g, _k, _m in d_hb["d_ingredients"] if n != "Heavy cream"]
    cream_set = molecule_set(con, 780)
    cream_pairs = [(n, len(cream_set & molecule_set(con, e))) for n, e in others]
    cream_mean = sum(s for _, s in cream_pairs) / len(cream_pairs)
    cream_v = vals[170859]
    print(f"Cream baseline: mean pairwise shared vs other D-ingredients = {cream_mean:.1f} "
          f"(thin entity, 5 molecules — mostly a fat carrier, not a flavor driver)")
    swap_out = []
    for cname, eid, fdc in CREAM_SWAPS:
        cset = molecule_set(con, eid)
        pairs = [(n, len(cset & molecule_set(con, e))) for n, e in others]
        mean = sum(s for _, s in pairs) / len(pairs)
        v = vals[fdc]
        satfat = v.get("satfat_g", 0) * 238 / 100
        kcal = v.get("kcal", 0) * 238 / 100
        print(f"  {cname}: mean shared {mean:.1f} | per 238g: {kcal:.0f} kcal, "
              f"sat fat {satfat:.1f}g (cream: {cream_v.get('kcal', 0) * 238 / 100:.0f} kcal, "
              f"{cream_v.get('satfat_g', 0) * 238 / 100:.1f}g sat fat)")
        swap_out.append({"candidate": cname, "mean_shared": round(mean, 1),
                         "kcal_238g": round(kcal, 0), "satfat_238g": round(satfat, 1)})
    out["cream_swaps"] = {"cream_mean_shared": round(cream_mean, 1), "candidates": swap_out}

    # --- add analysis: Kylie rice ----------------------------------------
    print(f"\n{'=' * 70}\nADD ANALYSIS — Kylie rice: what lifts flavor without breaking nutrition")
    d_ky = deliciousness(con, KYLIE_RICE)
    base = [(n, e) for n, e, _g, _k, _m in d_ky["d_ingredients"]]
    base_mean = d_ky["d_mean"]
    n_base_pairs = len(d_ky["pairs"])
    base_sum = base_mean * n_base_pairs
    print(f"Rice baseline D-mean: {base_mean:.1f} ({n_base_pairs} pairs)")
    add_out = []
    for aname, eid, grams in RICE_ADDS:
        aset = molecule_set(con, eid)
        pairs = [(n, len(aset & molecule_set(con, e))) for n, e in base]
        mean = sum(s for _, s in pairs) / len(pairs)
        new_d = (base_sum + sum(s for _, s in pairs)) / (n_base_pairs + len(base))
        print(f"  + {aname} ({grams}g): mean shared vs base ingredients = {mean:.1f} "
              f"-> new D-mean {new_d:.1f} "
              f"| pairs: " + ", ".join(f"{n} {s}" for n, s in pairs))
        add_out.append({"candidate": aname, "grams": grams,
                        "mean_shared": round(mean, 1), "new_d_mean": round(new_d, 1),
                        "pairs": [(n, s) for n, s in pairs]})
    out["rice_adds"] = {"baseline_d_mean": round(base_mean, 1), "candidates": add_out}

    out_path = ROOT / "output" / "two-way-scoring-pilot-2026-12-06.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2))
    print(f"\nJSON saved: {out_path}")


if __name__ == "__main__":
    main()
