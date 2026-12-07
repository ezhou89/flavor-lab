"""Flavor Pairing System — Phase 1 CLI.

Commands:
  ingest              fetch all FlavorDB entities (cached) + build SQLite DB
  supplement          build versioned supplemental layer from data/supplemental/*.json + run gate
  info <ingredient>   molecule count + top pairings with ranks
  pair <a> <b> [c]    intersection counts + shared molecule list (CIDs)
  chart <ingredient>  Flavonomics-style SVG (counts only, no invented OAV)
  recipe <a,b,c...>   reverse-engineer: map ingredients, overlap report
  regression          Parmesan baseline gate (must PASS)
"""
import argparse
import sys
from pathlib import Path

from . import ingest as ingest_mod
from .pairing import connect, resolve_entity, molecule_set, molecule_rows, top_pairings, pair_rank
from . import regression as regression_mod
from . import chart as chart_mod
from . import recipe as recipe_mod
from . import supplement as supplement_mod
from . import layers as layers_mod
from . import gold as gold_mod
from . import ask as ask_mod

ROOT = Path(__file__).resolve().parents[2]


def _resolve_or_exit(con, query: str):
    ent = resolve_entity(con, query)
    if ent is None:
        raise SystemExit(f"No exact FlavorDB entity match for: {query!r}")
    return ent


def cmd_ingest(_args) -> int:
    print("Fetching FlavorDB entities (cached re-runs skip existing)...")
    counts = ingest_mod.fetch_all()
    print("Fetch results:", counts)
    stats = ingest_mod.build_db()
    print("DB built:", stats, "->", ingest_mod.DB_PATH)
    return 0


def cmd_info(args) -> int:
    con = connect()
    ent = _resolve_or_exit(con, args.ingredient)
    cids = molecule_set(con, ent["id"])
    print(f"{ent['name']} (entity {ent['id']}, {ent['category_readable']}): {len(cids)} molecules")
    print(f"Top {args.n} pairings by shared molecules:")
    for p in top_pairings(con, ent["id"], args.n):
        print(f"  #{p['rank']}/{p['of']}  {p['name']} [{p['category']}] — {p['shared']} shared")
    return 0


def cmd_pair(args) -> int:
    con = connect()
    ents = [_resolve_or_exit(con, q) for q in args.ingredients]
    sets = [molecule_set(con, e["id"]) for e in ents]
    for i in range(len(ents)):
        for j in range(i + 1, len(ents)):
            inter = sets[i] & sets[j]
            shared, rank, total = pair_rank(con, ents[i]["id"], ents[j]["id"])
            print(f"{ents[i]['name']} ∩ {ents[j]['name']} = {len(inter)} shared "
                  f"(rank #{rank}/{total} for {ents[i]['name']})")
    all_inter = set.intersection(*sets) if sets else set()
    if len(ents) > 2:
        print(f"Shared by all {len(ents)}: {len(all_inter)}")
    print("Shared molecules (all listed ingredients):")
    for r in molecule_rows(con, all_inter):
        print(f"  - {r['common_name'] or r['iupac_name']} (PubChem CID {r['pubchem_id']})")
    return 0


def cmd_chart(args) -> int:
    out = args.out or str(ROOT / "output" / f"{args.ingredient.lower().replace(' ', '-')}.svg")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    chart_mod.chart_for(args.ingredient, out)
    print(f"Chart written: {out}")
    return 0


def cmd_recipe(args) -> int:
    names = [n for chunk in args.ingredients for n in chunk.split(",")]
    print(recipe_mod.report(names))
    return 0


