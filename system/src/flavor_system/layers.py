"""Layer tagging: cuisine / context / technique tags on ingredient entities.

Design: see ../layer-clustering-2026-12-06.md.
Rules enforced here (not just in prose):
  - A tag exists only with a source (every dish carries a source ref).
  - Vocabulary is fixed enums from data/layers.json; an out-of-vocabulary
    value fails validation (fail closed).
  - Every non-unmapped ingredient must resolve to an entity id that exists
    in the native or supplemental DB.
  - Tags are derived in memory from dishes. Nothing here writes to the native
    or supplemental DBs. Rollback = delete data/layers.json.
  - Resolution kinds: exact / alias / form-variant / substituted / unmapped.
    Substituted tags are flagged wherever they are reported.
"""
import itertools
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

from .pairing import connect, molecule_set, resolve_entity, supp_attached

ROOT = Path(__file__).resolve().parents[2]
LAYERS_PATH = ROOT / "data" / "layers.json"
QUEUE_PATH = ROOT / "data" / "closure-queue.jsonl"

RESOLUTIONS = ("exact", "alias", "form-variant", "substituted", "unmapped")

# The 45-cell cuisine x context matrix from the v2 chef shortlist.
MATRIX_CUISINES = ["American", "Japanese", "Korean", "Thai", "Mexican"]
MATRIX_CONTEXTS = ["home cooking", "fine dining", "street food",
                   "baking & dessert", "BBQ & grilling", "meal prep",
                   "soups & stews", "seafood", "plant-based"]


def load_layers() -> dict:
    """Load + validate data/layers.json. Raises SystemExit on any violation."""
    if not LAYERS_PATH.exists():
        raise SystemExit(f"Layer file missing: {LAYERS_PATH}")
    data = json.loads(LAYERS_PATH.read_text())
    vocab = data["vocabulary"]
    con = connect()
    native_ids = {r[0] for r in con.execute("SELECT id FROM entities")}
    supp_ids = set()
    if supp_attached(con):
        supp_ids = {r[0] for r in con.execute("SELECT id FROM supp.entities")}
    errors = []
    for dish in data["dishes"]:
        if not dish.get("source", {}).get("ref"):
            errors.append(f"{dish['id']}: missing source ref")
        cell = dish["cell"]
        for axis in ("cuisine", "context", "technique"):
            v = cell.get(axis)
            if v is not None and v not in vocab[axis]:
                errors.append(f"{dish['id']}: {axis}={v!r} not in vocabulary")
        for ing in dish["ingredients"]:
            if ing["resolution"] not in RESOLUTIONS:
                errors.append(f"{dish['id']}/{ing['name']}: bad resolution "
                              f"{ing['resolution']!r}")
            if ing["resolution"] == "unmapped":
                if ing.get("entity_id") is not None:
                    errors.append(f"{dish['id']}/{ing['name']}: unmapped but "
                                  f"has entity_id")
            else:
                if ing.get("entity_id") not in native_ids | supp_ids:
                    errors.append(f"{dish['id']}/{ing['name']}: entity_id "
                                  f"{ing.get('entity_id')} not in any DB")
    if errors:
        raise SystemExit("layers.json validation FAILED:\n" + "\n".join(errors))
    return data


def derive_tags(data: dict) -> list[dict]:
    """One tag per non-null layer axis, per mapped ingredient, per dish."""
    tags = []
    for dish in data["dishes"]:
        cell = dish["cell"]
        for ing in dish["ingredients"]:
            if ing["resolution"] == "unmapped":
                continue
            for axis in ("cuisine", "context", "technique"):
                value = cell.get(axis)
                if value is None:
                    continue
                tags.append({
                    "entity_id": ing["entity_id"],
                    "entity_name": _entity_name(ing["entity_id"]),
                    "ingredient_name": ing["name"],
                    "axis": axis, "value": value,
                    "dish_id": dish["id"],
                    "resolution": ing["resolution"],
                    "source": dish["source"]["ref"],
                })
    return tags


