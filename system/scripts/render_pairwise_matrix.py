"""Render a pairwise shared-molecule heatmap SVG from a breakdown JSON.

Style matches the Phase 2 matrices (doritos.svg etc.): cream background,
amber heat scale, grey diagonal = own molecule count, thin entities flagged †.
Counts only — FlavorDB has no OAV data.

Usage: uv run python scripts/render_pairwise_matrix.py <breakdown.json> <out.svg> "<Title>"
"""
import json
import sys
from pathlib import Path


def color(v: int, vmax: int) -> str:
    if vmax == 0:
        return "#f1e7d3"
    t = v / vmax
    # cream -> amber ramp (matches Phase 2 matrices)
    stops = [(0.0, (241, 231, 211)), (0.35, (231, 207, 169)),
             (0.65, (201, 138, 45)), (1.0, (168, 92, 20))]
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0
            r = round(c0[0] + f * (c1[0] - c0[0]))
            g = round(c0[1] + f * (c1[1] - c0[1]))
            b = round(c0[2] + f * (c1[2] - c0[2]))
            return f"#{r:02x}{g:02x}{b:02x}"
    return "#a85c14"


def main():
    jpath, out_path, title = sys.argv[1], sys.argv[2], sys.argv[3]
    data = json.loads(Path(jpath).read_text())
    ings = [(nm, m) for nm, _e, _g, _k, m in data["d_ingredients"]]
    names = [nm for nm, _ in ings]
    n = len(names)
    pair = {(a, b): s for a, b, s in data["pairs"]}
    vmax = max((s for _a, _b, s in data["pairs"]), default=0)

    cell = 62
    label_w = 200
    top = 190
    width = label_w + cell * n + 40
    height = top + cell * n + 90
    L = []
    L.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" font-family="Helvetica, Arial, sans-serif">')
    L.append(f'<rect width="{width}" height="{height}" fill="#fdfcf8"/>')
    L.append(f'<text x="40" y="60" font-size="34" font-weight="bold" fill="#1a1a1a">{title}</text>')
    L.append('<text x="40" y="92" font-size="17" fill="#555">Cell = shared-molecule count between the two '
             'ingredients, computed from the local FlavorDB snapshot.</text>')
    L.append('<text x="40" y="116" font-size="17" fill="#555">Counts only — FlavorDB has no odor-activity '
             '(OAV) data, so this is overlap, not perceived strength.</text>')
    L.append('<text x="40" y="140" font-size="17" fill="#555">Diagonal (grey) = the ingredient\'s own '
             'molecule count. † = thin entity (&lt;10 molecules) — flagged, not headlined.</text>')
    for j, nm in enumerate(names):
        x = label_w + 32 + j * cell
        L.append(f'<text x="{x}" y="{top - 10}" font-size="15" fill="#222" text-anchor="start" '
                 f'transform="rotate(-35 {x} {top - 10})">{nm}</text>')
    for i, (nm, mols) in enumerate(ings):
        y = top + i * cell
        L.append(f'<text x="{label_w - 10}" y="{y + 39}" font-size="16" fill="#222" '
                 f'text-anchor="end">{nm}</text>')
        for j, (nm2, _m2) in enumerate(ings):
            x = label_w + j * cell
            if i == j:
                L.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="#e3e0d8"/>')
                L.append(f'<text x="{x + cell // 2}" y="{y + 39}" font-size="19" font-weight="bold" '
                         f'fill="#444" text-anchor="middle">{mols}</text>')
            else:
                v = pair.get((nm, nm2), pair.get((nm2, nm), 0))
                L.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{color(v, vmax)}"/>')
                L.append(f'<text x="{x + cell // 2}" y="{y + 39}" font-size="19" font-weight="bold" '
                         f'fill="#222" text-anchor="middle">{v}</text>')
    L.append(f'<text x="40" y="{height - 40}" font-size="15" fill="#555">D-mean {data["d_mean"]} '
             f'({data["d_band"]}) · D-weighted {data["d_weighted"]} · '
             f'top {data["d_top"][0]}∩{data["d_top"][1]}={data["d_top"][2]} · '
             f'N-index {data["n_index"]} · both-high: {data["both_high"]}</text>')
    L.append('</svg>')
    Path(out_path).write_text("\n".join(L))
    print(f"SVG saved: {out_path} ({width}x{height})")


if __name__ == "__main__":
    main()
