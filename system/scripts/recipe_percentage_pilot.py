#!/usr/bin/env python3
"""Recipe-percentage pilot (2026-12-06) — weighted molecule profiles, SHARE-ONLY.

Model: each ingredient contributes its molecule set scaled by its mass
fraction in the recipe. Voice(i) = mass_fraction(i) * |molecules(i)|.
A molecule's weight = sum of mass fractions of the ingredients containing it.
Share-only: FlavorDB has no concentration/OAV data, so these are relative
contributions, NOT perceived-intensity claims. Where OAV exists (pandan
2-AP), it is reported alongside as the contrast case.

Quantities: Hainan master stock, from the real recipe record
(hainan-chicken-2026-12-06.md + main-chat recipe). Gram amounts stated in
the recipe are used verbatim; unit->gram conversions use standard culinary
averages and are FLAGGED. Rice is excluded from the pot weights: no rice
quantity is in the recipe record, and rice is a carrier (cooked in the
finished stock), not a pot ingredient.

Deterministic: pure SQLite reads + arithmetic. No writes to any DB.
"""
import sqlite3
from pathlib import Path

SYS = Path.home() / "workspace" / "flavor-research" / "system" / "data"
NATIVE = SYS / "flavordb.sqlite"
SUPP = SYS / "supplemental.sqlite"


def molset(con, eid):
    rows = con.execute(
        "SELECT pubchem_id FROM entity_molecules WHERE entity_id=?", (eid,)
    ).fetchall()
    return {r[0] for r in rows}


def molname(con, cid):
    row = con.execute(
        "SELECT common_name FROM molecules WHERE pubchem_id=?", (cid,)
    ).fetchone()
    return row[0] if row and row[0] else f"CID {cid}"


