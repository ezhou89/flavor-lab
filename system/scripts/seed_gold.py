"""Seed data/gold-set.json: ~50 known pairings with verified counts.

Run once to build the baseline; `flavor-system gold` re-checks it.
Each entry: (a, b, expected band, expectation source, note).
Bands (shared-molecule count): high >= 40, medium 15-39, low < 15.
Band is a soft check (WARNING on mismatch); exact-count equality is the
hard regression check. Counts are deterministic DB lookups — any graph
change that moves a count must be explained and the baseline version-bumped.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from flavor_system.pairing import connect, resolve_entity, molecule_set

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "gold-set.json"

# (a, b, band, expectation_source, note)
PAIRS = [
    # Verified in prior runs (Dec 3-7, 2026) — counts recorded as baselines.
    ("Parmesan Cheese", "Pear", "high", "verified 2026-12-03", ""),
    ("Parmesan Cheese", "Hazelnut", "medium", "verified 2026-12-03",
     "nested inside the pear overlap"),
    ("Parmesan Cheese", "Vanilla", "high", "verified 2026-12-03",
     "HIGH COUNT BUT KILLED by curation (rage bait) — gold also tests that "
     "the curation layer demotes it"),
    ("Apple", "Cinnamon", "high", "verified 2026-12-04 test set (keep)", ""),
    ("Tomato", "Basil", "high", "verified 2026-12-04 test set (keep)", ""),
    ("Soybean", "Wheat", "high", "verified 2026-12-05 breakdown", ""),
    ("Tomato", "Onion", "high", "verified 2026-12-05 breakdown", ""),
    ("Tomato", "Vinegar", "medium", "verified 2026-12-05 breakdown", ""),
    ("Corn", "Tomato", "high", "verified 2026-12-05 breakdown", ""),
    ("Onion", "Garlic", "high", "verified 2026-12-05 breakdown", ""),
    ("Cheddar Cheese", "Romano Cheese", "high", "verified 2026-12-05 breakdown", ""),
    ("Chicken", "Rice", "high", "verified 2026-12-06 Hainan run", ""),
    ("Chicken", "Ginger", "medium", "verified 2026-12-06 Hainan run", ""),
    ("Ginger", "Garlic", "high", "verified 2026-12-06 Hainan run", ""),
    ("Ginger", "Rice", "high", "verified 2026-12-06 Hainan run", ""),
    ("Garlic", "Rice", "high", "verified 2026-12-06 Hainan run", ""),
    ("Corn", "Onion", "high", "verified 2026-12-05 breakdown", ""),
    ("Tomato", "Garlic", "high", "verified 2026-12-05 breakdown", ""),
    ("Corn", "Garlic", "high", "verified 2026-12-05 breakdown", ""),
    ("Corn", "Cheddar Cheese", "medium", "verified 2026-12-05 breakdown",
     "count is mid-pack for Corn by rank — band is rank-based here, not count-based"),
    ("Corn", "Romano Cheese", "medium", "verified 2026-12-05 breakdown", ""),
    ("Vinegar", "Onion", "low", "verified 2026-12-05 breakdown", ""),
    ("Chicken", "Garlic", "medium", "verified 2026-12-06 Hainan run", ""),
    ("Chicken", "Pandan", "low", "verified 2026-12-06 pilot (supplemental)",
     "perfume-not-pairing: pandan perfumes the dish, it does not pair with chicken"),
    ("Rice", "Pandan", "low", "verified 2026-12-06 pilot (supplemental)", ""),
    ("Ginger", "Pandan", "low", "verified 2026-12-06 pilot (supplemental)", ""),
    ("Ginger", "Carrot", "high", "verified 2026-12-07 layer pilot", ""),
    ("Rice", "Peanut", "high", "verified 2026-12-07 layer pilot", ""),
    ("Soybean", "Salt", "low", "verified 2026-12-07 layer pilot",
     "thin entity (Salt, 4 molecules) — regression only, no signal"),
    ("Chicken", "Welsh onion", "low", "verified 2026-12-06 Hainan run",
     "DEGENERATE entity (all 94 Welsh-onion molecules shared with ginger/garlic/rice) — regression only, do not read as signal"),
    # Classics + weird — counts computed now as baselines; expectation is
    # culinary consensus, not a prior run.
    ("Strawberry", "Cream", "high", "culinary consensus", ""),
    ("Chocolate", "Strawberry", "high", "culinary consensus", ""),
    ("Lemon", "Chicken", "high", "culinary consensus", ""),
    ("Garlic", "Butter", "high", "culinary consensus", ""),
    ("Tomato", "Mozzarella", "high", "culinary consensus", ""),
    ("Basil", "Mozzarella", "high", "culinary consensus", ""),
    ("Chocolate", "Capsicum", "medium", "culinary consensus (weird classic)", ""),
    ("Strawberry", "Balsamic Vinegar", "medium", "culinary consensus (weird)", ""),
    ("Watermelon", "Feta Cheese", "medium", "culinary consensus (weird)", ""),
    ("Coffee", "Chocolate", "high", "culinary consensus", ""),
    ("Peanut", "Chocolate", "high", "culinary consensus", ""),
    ("Apple", "Cheddar Cheese", "medium", "culinary consensus", ""),
    ("Pork", "Apple", "high", "culinary consensus", ""),
    ("Salmon", "Lemon", "high", "culinary consensus", ""),
    ("Mushroom", "Garlic", "high", "culinary consensus", ""),
    ("Cucumber", "Mint", "high", "culinary consensus", ""),
    ("Mango", "Capsicum", "medium", "culinary consensus", ""),
    ("Banana", "Peanut Butter", "high", "culinary consensus", ""),
    ("Beef", "Mushroom", "high", "culinary consensus", ""),
    ("Strawberry", "Mint", "medium", "culinary consensus", ""),
    ("Chocolate", "Orange", "high", "culinary consensus", ""),
    ("Vanilla", "Chocolate", "high", "culinary consensus", ""),
    ("Onion", "Butter", "high", "culinary consensus", ""),
]


def band_of(count: int) -> str:
    return "high" if count >= 40 else ("medium" if count >= 15 else "low")


def main() -> int:
    con = connect()
    entries, unresolved = [], []
    for a, b, band, src, note in PAIRS:
        ea, eb = resolve_entity(con, a), resolve_entity(con, b)
        if ea is None or eb is None:
            unresolved.append((a, b, "a" if ea is None else "b"))
            continue
        count = len(molecule_set(con, ea["id"]) & molecule_set(con, eb["id"]))
        layer = "supplemental" if ea["id"] >= 10001 or eb["id"] >= 10001 else "native"
        entries.append({
            "a": ea["name"], "b": eb["name"],
            "a_id": ea["id"], "b_id": eb["id"],
            "expected_count": count, "expected_band": band,
            "band_rule": "high>=40, medium 15-39, low <15 (shared molecules)",
            "expectation_source": src, "layer": layer,
            "note": note,
        })
    OUT.write_text(json.dumps(
        {"version": "gold-2026-12-07-v1", "created": "2026-12-07",
         "pass_rule": "hard: count equals expected_count exactly. "
                      "soft: band matches expected_band (WARNING on mismatch). "
                      "Any graph change moving a count must be explained and "
                      "the baseline version-bumped with a note.",
         "entries": entries}, indent=2) + "\n")
    print(f"Wrote {len(entries)} gold entries to {OUT}")
    print(f"Band mismatches at baseline (expected vs count-band):")
    for e in entries:
        if band_of(e["expected_count"]) != e["expected_band"]:
            print(f"  {e['a']} ∩ {e['b']}: count {e['expected_count']} "
                  f"-> band {band_of(e['expected_count'])}, "
                  f"expected {e['expected_band']} ({e['note'] or 'no note'})")
    if unresolved:
        print(f"UNRESOLVED ({len(unresolved)}) — excluded, needs entity work:")
        for a, b, side in unresolved:
            print(f"  {a} ∩ {b}: unresolvable side = {side}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
