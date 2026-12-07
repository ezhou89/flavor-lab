"""Mystery pairing challenge: weekly surprising-but-real pick from the graph.

Selection (deterministic, same inputs -> same pick):
  1. All pairs with shared >= 60, both entities >= 60 molecules.
  2. Exclude the degenerate core: entities >= 90% contained in the Welsh
     onion molecule set (the ~93-molecule core found in the bulgogi
     breakdown — those overlaps are one shared set, not independent pairings).
  3. Exclude near-subsets (shared >= 0.9 * min size) and same-category pairs.
  4. Exclude hub entities (Tea, Apple) — they pair with everything.
  5. Exclude known classics / established combos (denylist below) and
     same-family pairs (fruit x fruit/berry/citrus, seasoning x seasoning).
  6. Highest shared count wins. Ties broken by pair-name ascending.

The pick is a *challenge*, not a claim: Eugene cooks it, verdicts keep/kill,
and the verdict feeds the curation layer (keep = endorsement, kill = negative
eval case + exclusion from future recommendation lists).

Usage: uv run python system/scripts/mystery_pairing.py [--week N]
Writes the challenge card + appends the log entry.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from flavor_system import pairing

ROOT = Path(__file__).resolve().parents[1]
CHALLENGE_DIR = Path(__file__).resolve().parents[2] / "mystery-pairing"
LOG_PATH = CHALLENGE_DIR / "mystery-pairing-log.jsonl"

HUBS = {"Tea", "Apple"}
# Established combos a normal cook would not find surprising, or same-family
# pairs. Each entry is a frozenset of lowercased names.
DENYLIST = {
    frozenset(("tomato", "potato")),        # classic
    frozenset(("mango", "tomato")),         # salsa
    frozenset(("mushroom", "potato")),      # classic
    frozenset(("mushroom", "tomato")),      # classic
    frozenset(("grape", "cocoa")),          # chocolate-covered grapes
    frozenset(("mango", "cocoa")),          # chocolate + mango (dessert)
    frozenset(("guava", "cocoa")),          # chocolate + guava (dessert)
    frozenset(("guava", "tomato")),         # guava BBQ sauce (tomato + guava)
    frozenset(("cocoa", "peanut")),         # peanut butter cups
    frozenset(("rice", "soybean")),         # rice + soy (staple)
    frozenset(("soybean", "tomato")),       # staple
    frozenset(("tomato", "basil")),         # classic
    frozenset(("apple", "cinnamon")),       # classic
    frozenset(("strawberry", "cream")),     # classic
    frozenset(("garlic", "onion")),         # classic
}
# Reserved as strong future picks (not denied — just not week 1):
#   Strawberry x Tomato (149) — chef salad move, good week 2/3 candidate.
FRUIT_CATS = {"Fruit", "Berry", "Fruit Citrus"}
SEASONING_CATS = {"Herb", "Spice", "Plant"}


def load_counts(con):
    rows = con.execute("""
        SELECT e.id, e.name, e.category_readable, COUNT(*) AS n
        FROM (SELECT entity_id, pubchem_id FROM entity_molecules
              UNION ALL SELECT entity_id, pubchem_id FROM supp.entity_molecules) l
        JOIN (SELECT id, name, category_readable FROM entities
              UNION ALL SELECT id, name, category_readable FROM supp.entities) e
          ON e.id = l.entity_id
        GROUP BY e.id
    """).fetchall()
    return {r["id"]: (r["name"], r["category_readable"], r["n"]) for r in rows}


def degenerate_core_ids(con, counts):
    welsh = pairing.resolve_entity(con, "Welsh onion")
    wset = pairing.molecule_set(con, welsh["id"])
    core = set()
    for eid, (nm, cat, n) in counts.items():
        if n < 60:
            continue
        s = pairing.molecule_set(con, eid)
        if len(s & wset) >= 0.9 * n:
            core.add(eid)
    return core


def load_logged_pairs(week: int):
    """Pairs already picked (other weeks) or killed (any week) — excluded
    from future picks. Re-running the same week keeps its own pick."""
    logged = set()
    if LOG_PATH.exists():
        for line in LOG_PATH.read_text().splitlines():
            if not line.strip():
                continue
            e = json.loads(line)
            key = frozenset((e["a"].lower(), e["b"].lower()))
            if e.get("verdict") == "kill" or e.get("week") != week:
                logged.add(key)
    return logged


def candidates(con, counts, core_ids, exclude=frozenset()):
    pairs = con.execute("""
        SELECT a.entity_id AS a, b.entity_id AS b, COUNT(*) AS shared
        FROM (SELECT entity_id, pubchem_id FROM entity_molecules
              UNION ALL SELECT entity_id, pubchem_id FROM supp.entity_molecules) a
        JOIN (SELECT entity_id, pubchem_id FROM entity_molecules
              UNION ALL SELECT entity_id, pubchem_id FROM supp.entity_molecules) b
          ON a.pubchem_id = b.pubchem_id
        WHERE a.entity_id < b.entity_id
        GROUP BY a.entity_id, b.entity_id
        HAVING shared >= 60
        ORDER BY shared DESC
    """).fetchall()
    out = []
    for r in pairs:
        a, b, shared = r["a"], r["b"], r["shared"]
        if a in core_ids or b in core_ids:
            continue
        na, ca, na_n = counts[a]
        nb, cb, nb_n = counts[b]
        if shared >= 0.9 * min(na_n, nb_n):
            continue
        if na_n < 60 or nb_n < 60:
            continue
        if ca == cb:
            continue
        if na in HUBS or nb in HUBS:
            continue
        if ca in FRUIT_CATS and cb in FRUIT_CATS:
            continue
        if ca in SEASONING_CATS and cb in SEASONING_CATS:
            continue
        if frozenset((na.lower(), nb.lower())) in DENYLIST:
            continue
        if frozenset((na.lower(), nb.lower())) in exclude:
            continue
        out.append({
            "a": na, "a_category": ca, "a_molecules": na_n,
            "b": nb, "b_category": cb, "b_molecules": nb_n,
            "shared": shared,
            "jaccard": round(shared / (na_n + nb_n - shared), 3),
        })
    out.sort(key=lambda c: (-c["shared"], c["a"].lower(), c["b"].lower()))
    return out


def shared_flavor_notes(con, a_name, b_name):
    """Shared molecules whose flavor notes mention the pairing's own notes."""
    a = pairing.resolve_entity(con, a_name)
    b = pairing.resolve_entity(con, b_name)
    shared = pairing.molecule_set(con, a["id"]) & pairing.molecule_set(con, b["id"])
    rows = pairing.molecule_rows(con, shared)
    keys = ("potato", "cocoa", "chocolate", "roast", "earthy", "nutty", "baked")
    hits = []
    for r in rows:
        fp = (r["flavor_profile"] or "") + "@" + (r["fema_flavor_profile"] or "")
        if any(k in fp.lower() for k in keys):
            hits.append({"name": r["common_name"], "pubchem_id": r["pubchem_id"],
                         "flavor_profile": r["flavor_profile"] or ""})
    return hits


