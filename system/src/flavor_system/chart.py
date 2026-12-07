"""Flavonomics-style SVG chart for one ingredient.

Honesty rules: bar lengths encode COUNTS from the local DB (shared molecules,
descriptor frequency). FlavorDB carries no OAV values, so nothing here is an
OAV/strength measure — that limitation is printed on the chart itself.
"""
import html
from collections import Counter

from .pairing import connect, molecule_set, molecule_rows, top_pairings

W, H = 1200, 800


def top_descriptors(con, entity_id: int, n: int = 10) -> list[tuple[str, int]]:
    """Most frequent flavor-profile descriptor tokens across the entity's molecules."""
    cids = molecule_set(con, entity_id)
    counter: Counter[str] = Counter()
    for r in molecule_rows(con, cids):
        for field in ("flavor_profile", "fema_flavor_profile"):
            for tok in (r[field] or "").replace("@", ",").split(","):
                t = tok.strip().lower()
                if t:
                    counter[t] += 1
    return counter.most_common(n)


def render_svg(entity_name: str, entity_id: int, mol_count: int,
               descriptors: list[tuple[str, int]], partners: list[dict],
               source_line: str | None = None) -> str:
    max_desc = max((c for _, c in descriptors), default=1)
    max_shared = max((p["shared"] for p in partners), default=1)
    if source_line is None:
        source_line = (f'FlavorDB entity {entity_id} · '
                       f'{mol_count} molecules · source: FlavorDB (CC BY-NC-SA 3.0, research use)')
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#fdfcf8"/>',
        f'<text x="60" y="70" font-size="40" font-weight="bold" fill="#1a1a1a">'
        f'{html.escape(entity_name)}</text>',
        f'<text x="60" y="105" font-size="20" fill="#555">'
        f'{html.escape(source_line)}</text>',
        '<text x="60" y="155" font-size="24" font-weight="bold" fill="#1a1a1a">'
        'Top flavor descriptors</text>',
        '<text x="60" y="182" font-size="15" fill="#777">'
        'Bar = number of this ingredient\'s molecules carrying the descriptor in FlavorDB. '
        'Frequency, NOT odor-activity (OAV) — FlavorDB has no OAV data.</text>',
    ]
    y = 205
    for name, count in descriptors:
        bw = int(420 * count / max_desc)
        parts.append(f'<text x="60" y="{y+17}" font-size="17" fill="#222">{html.escape(name)}</text>')
        parts.append(f'<rect x="300" y="{y}" width="{bw}" height="20" fill="#c98a2d"/>')
        parts.append(f'<text x="{310+bw}" y="{y+17}" font-size="16" fill="#444">{count}</text>')
        y += 30
    y += 25
    parts.append(f'<text x="60" y="{y}" font-size="24" font-weight="bold" fill="#1a1a1a">'
                 'Strongest pairing partners (shared molecules)</text>')
    y += 28
    parts.append(f'<text x="60" y="{y}" font-size="15" fill="#777">'
                 'Bar = shared-molecule count vs this ingredient, computed from the local DB. '
                 'Rank among all other entities.</text>')
    y += 22
    for p in partners[:8]:
        bw = int(420 * p["shared"] / max_shared)
        label = f'{p["name"]} (#{p["rank"]}/{p["of"]})'
        parts.append(f'<text x="60" y="{y+17}" font-size="17" fill="#222">{html.escape(label)}</text>')
        parts.append(f'<rect x="430" y="{y}" width="{bw}" height="20" fill="#4a7a5b"/>')
        parts.append(f'<text x="{440+bw}" y="{y+17}" font-size="16" fill="#444">{p["shared"]}</text>')
        y += 30
    parts.append(f'<text x="60" y="{H-30}" font-size="14" fill="#888">'
                 'Deterministic: all numbers are DB lookups + set intersections. '
                 'No OAV/strength values exist in FlavorDB — none are shown or implied.</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def chart_for(query: str, out_path: str) -> str:
    from .pairing import resolve_entity, supp_attached
    con = connect()
    ent = resolve_entity(con, query)
    if ent is None:
        raise SystemExit(f"No exact FlavorDB entity match for: {query!r}")
    cids = molecule_set(con, ent["id"])
    source_line = None
    if ent["id"] >= 10001 and supp_attached(con):
        row = con.execute(
            "SELECT layer_version, source_note FROM supp.entities WHERE id=?",
            (ent["id"],)).fetchone()
        n_oav = con.execute(
            "SELECT COUNT(DISTINCT pubchem_id) FROM supp.intensity "
            "WHERE entity_id=? AND metric='OAV'", (ent["id"],)).fetchone()[0]
        source_line = (f"Supplemental entity {ent['id']} · {len(cids)} molecules · "
                       f"layer {row['layer_version']} · {row['source_note'][:120]}"
                       + (f" · OAV data for {n_oav}/{len(cids)} molecules"
                          if n_oav else ""))
    svg = render_svg(ent["name"], ent["id"], len(cids),
                     top_descriptors(con, ent["id"]), top_pairings(con, ent["id"], 8),
                     source_line=source_line)
    with open(out_path, "w") as f:
        f.write(svg)
    return out_path