def _entity_name(entity_id: int) -> str:
    con = connect()
    row = con.execute("SELECT name FROM entities WHERE id=?",
                      (entity_id,)).fetchone()
    if row:
        return row[0]
    if supp_attached(con):
        row = con.execute("SELECT name FROM supp.entities WHERE id=?",
                          (entity_id,)).fetchone()
        if row:
            return row[0]
    return f"entity:{entity_id}"


def cell_key(dish: dict) -> str:
    c = dish["cell"]
    return f"{c.get('cuisine') or '?'} x {c.get('context') or '?'} x " \
           f"{c.get('technique') or '?'}"


def cell_ingredients(data: dict) -> dict[str, dict]:
    """Per evidence dish: mapped ingredients, molecule counts, mapped %."""
    con = connect()
    out = {}
    for dish in data["dishes"]:
        mapped, unmapped = [], []
        for ing in dish["ingredients"]:
            if ing["resolution"] == "unmapped":
                unmapped.append(ing["name"])
            else:
                mapped.append({
                    "name": ing["name"],
                    "entity_id": ing["entity_id"],
                    "entity_name": _entity_name(ing["entity_id"]),
                    "molecules": len(molecule_set(con, ing["entity_id"])),
                    "resolution": ing["resolution"],
                })
        total = len(dish["ingredients"])
        out[dish["id"]] = {
            "dish": dish["name"], "cell": cell_key(dish),
            "cuisine": dish["cell"].get("cuisine"),
            "context": dish["cell"].get("context"),
            "technique": dish["cell"].get("technique"),
            "mapped": mapped, "unmapped": unmapped,
            "mapped_pct": round(100 * len(mapped) / total, 1) if total else 0,
        }
    return out


def ingredient_cells(data: dict) -> dict[int, dict]:
    """entity_id -> {name, cells: {cell_key}, dishes: [dish_id], resolutions}."""
    out = {}
    for dish in data["dishes"]:
        for ing in dish["ingredients"]:
            if ing["resolution"] == "unmapped":
                continue
            e = out.setdefault(ing["entity_id"], {
                "entity_name": _entity_name(ing["entity_id"]),
                "cells": set(), "dishes": set(), "resolutions": set(),
            })
            e["cells"].add(cell_key(dish))
            e["dishes"].add(dish["id"])
            e["resolutions"].add(ing["resolution"])
    return out


def bridge_ingredients(data: dict, min_cells: int = 2) -> list[dict]:
    """Ingredients appearing in >= min_cells distinct cells."""
    con = connect()
    rows = []
    for eid, info in ingredient_cells(data).items():
        if len(info["cells"]) >= min_cells:
            rows.append({
                "entity_id": eid, "entity_name": info["entity_name"],
                "n_cells": len(info["cells"]),
                "cells": sorted(info["cells"]),
                "n_dishes": len(info["dishes"]),
                "via_substitution": "substituted" in info["resolutions"],
                "molecules": len(molecule_set(con, eid)),
            })
    return sorted(rows, key=lambda r: (-r["n_cells"], -r["n_dishes"],
                                       r["entity_name"]))


def signature_ingredients(data: dict) -> list[dict]:
    """Ingredients appearing in exactly one cell (cell-defining)."""
    con = connect()
    rows = []
    for eid, info in ingredient_cells(data).items():
        if len(info["cells"]) == 1:
            rows.append({
                "entity_id": eid, "entity_name": info["entity_name"],
                "cell": sorted(info["cells"])[0],
                "via_substitution": "substituted" in info["resolutions"],
                "molecules": len(molecule_set(con, eid)),
            })
    return sorted(rows, key=lambda r: (r["cell"], r["entity_name"]))


def top_pairs_in_cell(con, mapped: list[dict], n: int = 5) -> list[dict]:
    """Strongest pairwise shared-molecule counts within one cell's ingredients."""
    sets = {m["entity_id"]: molecule_set(con, m["entity_id"]) for m in mapped}
    names = {m["entity_id"]: m["entity_name"] for m in mapped}
    rows = []
    for a, b in itertools.combinations(sorted(sets), 2):
        rows.append({"a": names[a], "b": names[b],
                     "shared": len(sets[a] & sets[b])})
    return sorted(rows, key=lambda r: -r["shared"])[:n]