def main():
    week = int(sys.argv[sys.argv.index("--week") + 1]) if "--week" in sys.argv else 1
    con = pairing.connect()
    counts = load_counts(con)
    core_ids = degenerate_core_ids(con, counts)
    cands = candidates(con, counts, core_ids, exclude=load_logged_pairs(week))
    picked = cands[0]
    a_id = pairing.resolve_entity(con, picked["a"])["id"]
    b_id = pairing.resolve_entity(con, picked["b"])["id"]
    s1, r1, tot1 = pairing.pair_rank(con, a_id, b_id)
    s2, r2, tot2 = pairing.pair_rank(con, b_id, a_id)
    picked["rank_for_a"] = r1
    picked["rank_for_b"] = r2
    picked["of"] = tot1
    picked["top_quartile_cutoff"] = tot1 // 4
    picked["flavor_notes"] = shared_flavor_notes(con, picked["a"], picked["b"])
    picked["week"] = week
    picked["runners_up"] = cands[1:6]
    print(json.dumps({k: v for k, v in picked.items() if k != "flavor_notes"}, indent=2))
    print(f"flavor-note hits: {len(picked['flavor_notes'])}")
    for h in picked["flavor_notes"][:12]:
        print(f"  - {h['name']}: {h['flavor_profile'][:110]}")
    CHALLENGE_DIR.mkdir(exist_ok=True)
    (CHALLENGE_DIR / f"week-{week:02d}-pick.json").write_text(
        json.dumps(picked, indent=2))
    print(f"\nwrote {CHALLENGE_DIR / f'week-{week:02d}-pick.json'}")


if __name__ == "__main__":
    main()
