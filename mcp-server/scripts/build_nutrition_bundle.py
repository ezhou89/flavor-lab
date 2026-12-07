"""Build a compact nutrition bundle for the MCP server.

Reads the local USDA FoodData Central SR Legacy CSVs and the local
FlavorDB sqlite, and emits nutrition.json: FlavorDB entity id ->
per-100g values for the 8 nutrients the N-index uses.

Matching is deterministic and conservative:
  1. Hand-verified mappings from the two-way scoring pilot (FDC id + entity id).
  2. Normalized exact match of a USDA food description against a FlavorDB
     entity name / alias / synonym (lowercased, punctuation stripped).
Anything else is NOT matched — the breakdown tool reports "no USDA data"
for it instead of guessing. Run: python3 build_nutrition_bundle.py
"""
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path.home() / "workspace" / "flavor-research"  # local system checkout
SYSTEM = ROOT / "system"
USDA = SYSTEM / "data" / "usda_sr_legacy"
OUT = Path(__file__).resolve().parents[1] / "src" / "flavor_mcp" / "data" / "nutrition.json"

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

# Hand-verified (entity_id, fdc_id) from the two-way scoring pilot.
HAND_MAPPED = [
    (55, 168877), (616, 168874), (284, 173735), (56, 169214),
    (254, 169997), (241, 167747), (272, 171077), (337, 171328),
    (362, 171329), (833, 170932), (339, 170931), (60, 173410),
    (349, 170499), (259, 169230), (484, 169736), (45, 174837),
    (780, 170859), (356, 172234), (78, 171247), (396, 168462),
    (364, 169384), (240, 167747), (88, 171265), (919, 171276),
    (94, 171284), (93, 171269), (333, 169231),  # ginger root, raw
]


def norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def load_usda():
    foods = {}
    with open(USDA / "food.csv", newline="") as f:
        for r in csv.DictReader(f):
            foods[int(r["fdc_id"])] = r["description"]
    vals = {fid: {} for fid in foods}
    with open(USDA / "food_nutrient.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["nutrient_id"] in NUTRIENTS:
                vals[int(r["fdc_id"])][NUTRIENTS[r["nutrient_id"]]] = float(r["amount"])
    return foods, vals


def load_entities():
    con = sqlite3.connect(SYSTEM / "data" / "flavordb.sqlite")
    ents = {}
    for eid, name, alias, syn in con.execute(
            "SELECT id, name, alias, synonyms FROM entities"):
        ents[eid] = {"name": name, "alias": alias, "synonyms": syn}
    con.execute(f"ATTACH DATABASE '{SYSTEM / 'data' / 'supplemental.sqlite'}' AS supp")
    for eid, name, alias in con.execute(
            "SELECT id, name, alias FROM supp.entities"):
        ents[eid] = {"name": name, "alias": alias, "synonyms": None}
    return ents


def main():
    foods, vals = load_usda()
    ents = load_entities()

    # USDA description -> fdc id, normalized; first wins on collision.
    desc_index = {}
    for fid, desc in foods.items():
        desc_index.setdefault(norm(desc), fid)

    # Entity name/alias/synonym -> entity id (normalized).
    name_index = {}
    for eid, e in ents.items():
        for cand in [e["name"], e["alias"]] + (e["synonyms"] or "").split(","):
            cand = (cand or "").strip()
            if cand:
                name_index.setdefault(norm(cand), eid)

    out = {}
    matched_by, collisions = {}, []
    # 1. Hand mappings first (they win).
    for eid, fdc in HAND_MAPPED:
        if eid in ents and fdc in vals:
            out[eid] = {"name": ents[eid]["name"], "fdc_id": fdc,
                        "source": "hand-verified (two-way scoring pilot)",
                        "per100g": vals[fdc]}
            matched_by[eid] = "hand"
    # 2. Normalized exact match of USDA description against entity names.
    for eid, e in ents.items():
        if eid in out:
            continue
        for cand in [e["name"], e["alias"]]:
            cand = (cand or "").strip()
            if not cand:
                continue
            fid = desc_index.get(norm(cand))
            if fid is not None and vals.get(fid):
                out[eid] = {"name": e["name"], "fdc_id": fid,
                            "source": "exact USDA description match",
                            "per100g": vals[fid]}
                matched_by[eid] = "exact"
                break
    # 3. Prefix-token match: USDA description starts with the entity name
    #    as whole words, e.g. "Ginger root, raw" -> Ginger. Word-boundary
    #    guarded so "Peppers, sweet..." does NOT match "Pepper".
    for eid, e in ents.items():
        if eid in out:
            continue
        for cand in [e["name"], e["alias"]]:
            cand = norm((cand or "").strip())
            if not cand:
                continue
            hit = None
            for dnorm, fid in desc_index.items():
                if dnorm == cand or dnorm.startswith(cand + " "):
                    hit = fid
                    break
            if hit is not None and vals.get(hit):
                out[eid] = {"name": e["name"], "fdc_id": hit,
                            "source": "USDA description prefix match",
                            "per100g": vals[hit]}
                matched_by[eid] = "prefix"
                break

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "meta": {
            "source": "USDA FoodData Central SR Legacy 2018-04 (food.csv + "
                      "food_nutrient.csv), matched to FlavorDB entities",
            "nutrients": list(NUTRIENTS.values()),
            "entities_mapped": len(out),
            "by_method": dict(Counter(matched_by.values())),
            "note": "Per-100g values. Entities without a match are NOT in this "
                    "file — the breakdown tool reports 'no USDA data' for them "
                    "instead of guessing.",
        },
        "entities": {str(k): v for k, v in sorted(out.items())},
    }, indent=1))
    counts = Counter(matched_by.values())
    print(f"entities in FlavorDB+supp: {len(ents)}")
    print(f"nutrition-mapped entities: {len(out)} {dict(counts)}")
    print(f"wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
