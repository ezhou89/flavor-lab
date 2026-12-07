"""Regression gate: reproduce the 2026-12-03 Parmesan numbers from the local DB.

Expected (verified 2026-12-03 against FlavorDB live + parmesan/flavordb_parmesan_78.json):
  Parmesan (78) = 165 molecules
  Parmesan∩Pear (202) = 37
  Parmesan∩Hazelnut (293) = 19, nested inside the 37
  Parmesan∩Vanilla (245) = 53
Any mismatch = FAIL, reported with evidence. Never fudged.
"""
from .pairing import connect, molecule_set

EXPECTED = {
    "parmesan_count": 165,
    "parmesan_pear": 37,
    "parmesan_hazelnut": 19,
    "parmesan_vanilla": 53,
}
IDS = {"parmesan": 78, "pear": 202, "hazelnut": 293, "vanilla": 245}


def run() -> bool:
    con = connect()
    # Native layer ONLY: supplemental additions must never move this gate.
    sets = {k: molecule_set(con, v, layer="native") for k, v in IDS.items()}
    actual = {
        "parmesan_count": len(sets["parmesan"]),
        "parmesan_pear": len(sets["parmesan"] & sets["pear"]),
        "parmesan_hazelnut": len(sets["parmesan"] & sets["hazelnut"]),
        "parmesan_vanilla": len(sets["parmesan"] & sets["vanilla"]),
    }
    nested = (sets["parmesan"] & sets["hazelnut"]) <= (sets["parmesan"] & sets["pear"])
    ok = True
    print("Regression gate — Parmesan baseline (expected vs actual):")
    for k, exp in EXPECTED.items():
        act = actual[k]
        status = "OK" if act == exp else "MISMATCH"
        if act != exp:
            ok = False
        print(f"  {k}: expected {exp}, actual {act}  [{status}]")
    print(f"  hazelnut-overlap nested inside pear-overlap: {nested}  [{'OK' if nested else 'MISMATCH'}]")
    if not nested:
        ok = False
    print("REGRESSION:", "PASS" if ok else "FAIL")
    return ok
