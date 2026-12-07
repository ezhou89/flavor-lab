"""Pairwise shared-molecule matrix charts for Phase 2 breakdowns.

Deterministic: every cell is a set intersection from the local FlavorDB DB.
Counts only — FlavorDB has no OAV data; that limitation is printed on-chart.
Thin entities (<10 molecules) are flagged with †, never headlined.
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))
from flavor_system.pairing import connect, molecule_set, resolve_entity

OUT = Path(__file__).parent / "output" / "breakdowns"
OUT.mkdir(parents=True, exist_ok=True)

BREAKDOWNS = {
    "soy-sauce": {
        "title": "Soy Sauce (Kikkoman) — pairwise shared molecules",
        "ingredients": ["Water", "Soybean", "Wheat", "Salt"],
        "gaps": "Label: Water, Soybeans, Wheat, Salt (Kikkoman retail). 'Soybeans' resolved via entity name 'Soybean' (289).",
    },
    "heinz-ketchup": {
        "title": "Heinz Ketchup (US) — pairwise shared molecules",
        "ingredients": ["Tomato", "Vinegar", "Salt", "Onion"],
        "gaps": "Unmapped label items (gaps, not guessed): high fructose corn syrup, corn syrup, spice (unspecified), natural flavoring.",
    },
    "doritos": {
        "title": "Doritos Nacho Cheese (US) — pairwise shared molecules",
        "ingredients": ["Corn", "Cheddar Cheese", "Salt", "Whey", "Buttermilk",
                        "Romano Cheese", "Tomato", "Onion", "Sugar", "Garlic"],
        "gaps": "Unmapped/fuzzy label items (gaps, not guessed): vegetable oil, maltodextrin, MSG, spices, skim milk, bell peppers, colors, flavors, acids.",
    },
}

CELL = 64
LABEL_W = 210
TOP = 190


def shade(v: int, vmax: int) -> str:
    if vmax == 0:
        return "#f3ead9"
    t = v / vmax
    # interpolate #f3ead9 -> #c98a2d
    def mix(a, b):
        return int(a + (b - a) * t)
    return f"#{mix(243,201):02x}{mix(234,138):02x}{mix(217,45):02x}"


def render(slug: str, spec: dict, con) -> tuple[str, str]:
    ents = []
    for name in spec["ingredients"]:
        row = resolve_entity(con, name)
        assert row is not None, f"unresolved: {name}"
        ents.append((row["name"], row["id"], molecule_set(con, row["id"])))
    n = len(ents)
    counts = [[len(ents[i][2] & ents[j][2]) for j in range(n)] for i in range(n)]
    vmax = max(counts[i][j] for i in range(n) for j in range(n) if i != j)
    W = LABEL_W + n * CELL + 40
    H = TOP + n * CELL + 170
    thin = [len(e[2]) < 10 for e in ents]

    def label(i: int) -> str:
        return ents[i][0] + (" †" if thin[i] else "")

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#fdfcf8"/>',
        f'<text x="40" y="60" font-size="34" font-weight="bold" fill="#1a1a1a">{html.escape(spec["title"])}</text>',
        '<text x="40" y="92" font-size="17" fill="#555">Cell = shared-molecule count between the two ingredients, computed from the local FlavorDB snapshot.</text>',
        '<text x="40" y="116" font-size="17" fill="#555">Counts only — FlavorDB has no odor-activity (OAV) data, so this is overlap, not perceived strength.</text>',
        '<text x="40" y="140" font-size="17" fill="#555">Diagonal (grey) = the ingredient\'s own molecule count. † = thin entity (&lt;10 molecules) — flagged, not headlined.</text>',
    ]
    # column headers (rotated)
    for j in range(n):
        x = LABEL_W + j * CELL + CELL // 2
        p.append(f'<text x="{x}" y="{TOP-10}" font-size="15" fill="#222" text-anchor="start" '
                 f'transform="rotate(-35 {x} {TOP-10})">{html.escape(label(j))}</text>')
    for i in range(n):
        y = TOP + i * CELL
        p.append(f'<text x="{LABEL_W-10}" y="{y+CELL//2+6}" font-size="16" fill="#222" '
                 f'text-anchor="end">{html.escape(label(i))}</text>')
        for j in range(n):
            x = LABEL_W + j * CELL
            v = counts[i][j]
            fill = "#e3e0d8" if i == j else shade(v, vmax)
            p.append(f'<rect x="{x}" y="{y}" width="{CELL-2}" height="{CELL-2}" fill="{fill}"/>')
            tcol = "#444" if i == j else ("#fff" if v > vmax * 0.55 else "#222")
            p.append(f'<text x="{x+CELL//2-1}" y="{y+CELL//2+7}" font-size="19" font-weight="bold" '
                     f'fill="{tcol}" text-anchor="middle">{v}</text>')
    fy = TOP + n * CELL + 45
    p.append(f'<text x="40" y="{fy}" font-size="15" fill="#777">{html.escape(spec["gaps"])}</text>')
    p.append(f'<text x="40" y="{fy+26}" font-size="15" fill="#777">Source: FlavorDB (CC BY-NC-SA 3.0, research use) · local snapshot 2026-12-04 · deterministic set intersections</text>')
    p.append("</svg>")

    md = [f"# {spec['title']}", "",
          "Cell = shared-molecule count (FlavorDB local snapshot, deterministic). Counts only — no OAV data. † = thin entity (<10 molecules).", ""]
    md.append("| | " + " | ".join(label(j) for j in range(n)) + " |")
    md.append("|---|" + "---|" * n)
    for i in range(n):
        md.append(f"| {label(i)} | " + " | ".join(str(counts[i][j]) for j in range(n)) + " |")
    md += ["", spec["gaps"], "",
           "Entities: " + ", ".join(f"{e[0]} ({e[1]}, {len(e[2])} molecules)" for e in ents)]
    return "\n".join(p), "\n".join(md)


def main():
    con = connect()
    for slug, spec in BREAKDOWNS.items():
        svg, md = render(slug, spec, con)
        (OUT / f"{slug}.svg").write_text(svg)
        (OUT / f"{slug}.md").write_text(md)
        print(f"wrote {slug}.svg / {slug}.md")


if __name__ == "__main__":
    main()
