"""Query layer: make the graph askable by any agent.

Three query forms (structured, not natural language — the interface is small
on purpose; see design doc §5):
  ask top <ingredient> [--cell cuisine:context[:technique]]
      top pairings for an ingredient, optionally restricted to entities
      tagged in one layer cell. Curation layer applied (kills removed,
      keeps marked).
  ask bridge <cellA> <cellB>
      ingredients tagged in BOTH cells (cells as cuisine:context[:technique]).
  ask missing <ingredient> [<ingredient> ...]
      which of these ingredients are unmapped / thin / fuzzy in the graph.
"""
from . import layers as layers_mod
from .curation import apply_curation
from .pairing import connect, resolve_entity, molecule_set, top_pairings
from .recipe import map_ingredients


def _parse_cell(spec: str) -> dict:
    parts = spec.split(":")
    if len(parts) not in (2, 3):
        raise SystemExit("cell must be cuisine:context[:technique], e.g. "
                         "Korean:home cooking:fermentation")
    return {"cuisine": parts[0], "context": parts[1],
            "technique": parts[2] if len(parts) == 3 else None}


def _cell_entity_ids(data: dict, cell: dict) -> set[int]:
    ids = set()
    for tag in layers_mod.derive_tags(data):
        dish = next(d for d in data["dishes"] if d["id"] == tag["dish_id"])
        c = dish["cell"]
        if c.get("cuisine") != cell["cuisine"]:
            continue
        if c.get("context") != cell["context"]:
            continue
        if cell["technique"] is not None and \
                c.get("technique") != cell["technique"]:
            continue
        ids.add(tag["entity_id"])
    return ids


def cmd_top(ingredient: str, cell_spec: str | None) -> int:
    con = connect()
    ent = resolve_entity(con, ingredient)
    if ent is None:
        raise SystemExit(f"No exact FlavorDB entity match for: {ingredient!r}")
    partners = [{"a": ent["name"], "b": p["name"], "shared": p["shared"],
                 "rank": p["rank"]} for p in top_pairings(con, ent["id"], 15)]
    if cell_spec:
        data = layers_mod.load_layers()
        allowed = _cell_entity_ids(data, _parse_cell(cell_spec))
        partners = [p for p in partners
                    if resolve_entity(con, p["b"])["id"] in allowed]
        print(f"Top pairings for {ent['name']} inside cell {cell_spec}:")
    else:
        print(f"Top pairings for {ent['name']}:")
    partners = apply_curation(partners)
    for p in partners[:10]:
        mark = f" [{p['curation']}]" if p.get("curation") else ""
        print(f"  {p['b']} — {p['shared']} shared (rank #{p['rank']}){mark}")
    return 0


def cmd_bridge(cell_a: str, cell_b: str) -> int:
    data = layers_mod.load_layers()
    a_ids = _cell_entity_ids(data, _parse_cell(cell_a))
    b_ids = _cell_entity_ids(data, _parse_cell(cell_b))
    both = a_ids & b_ids
    print(f"Bridge ingredients tagged in BOTH {cell_a} AND {cell_b}:")
    for eid in sorted(both):
        print(f"  {layers_mod._entity_name(eid)}")
    if not both:
        print("  (none — no shared tagged ingredient; this cell pair is "
              "disconnected in the current evidence set)")
    return 0


def cmd_missing(ingredients: list[str]) -> int:
    con = connect()
    m = map_ingredients(con, ingredients)
    print("Missing / thin / fuzzy for this dish:")
    for raw, ent, kind in m["mapped"]:
        n = len(molecule_set(con, ent["id"]))
        flag = " [THIN]" if n <= 5 else ""
        sub = " [SUBSTITUTED]" if kind == "substituted" else ""
        print(f"  mapped: {raw} -> {ent['name']} ({n} molecules){flag}{sub}")
    for name in m["unmapped"]:
        print(f"  UNMAPPED (gap): {name}")
    for name, cands in m["fuzzy_flagged"].items():
        print(f"  FUZZY (flagged, not used): {name} -> {cands}")
    return 0
