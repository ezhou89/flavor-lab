"""Build a compact JSON bundle for the interactive flavor explorer.

Loads the native FlavorDB graph + supplemental layer, emits every ingredient
with its molecule id list, plus a precomputed list of surprising high-sharing
pairs. All numbers are set intersections from the DBs — nothing invented.
"""
import json
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "explorer-bundle.json"

THIN_MAX = 9          # entities with <=9 molecules are flagged thin
SURPRISE_MIN = 60     # shared-molecule floor for "surprise me" pairs


def load():
    con = sqlite3.connect(ROOT / "data" / "flavordb.sqlite")
    con.execute(f"ATTACH DATABASE '{ROOT / 'data' / 'supplemental.sqlite'}' AS supp")
    # Molecules: native first, supplemental overrides/adds by pubchem_id.
    mols = {}
    for pid, name in con.execute(
            "SELECT pubchem_id, common_name FROM molecules"):
        mols[pid] = name or f"PubChem {pid}"
    for pid, name in con.execute(
            "SELECT pubchem_id, common_name FROM supp.molecules"):
        mols.setdefault(pid, name or f"PubChem {pid}")
    # Entities + molecule sets (union across layers).
    ents = {}
    for eid, name, cat in con.execute(
            "SELECT id, name, category_readable FROM entities"):
        ents[eid] = {"id": eid, "name": name, "cat": cat or "",
                     "mols": set()}
    for eid, name, cat in con.execute(
            "SELECT id, name, category_readable FROM supp.entities"):
        ents.setdefault(eid, {"id": eid, "name": name, "cat": cat or "",
                              "mols": set()})
    for eid, pid in con.execute("SELECT entity_id, pubchem_id FROM entity_molecules"):
        ents[eid]["mols"].add(pid)
    for eid, pid in con.execute("SELECT entity_id, pubchem_id FROM supp.entity_molecules"):
        ents[eid]["mols"].add(pid)
    return mols, ents


def main():
    mols, ents = load()
    # Drop entities with zero molecules (unmappable stubs) — they are not
    # in the picker; the UI says so.
    ents = {k: v for k, v in ents.items() if v["mols"]}
    ing = []
    for e in sorted(ents.values(), key=lambda x: x["name"].lower()):
        ing.append({
            "id": e["id"],
            "n": e["name"],
            "c": e["cat"],
            "t": len(e["mols"]) <= THIN_MAX,
            "m": sorted(e["mols"]),
        })
    # Surprising pairs: high shared count, different categories, and the
    # names share no word (so obvious kin like "Cheddar"/"Romano" style
    # pairs and same-category pairs are excluded).
    def words(name):
        return set(w for w in name.lower().replace("&", " ").split()
                   if len(w) > 2)
    pairs = []
    items = list(ents.values())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if a["cat"] and a["cat"] == b["cat"]:
                continue
            if words(a["name"]) & words(b["name"]):
                continue
            shared = len(a["mols"] & b["mols"])
            if shared < SURPRISE_MIN:
                continue
            # Exclude degenerate pairs: near-identical sets and pure
            # nesting (one set contained in the other). FlavorDB carries
            # duplicated generic profiles, so raw counts alone mislead.
            jac = shared / len(a["mols"] | b["mols"])
            if jac >= 0.9:
                continue
            if a["mols"] <= b["mols"] or b["mols"] <= a["mols"]:
                continue
            pairs.append((shared, a["id"], b["id"]))
    pairs.sort(reverse=True)
    surprise = [{"a": a, "b": b, "s": s} for s, a, b in pairs[:25]]

    bundle = {
        "meta": {
            "source": "Local FlavorDB graph (native) + supplemental layer "
                      "(Pandan, MSG, HFCS, Vegetable Oil blend, Corn Syrup)",
            "ingredients": len(ing),
            "molecules": len(mols),
            "links": sum(len(e["mols"]) for e in ents.values()),
            "thin_max": THIN_MAX,
            "counts_only": True,
            "distinct_sets": len({frozenset(e["mols"]) for e in ents.values()}),
            "note": "Shared-molecule counts only. No intensity/OAV data. "
                    "Thin entities (<=9 molecules) are flagged; their counts "
                    "say little. Entities with no mapped molecules are not "
                    "in the picker. Data quirk: only 504 distinct molecule "
                    "sets across 940 entities — FlavorDB reuses generic "
                    "profiles, so near-identical pairs are excluded from "
                    "'Surprise me'.",
        },
        "molecules": {str(k): v for k, v in sorted(mols.items())},
        "ingredients": ing,
        "surprise": surprise,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(bundle, separators=(",", ":")))
    print(f"ingredients: {len(ing)}")
    print(f"molecules: {len(mols)}")
    print(f"links: {bundle['meta']['links']}")
    print(f"surprise pairs: {len(surprise)}")
    print(f"bundle bytes: {OUT.stat().st_size}")
    # Sanity checks against known verified pairs.
    by_name = {e["name"]: e for e in ents.values()}
    def shared(x, y):
        return len(by_name[x]["mols"] & by_name[y]["mols"])
    for x, y in [("Chicken", "Rice"), ("Tomato", "Onion"),
                 ("Apple", "Cinnamon"), ("Tomato", "Basil"),
                 ("Corn", "Tomato"), ("Pandan", "Chicken")]:
        print(f"check {x} ∩ {y} = {shared(x, y)}")
    print("surprise top 5:")
    for p in surprise[:5]:
        a = ents[p["a"]]["name"]; b = ents[p["b"]]["name"]
        print(f"  {a} ∩ {b} = {p['s']}")


if __name__ == "__main__":
    main()