def cmd_profile(args) -> int:
    con = connect()
    ent = _resolve_or_exit(con, args.ingredient)
    cids = molecule_set(con, ent["id"])
    outdir = ROOT / "output" / "profiles"
    outdir.mkdir(parents=True, exist_ok=True)
    slug = ent["name"].lower().replace(" ", "-")
    svg_path = outdir / f"{slug}.svg"
    chart_mod.chart_for(args.ingredient, str(svg_path))
    lines = [
        f"# {ent['name']} — chemical profile",
        f"FlavorDB entity {ent['id']} · {ent['category_readable']} · {len(cids)} molecules",
    ]
    if ent["id"] >= 10001:
        from .pairing import supp_attached
        row = con.execute(
            "SELECT layer_version, source_note FROM supp.entities WHERE id=?",
            (ent["id"],)).fetchone() if supp_attached(con) else None
        lines.append(f"Source: SUPPLEMENTAL layer {row['layer_version']} — {row['source_note']}"
                     if row else "Source: supplemental layer (provenance lookup failed)")
    else:
        lines.append(f"Source: FlavorDB entity_details?id={ent['id']} (CC BY-NC-SA 3.0, research use)")
    lines += [
        "",
        "## Top pairings by shared molecules",
    ]
    for p in top_pairings(con, ent["id"], 15):
        lines.append(f"- #{p['rank']}/{p['of']} {p['name']} [{p['category']}] — {p['shared']} shared")
    lines += ["", f"## Molecules ({len(cids)})"]
    for r in molecule_rows(con, cids):
        prof = (r["flavor_profile"] or "").replace("@", ", ")
        lines.append(f"- {r['common_name'] or r['iupac_name']} (PubChem CID {r['pubchem_id']})"
                     + (f" — {prof}" if prof else ""))
    lines += ["", f"Chart: {slug}.svg (counts only; FlavorDB has no OAV data — none shown)."]
    md_path = outdir / f"{slug}.md"
    md_path.write_text("\n".join(lines) + "\n")
    print(f"Profile written: {md_path} + {svg_path}")
    return 0


def cmd_regression(_args) -> int:
    return 0 if regression_mod.run() else 1


def cmd_layer(args) -> int:
    if args.action == "report":
        print(layers_mod.report())
    elif args.action == "log":
        data = layers_mod.load_layers()
        n = layers_mod.log_layer_findings(data)
        print(f"Logged {n} new layer-cluster findings to the closure queue")
    return 0


def cmd_gold(_args) -> int:
    return 0 if gold_mod.run() else 1


def cmd_ask(args) -> int:
    if args.query == "top":
        return ask_mod.cmd_top(args.ingredient, args.cell)
    if args.query == "bridge":
        return ask_mod.cmd_bridge(args.cell_a, args.cell_b)
    if args.query == "missing":
        names = ([args.ingredient] if args.ingredient else []) + args.ingredients
        return ask_mod.cmd_missing(names)
    raise SystemExit(f"Unknown ask query: {args.query}")


def cmd_supplement(_args) -> int:
    supplement_mod.build()
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="flavor-system", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ingest")
    sub.add_parser("supplement")
    pi = sub.add_parser("info"); pi.add_argument("ingredient"); pi.add_argument("--n", type=int, default=15)
    pp = sub.add_parser("pair"); pp.add_argument("ingredients", nargs="+")
    pc = sub.add_parser("chart"); pc.add_argument("ingredient"); pc.add_argument("--out", default=None)
    pr = sub.add_parser("recipe"); pr.add_argument("ingredients", nargs="+")
    pf = sub.add_parser("profile"); pf.add_argument("ingredient")
    pl = sub.add_parser("layer"); pl.add_argument("action", choices=["report", "log"])
    sub.add_parser("gold")
    pa = sub.add_parser("ask")
    pa.add_argument("query", choices=["top", "bridge", "missing"])
    pa.add_argument("ingredient", nargs="?", default=None)
    pa.add_argument("--cell", default=None)
    pa.add_argument("--cell-a", dest="cell_a", default=None)
    pa.add_argument("--cell-b", dest="cell_b", default=None)
    pa.add_argument("ingredients", nargs="*", default=[])
    sub.add_parser("regression")
    args = p.parse_args(argv)
    fn = {"ingest": cmd_ingest, "supplement": cmd_supplement,
          "info": cmd_info, "pair": cmd_pair,
          "chart": cmd_chart, "recipe": cmd_recipe, "profile": cmd_profile,
          "layer": cmd_layer, "gold": cmd_gold, "ask": cmd_ask,
          "regression": cmd_regression}[args.cmd]
    return fn(args)


if __name__ == "__main__":
    sys.exit(main())
