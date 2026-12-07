"""Build variants.json: hand-verified ingredient -> entity mappings.

Source: the recipe records in the two-way scoring pilot and the Maangchi
breakdown script. Only mappings the pilots recorded with kind generic /
form-variant / genus-standin are included, each tagged with its source
recipe. Exact matches are NOT duplicated here (the name index covers
them); unmapped/carrier entries are NOT included.

Run: python3 build_variants.py
"""
import json
import re
import sys
from pathlib import Path

SYSTEM = Path.home() / "workspace" / "flavor-research" / "system"
OUT = Path(__file__).resolve().parents[1] / "src" / "flavor_mcp" / "data" / "variants.json"

sys.path.insert(0, str(SYSTEM / "src"))
sys.path.insert(0, str(SYSTEM / "scripts"))


def norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return " ".join(s.split())


def main():
    import two_way_scoring_pilot as pilot

    variants = {}
    for recipe, source in ((pilot.KYLIE_RICE, "two-way scoring pilot: Kylie rice"),
                           (pilot.HBH_ORZO, "two-way scoring pilot: HBH orzo")):
        for name, grams, _gn, _fdc, ent, kind, _plant in recipe["ingredients"]:
            if ent is None or kind in ("exact", "unmapped", "carrier"):
                continue
            key = norm(name)
            if key in variants and variants[key]["id"] != ent:
                print(f"CONFLICT {name}: {variants[key]} vs {ent} ({kind}) — kept first")
                continue
            variants[key] = {"id": ent, "kind": kind, "source": source,
                             "query": name}

    try:
        import maangchi_bulgogi_jeongol as maangchi
        for rec in getattr(maangchi, "RECIPES", [getattr(maangchi, "RECIPE", None)]):
            if not rec:
                continue
            for ing in rec.get("ingredients", []):
                name, ent, kind = ing[0], ing[4], ing[5]
                if ent is None or kind in ("exact", "unmapped", "carrier"):
                    continue
                key = norm(name)
                if key not in variants:
                    variants[key] = {"id": ent, "kind": kind,
                                     "source": "Maangchi bulgogi-jeongol breakdown",
                                     "query": name}
    except Exception as e:
        print(f"maangchi script not harvested ({e}); continuing with pilot only")

    # White rice: the Kylie record maps it to entity 55 (Rice) and calls it
    # "exact", but the bundle's canonical name is "Rice" — record it as the
    # form-variant it is, with its source.
    variants.setdefault("white rice", {
        "id": 55, "kind": "form-variant",
        "source": "two-way scoring pilot: Kylie rice (entity 55, Rice)",
        "query": "White rice"})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "meta": {
            "source": "Hand mappings recorded in the pilot/breakdown recipe "
                      "records. Kinds: generic / form-variant / genus-standin. "
                      "These are the ONLY non-exact resolutions the server "
                      "applies, and each result is tagged with its kind.",
            "entries": len(variants),
        },
        "variants": variants,
    }, indent=1))
    print(f"variants: {len(variants)}; wrote {OUT}")
    for k, v in sorted(variants.items()):
        print(f"  {k} -> {v['id']} ({v['kind']})")


if __name__ == "__main__":
    main()
