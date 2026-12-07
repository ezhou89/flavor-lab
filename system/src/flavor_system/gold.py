"""Gold-set eval: re-run every gold pairing, compare to the recorded baseline.

Hard check: count equals expected_count exactly (deterministic regression).
Any graph change that moves a count FAILS until the baseline is version-bumped
with an explanatory note. Soft check: band matches expected_band; mismatches
are WARNINGS, not failures — the first run showed bands are a weak model
(counts are capped by thin entities; see layer-clustering doc §1).
"""
import json
from pathlib import Path

from .pairing import connect, molecule_set

ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = ROOT / "data" / "gold-set.json"


def band_of(count: int) -> str:
    return "high" if count >= 40 else ("medium" if count >= 15 else "low")


def run() -> bool:
    gold = json.loads(GOLD_PATH.read_text())
    con = connect()
    fails, warns = [], []
    for e in gold["entries"]:
        count = len(molecule_set(con, e["a_id"]) &
                    molecule_set(con, e["b_id"]))
        if count != e["expected_count"]:
            fails.append((e, count))
        elif band_of(count) != e["expected_band"]:
            warns.append((e, count))
    print(f"Gold set {gold['version']}: {len(gold['entries'])} entries, "
          f"{len(fails)} count FAILURES, {len(warns)} band warnings")
    for e, count in fails:
        print(f"  FAIL  {e['a']} ∩ {e['b']}: expected "
              f"{e['expected_count']}, got {count}")
    for e, count in warns:
        print(f"  WARN  {e['a']} ∩ {e['b']}: count {count} "
              f"(band {band_of(count)}, expected {e['expected_band']})")
    return not fails
