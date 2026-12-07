"""Recipe reverse-engineer mode.

Map each ingredient name to a FlavorDB entity:
  1. exact match (id / name / alias / synonym token) -> used
  2. else fuzzy candidates via difflib -> FLAGGED, never silently used
  3. else unmapped -> reported as a gap
Overlap report is computed only across exactly-mapped ingredients.
"""
import difflib
import json
from datetime import date
from pathlib import Path

from .pairing import connect, resolve_entity, molecule_set, molecule_rows, supp_attached
from .supplement import lookup_substitution, SUPP_DIR

QUEUE_PATH = Path(__file__).resolve().parents[2] / "data" / "closure-queue.jsonl"


def _is_supplemental(ent) -> bool:
    return ent["id"] is not None and ent["id"] >= 10001


def map_ingredients(con, names: list[str]) -> dict:
    all_names = [r[0] for r in con.execute("SELECT name FROM entities")]
    if supp_attached(con):
        all_names += [r[0] for r in con.execute("SELECT name FROM supp.entities")]
    mapped, fuzzy, unmapped = [], {}, []
    for raw in names:
        name = raw.strip()
        if not name:
            continue
        ent = resolve_entity(con, name)
        if ent is not None:
            kind = "supplemental" if _is_supplemental(ent) else "exact"
            mapped.append((name, ent, kind))
            continue
        sub = lookup_substitution(con, name) if supp_attached(con) else None
        if sub is not None:
            ent = resolve_entity(con, str(sub["resolved_entity_id"]), layer="native")
            mapped.append((name, ent, "substituted"))
            continue
        cands = difflib.get_close_matches(name, all_names, n=3, cutoff=0.6)
        if cands:
            fuzzy[name] = cands
        else:
            unmapped.append(name)
    return {"mapped": mapped, "fuzzy_flagged": fuzzy, "unmapped": unmapped}


def log_gap_findings(con, source: str, mapping: dict) -> int:
    """Append unmapped/fuzzy/thin findings to the closure queue (chef-breakdown
    feedback loop: breakdown -> gap finding -> closure queue -> graph update).
    Returns number of findings logged."""
    n = 0
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with QUEUE_PATH.open("a") as f:
        for name in mapping["unmapped"]:
            f.write(json.dumps({"date": str(date.today()), "source": source,
                                "ingredient": name, "category": "unmapped"}) + "\n")
            n += 1
        for name, cands in mapping["fuzzy_flagged"].items():
            f.write(json.dumps({"date": str(date.today()), "source": source,
                                "ingredient": name, "category": "fuzzy",
                                "candidates": cands}) + "\n")
            n += 1
        for raw, ent, kind in mapping["mapped"]:
            cids = molecule_set(con, ent["id"])
            if len(cids) <= 5:
                f.write(json.dumps({"date": str(date.today()), "source": source,
                                    "ingredient": raw, "category": "thin",
                                    "entity": ent["name"],
                                    "molecules": len(cids)}) + "\n")
                n += 1
    return n


def report(names: list[str], source: str = "recipe") -> str:
    con = connect()
    m = map_ingredients(con, names)
    lines = ["Recipe reverse-engineer — ingredient mapping:"]
    for raw, ent, kind in m["mapped"]:
        if kind == "substituted":
            sub = lookup_substitution(con, raw)
            tag = "SUBSTITUTED" if sub["kind"] == "substituted entity" else "ALIAS"
            extra = (f" — {raw!r} via {sub['kind']}; "
                     f"source: {sub['source_ref']}")
        else:
            tag = {"exact": "exact", "supplemental": "SUPPLEMENTAL"}[kind]
            extra = ""
        lines.append(f"  [{tag}] {raw} -> {ent['name']} (entity {ent['id']}, "
                     f"{ent['category_readable']}){extra}")
    for raw, cands in m["fuzzy_flagged"].items():
        lines.append(f"  [FUZZY — not used] {raw} -> candidates: {', '.join(cands)}")
    for raw in m["unmapped"]:
        lines.append(f"  [UNMAPPED — gap] {raw}")
    if len(m["mapped"]) >= 2:
        sets = [(ent["name"], molecule_set(con, ent["id"])) for _, ent, _ in m["mapped"]]
        lines.append("\nPairwise shared molecules (mapped ingredients only):")
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                inter = sets[i][1] & sets[j][1]
                lines.append(f"  {sets[i][0]} ∩ {sets[j][0]} = {len(inter)}")
        all_inter = set.intersection(*(s for _, s in sets)) if sets else set()
        lines.append(f"\nShared by ALL mapped ingredients: {len(all_inter)}")
        for r in molecule_rows(con, all_inter):
            lines.append(f"  - {r['common_name'] or r['iupac_name']} (PubChem CID {r['pubchem_id']})")
    elif m["mapped"]:
        lines.append("\nOnly one ingredient mapped exactly — no overlaps to compute.")
    else:
        lines.append("\nNo ingredients mapped exactly — nothing computed (gaps above).")
    n_logged = log_gap_findings(con, source, m)
    if n_logged:
        lines.append(f"\nGap findings logged to closure queue: {n_logged} "
                     f"({QUEUE_PATH.name})")
    return "\n".join(lines)