def main():
    nat = sqlite3.connect(f"file:{NATIVE}?mode=ro", uri=True)
    sup = sqlite3.connect(f"file:{SUPP}?mode=ro", uri=True)

    # --- regression gate (native-only, must reproduce exactly) ---
    def shared(a, b):
        return len(molset(nat, a) & molset(nat, b))

    # Gate IDs are the regression module's own (regression.py IDS):
    # Parmesan Cheese 78, Pear 202, Hazelnut 293, Vanilla 245.
    ids = {"Parmesan": 78, "Pear": 202, "Hazelnut": 293, "Vanilla": 245}
    print("GATE Parmesan molecules:", len(molset(nat, ids["Parmesan"])))
    print("GATE Parmesan∩Pear:", shared(ids["Parmesan"], ids["Pear"]))
    print("GATE Parmesan∩Hazelnut:", shared(ids["Parmesan"], ids["Hazelnut"]))
    print("GATE Parmesan∩Vanilla:", shared(ids["Parmesan"], ids["Vanilla"]))

    # --- Hainan pot ---
    # (name, entity_id, db, mass_g, mass_note)
    pot = [
        ("Water", 794, nat, 3000.0, "given: 3L"),
        ("Chicken", 272, nat, 1474.0, "given: 3-3.5 lb, midpoint 3.25 lb = 1474g"),
        ("Ginger", 333, nat, 60.0, "given: 60g"),
        ("Welsh onion (scallion)", 472, nat, 67.5,
         "CONVERTED: 4-5 scallions x 15g, midpoint"),
        ("Salt", 778, nat, 36.0, "CONVERTED: 2 tbsp x 18g"),
        ("Garlic", 259, nat, 12.0, "CONVERTED: 4 cloves x 3g"),
        ("Pandan", 10001, sup, 7.0, "CONVERTED: 3-4 leaves x 2g, midpoint"),
        ("Sugar", 781, nat, 4.0, "CONVERTED: 1 tsp x 4g"),
        ("White Pepper", 399, nat, 2.3, "CONVERTED: 1 tsp x 2.3g"),
    ]
    total_mass = sum(p[3] for p in pot)
    print(f"\nHAINAN POT total mass: {total_mass:.1f} g")
    sets = {}
    for name, eid, con, mass, note in pot:
        sets[name] = molset(con, eid)
    union = set().union(*sets.values())
    print(f"HAINAN union molecules: {len(union)}")
    print(f"\n{'ingredient':24s} {'mass_g':>7s} {'mass%':>6s} {'mols':>5s} "
          f"{'voice':>7s} {'voice%':>7s} {'unique':>6s} {'uniq_wt%':>8s}")
    total_voice = 0.0
    rows = []
    for name, eid, con, mass, note in pot:
        w = mass / total_mass
        n = len(sets[name])
        voice = w * n
        total_voice += voice
        others = set().union(*[s for k, s in sets.items() if k != name])
        unique = sets[name] - others
        rows.append((name, mass, w, n, voice, len(unique), note))
    for name, mass, w, n, voice, nuniq, note in rows:
        print(f"{name:24s} {mass:7.1f} {100*w:5.2f}% {n:5d} "
              f"{voice:7.3f} {100*voice/total_voice:6.2f}% {nuniq:6d} "
              f"{100*w*nuniq/total_voice:7.2f}%  [{note}]")
    print(f"{'TOTAL voice':24s} {'':7s} {'':6s} {'':5s} {total_voice:7.3f}")

    # Pandan overlap verification (gap-closure pilot claims: Ch∩Pan 1, Rice∩Pan 3, Gin∩Pan 4)
    pan = sets["Pandan"]
    print("\nPANDAN overlap verification:")
    print("  Chicken∩Pandan:", len(sets["Chicken"] & pan), "(pilot claimed 1)")
    print("  Ginger∩Pandan:", len(sets["Ginger"] & pan), "(pilot claimed 4)")
    print("  Rice∩Pandan:", len(molset(nat, 55) & pan), "(pilot claimed 3)")
    print("  Pandan unique molecules:", len(pan - set().union(
        *[s for k, s in sets.items() if k != "Pandan"])))
    print("  Pandan unique molecule names:",
          [molname(sup, c) for c in sorted(
              pan - set().union(*[s for k, s in sets.items() if k != "Pandan"]))])
    # All-ingredient shared molecules and their weight (= 1.0 by construction)
    shared_all = set.intersection(*sets.values())
    print(f"\nMolecules in ALL {len(sets)} pot ingredients: {len(shared_all)} "
          f"(each carries weight 1.00 = full mass fraction sum)")
    # Top molecules by weight
    from collections import defaultdict
    mw = defaultdict(float)
    for name, eid, con, mass, note in pot:
        w = mass / total_mass
        for c in sets[name]:
            mw[c] += w
    top = sorted(mw.items(), key=lambda kv: -kv[1])[:12]
    print("\nTop molecules by mass-fraction weight (pot):")
    for cid, w in top:
        holders = [n for n, s in sets.items() if cid in s]
        print(f"  {w:.3f}  {molname(nat, cid)}  (in {len(holders)}: "
              f"{', '.join(holders)})")
    # Buried: unique molecules of the three smallest-mass ingredients
    print("\nBuried-note check (unique molecules x mass fraction):")
    mass_by_name = {p[0]: p[3] for p in pot}
    ginger_others = set().union(*[s for k, s in sets.items() if k != "Ginger"])
    ginger_uniq_voice = (len(sets["Ginger"] - ginger_others)
                         * mass_by_name["Ginger"] / total_mass)
    for name in ("Pandan", "White Pepper", "Sugar"):
        others = set().union(*[s for k, s in sets.items() if k != name])
        uniq = sets[name] - others
        w = mass_by_name[name] / total_mass
        print(f"  {name}: {len(uniq)} unique molecules x {w:.4f} mass frac = "
              f"{len(uniq)*w:.4f} total voice (vs ginger unique voice "
              f"{ginger_uniq_voice:.3f})")

    # --- Heinz ketchup reverse-engineering ---
    # Published label order = FDA descending weight order (ordinal only, no amounts).
    print("\n=== HEINZ KETCHUP (US) — reverse-engineer ===")
    label = [
        ("Tomato (via Tomato Concentrate)", 364, nat, "label #1 by weight"),
        ("Vinegar (Distilled Vinegar)", 322, nat, "label #2 by weight"),
        ("High Fructose Corn Syrup", None, None, "label #3 by weight — UNMAPPED"),
        ("Corn Syrup", None, None, "label #4 by weight — UNMAPPED"),
        ("Salt", 778, nat, "label #5 by weight"),
        ("Spice (unspecified)", None, None, "label #6 by weight — UNMAPPED"),
        ("Onion (via Onion Powder)", 348, nat, "label #7 by weight"),
        ("Natural Flavoring", None, None, "label #8 by weight — UNMAPPED"),
    ]
    hsets = {}
    for name, eid, con, note in label:
        if eid is not None:
            hsets[name] = molset(con, eid)
    hunion = set().union(*hsets.values())
    print(f"Mapped union molecules: {len(hunion)}")
    print(f"Unmapped label positions: 4 of 8 (HFCS #3, Corn Syrup #4, "
          f"Spice #6, Natural Flavoring #8)")
    for name, s in hsets.items():
        others = set().union(*[v for k, v in hsets.items() if k != name])
        uniq = s - others
        print(f"  {name}: {len(s)} molecules, {len(uniq)} unique "
              f"({100*len(uniq)/len(hunion):.1f}% of union), "
              f"{100*len(s)/len(hunion):.1f}% of union present")
    print("  Tomato∩Onion:", len(hsets["Tomato (via Tomato Concentrate)"] &
                                 hsets["Onion (via Onion Powder)"]))
    print("  Tomato∩Vinegar:", len(hsets["Tomato (via Tomato Concentrate)"] &
                                   hsets["Vinegar (Distilled Vinegar)"]))
    print("  Vinegar∩Onion:", len(hsets["Vinegar (Distilled Vinegar)"] &
                                  hsets["Onion (via Onion Powder)"]))


if __name__ == "__main__":
    main()