def empty_cells(data: dict) -> list[dict]:
    """45-cell matrix cells with no evidence dish. Zero tagged ingredients."""
    covered = {(d["cell"].get("cuisine"), d["cell"].get("context"))
               for d in data["dishes"]}
    return [{"cuisine": cu, "context": cx, "tagged_ingredients": 0}
            for cu in MATRIX_CUISINES for cx in MATRIX_CONTEXTS
            if (cu, cx) not in covered]


def log_layer_findings(data: dict) -> int:
    """Append unmapped-ingredient + empty-cell findings to the closure queue.

    Dedupes against existing entries by (ingredient, category). Returns the
    number of NEW findings logged.
    """
    existing = set()
    if QUEUE_PATH.exists():
        for line in QUEUE_PATH.read_text().splitlines():
            try:
                e = json.loads(line)
                existing.add((e.get("ingredient"), e.get("category")))
            except json.JSONDecodeError:
                pass
    new_entries = []
    for dish in data["dishes"]:
        for ing in dish["ingredients"]:
            if ing["resolution"] != "unmapped":
                continue
            key = (ing["name"], "unmapped")
            if key in existing:
                continue
            entry = {"date": str(date.today()), "source": "layer-cluster",
                     "ingredient": ing["name"], "category": "unmapped",
                     "cell": cell_key(dish), "dish": dish["id"]}
            if ing.get("note"):
                entry["note"] = ing["note"]
            new_entries.append(entry)
            existing.add(key)
    for cell in empty_cells(data):
        key = (f"{cell['cuisine']} x {cell['context']}", "empty-cell")
        if key in existing:
            continue
        new_entries.append({
            "date": str(date.today()), "source": "layer-cluster",
            "ingredient": key[0], "category": "empty-cell",
            "note": "no evidence dish in this cell; zero tagged ingredients"})
        existing.add(key)
    if new_entries:
        QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with QUEUE_PATH.open("a") as f:
            for e in new_entries:
                f.write(json.dumps(e) + "\n")
    return len(new_entries)


def report() -> str:
    """Full pilot cluster report (deterministic text)."""
    con = connect()
    data = load_layers()
    cells = cell_ingredients(data)
    bridges = bridge_ingredients(data)
    sigs = signature_ingredients(data)
    empties = empty_cells(data)
    lines = [f"Layer clustering pilot — {data['version']}",
             f"Evidence dishes: {len(data['dishes'])}; "
             f"derived tags: {len(derive_tags(data))}",
             ""]
    for dish_id, c in cells.items():
        lines.append(f"== {c['dish']} [{c['cell']}]")
        lines.append(f"   mapped {len(c['mapped'])}/{len(c['mapped']) + len(c['unmapped'])} "
                     f"({c['mapped_pct']}%)")
        if c["unmapped"]:
            lines.append(f"   UNMAPPED: {', '.join(c['unmapped'])}")
        for p in top_pairs_in_cell(con, c["mapped"]):
            lines.append(f"   {p['a']} ∩ {p['b']} = {p['shared']}")
        lines.append("")
    lines.append(f"== BRIDGE ingredients (>=2 cells): {len(bridges)}")
    for b in bridges:
        flag = " [via substitution]" if b["via_substitution"] else ""
        lines.append(f"   {b['entity_name']} — {b['n_cells']} cells, "
                     f"{b['molecules']} molecules{flag}")
    lines.append("")
    lines.append(f"== SIGNATURE ingredients (1 cell): {len(sigs)}")
    for s in sigs:
        flag = " [via substitution]" if s["via_substitution"] else ""
        lines.append(f"   {s['entity_name']} — {s['cell']}{flag}")
    lines.append("")
    lines.append(f"== EMPTY cells in 45-cell matrix: {len(empties)}")
    for e in empties:
        lines.append(f"   {e['cuisine']} x {e['context']}")
    return "\n".join(lines)
