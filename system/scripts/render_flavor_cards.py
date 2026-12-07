"""Shareable flavor cards — one visual card per breakdown.

Style matches the flavor system's chart.py: cream background #fdfcf8,
dark text #1a1a1a, amber #c98a2d, green #4a7a5b, DejaVu Sans.
Renders PNG (1080x1350, 4:5, post-ready) and a matching SVG.

THE RULE (2026-12-06, Eugene's critique): ONE thesis per card. Lead with
the payoff for the reader. Everything else either supports the thesis or
gets cut. Each card carries exactly one hero pair, one support line, and
at most one action line (lever). Scores appear only when they ARE the
thesis (Kylie: both-high). Gaps/honesty notes survive as a small footnote —
never hidden, never the headline.

ALL numbers come from verified output files — see SOURCES in each card dict.
No numbers are invented, re-rounded, or estimated here. D/N scores exist
only where the two-way scoring pilot ran them; Phase 2 breakdowns are
pairwise-only and say so in the footnote.
"""
import json
import os
import xml.sax.saxutils as sax

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
M = 64  # margin
BG = "#fdfcf8"
INK = "#1a1a1a"
MUTED = "#777777"
MID = "#555555"
AMBER = "#c98a2d"
GREEN = "#4a7a5b"
GREEN_SOFT = "#eef3ee"
AMBER_SOFT = "#faf3e3"
LINE = "#d8d2c4"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CARDS = [
    {
        "slug": "kylie-high-fiber-rice",
        "title": "High-Fiber Rice",
        "subtitle": "Quinoa, black beans & corn",
        "credit": "Kylie Sakaida (Nutrition by Kylie)",
        "source": "system/output/two-way-scoring-pilot-2026-12-06.json",
        "thesis": "The first recipe that's both delicious AND nutritious.",
        "support": "Rice, beans and corn link into one big molecule web — and the nutrition holds up too.",
        "hero": ("White rice", "Black beans", 132),
        "extra": None,
        "lever": "Try this: +10 g ginger lifts D 110.4 \u2192 114.0 at ~0 kcal.",
        "scores": (110.4, "exceptional", 65.4),
        "both_high": True,
        "footnote": "No gaps \u2014 every ingredient mapped (water is a carrier).",
    },
    {
        "slug": "maangchi-bulgogi-jeongol",
        "title": "Bulgogi Stew",
        "subtitle": "Bulgogi-jeongol",
        "credit": "Maangchi (Emily Kim) · maangchi.com",
        "source": "system/output/breakdowns/maangchi-bulgogi-jeongol-2026-12-06.json",
        "thesis": "The vegetables make the stew \u2014 not the beef.",
        "support": "The top 15 pairs are all vegetables and seasonings, not beef.",
        "hero": ("Black pepper", "Carrot", 135),
        "extra": None,
        "lever": None,
        "scores": None,
        "both_high": False,
        "footnote": "Honesty: fish sauce + egg unmapped. Top pairs share one 93-molecule core, so D reads high.",
    },
    {
        "slug": "hbh-sun-dried-tomato-chicken-orzo",
        "title": "Creamy Sun-Dried Tomato Chicken & Orzo",
        "subtitle": "One-skillet",
        "credit": "Half Baked Harvest (Tieghan Gerard)",
        "source": "system/output/two-way-scoring-pilot-2026-12-06.json",
        "thesis": "The cream adds fat, not flavor.",
        "support": "Cream shares just 4.2 molecules on average. The seasonings run the web \u2014 oregano \u2229 black pepper share 149.",
        "hero": ("Oregano", "Black pepper", 149),
        "extra": None,
        "lever": "Swap cream \u2192 whole milk: sat fat 54.8 g \u2192 4.4 g, flavor preserved.",
        "scores": None,
        "both_high": False,
        "footnote": "Gaps: olive oil unmapped; cream, salt, red pepper flakes thin.",
    },
    {
        "slug": "doritos-nacho-cheese",
        "title": "Doritos Nacho Cheese",
        "subtitle": "US label breakdown",
        "credit": "Published US ingredient list",
        "source": "system/output/breakdowns/doritos.md",
        "thesis": "It's not the cheese. The allium\u2013tomato web makes Doritos taste like Doritos.",
        "support": "The savory web runs corn, tomato, onion and garlic \u2014 not cheese.",
        "hero": ("Corn", "Tomato", 130),
        "extra": "Onion \u2229 garlic share 120. Corn \u2229 cheddar is only 49.",
        "lever": None,
        "scores": None,
        "both_high": False,
        "footnote": "Pairwise breakdown \u2014 counts only, no D/N scores. Gaps: oils, maltodextrin, MSG, spices, colors, flavors unmapped.",
    },
    {
        "slug": "heinz-ketchup",
        "title": "Heinz Tomato Ketchup",
        "subtitle": "US label breakdown",
        "credit": "Published US ingredient list",
        "source": "system/output/breakdowns/heinz-ketchup.md",
        "thesis": "Onion \u2014 not vinegar \u2014 is ketchup's real partner.",
        "support": "Tomato \u2229 onion share 118 molecules. Tomato \u2229 vinegar share just 35.",
        "hero": ("Tomato", "Onion", 118),
        "extra": None,
        "lever": None,
        "scores": None,
        "both_high": False,
        "footnote": "Pairwise breakdown \u2014 counts only, no D/N scores. Gaps: HFCS, corn syrup, spice, natural flavoring unmapped.",
    },
    {
        "slug": "soy-sauce",
        "title": "Soy Sauce",
        "subtitle": "Kikkoman retail label",
        "credit": "Published Kikkoman US ingredient list",
        "source": "system/output/breakdowns/soy-sauce.md",
        "thesis": "One pair carries the whole sauce.",
        "support": "Soybean \u2229 wheat share 104 molecules. Every other pair shares just 4.",
        "hero": ("Soybean", "Wheat", 104),
        "extra": None,
        "lever": None,
        "scores": None,
        "both_high": False,
        "footnote": "Pairwise breakdown \u2014 counts only, no D/N scores. All four ingredients mapped (water + salt thin: 4 molecules each).",
    },
]


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def layout(card):
    """One shared layout: returns drawing ops so PNG and SVG match exactly.

    Op tuples, all y values are TOP of the text/box (PIL anchor "la"):
      ("text", x, top, size, bold, fill, string)
      ("rect", x, y, w, h, fill, radius)
      ("line", x1, y1, x2, y2, fill, width)
    SVG converts top -> baseline with baseline = top + 0.93 * size.

    The body (thesis + support + scores + hero pair + lever) is vertically
    centered in the space between the divider and the footnote, so short
    cards read as airy, not unfinished. Type is large on purpose: one
    thesis, read at a glance.
    """
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    ops = []
    y = 56
    ops.append(("text", M, y, 25, True, MUTED, "FLAVOR GRAPH  \u00b7  WHY IT'S DELICIOUS"))
    y += 48
    if card["both_high"]:
        ops.append(("rect", M, y, 218, 44, GREEN, 22))
        ops.append(("text", M + 20, y + 8, 24, True, "white", "\u2605  BOTH-HIGH"))
        y += 62
    for line in wrap(d, card["title"], font(56, True), W - 2 * M):
        ops.append(("text", M, y, 56, True, INK, line))
        y += 66
    ops.append(("text", M, y, 30, False, MID, card["subtitle"]))
    y += 46
    ops.append(("text", M, y, 25, False, MUTED, card["credit"]))
    y += 64
    ops.append(("line", M, y, W - M, y, LINE, 2))
    divider_y = y

    # Body ops, built from y=0 then shifted to vertically center them.
    body = []
    y = 0
    body.append(("text", M, y, 26, True, AMBER, "THE POINT"))
    y += 46
    for line in wrap(d, card["thesis"], font(60, True), W - 2 * M):
        body.append(("text", M, y, 60, True, INK, line))
        y += 72
    y += 14
    for line in wrap(d, card["support"], font(32), W - 2 * M):
        body.append(("text", M, y, 32, False, INK, line))
        y += 44
    y += 34
    # Scores — only when they ARE the thesis (Kylie: both-high).
    if card["scores"]:
        dv, band, nv = card["scores"]
        box_w = (W - 2 * M - 24) // 2
        body.append(("rect", M, y, box_w, 140, GREEN_SOFT, 16))
        body.append(("rect", M + box_w + 24, y, box_w, 140, AMBER_SOFT, 16))
        body.append(("text", M + 28, y + 18, 22, True, MUTED, "DELICIOUSNESS"))
        body.append(("text", M + 28, y + 50, 56, True, INK, str(dv)))
        body.append(("text", M + 28, y + 108, 24, False, MID, band))
        body.append(("text", M + box_w + 52, y + 18, 22, True, MUTED, "NUTRITION"))
        body.append(("text", M + box_w + 52, y + 50, 56, True, INK, str(nv)))
        body.append(("text", M + box_w + 52, y + 108, 24, False, MID, "per serving"))
        y += 140 + 40
    # Hero pair — the single pairing to try.
    body.append(("text", M, y, 26, True, INK, "THE PAIR TO TRY"))
    y += 46
    a, b, c = card["hero"]
    body.append(("text", M, y, 36, False, INK, f"{a} \u2229 {b}"))
    y += 52
    bar_max = W - 2 * M - 130
    body.append(("rect", M, y, bar_max, 36, GREEN, 0))
    body.append(("text", M + bar_max + 16, y - 4, 46, True, INK, str(c)))
    y += 36 + 44
    if card["extra"]:
        for line in wrap(d, card["extra"], font(30), W - 2 * M):
            body.append(("text", M, y, 30, False, INK, line))
            y += 42
        y += 8
    if card["lever"]:
        for line in wrap(d, card["lever"], font(30, True), W - 2 * M):
            body.append(("text", M, y, 30, True, AMBER, line))
            y += 42
        y += 8
    body_h = y

    region_top = divider_y + 44
    region_bottom = H - 78 - 76  # footnote zone starts below this
    shift = region_top + max(0, (region_bottom - region_top - body_h) // 2)
    for op in body:
        if op[0] == "text":
            ops.append(("text", op[1], op[2] + shift, op[3], op[4], op[5], op[6]))
        elif op[0] == "rect":
            ops.append(("rect", op[1], op[2] + shift, op[3], op[4], op[5], op[6]))
        elif op[0] == "line":
            ops.append(("line", op[1], op[2] + shift, op[3], op[4] + shift, op[5], op[6]))
    content_end = shift + body_h
    # Footnote — gaps/honesty, demoted to small print above the footer.
    y = max(content_end + 36, H - 78 - 66)
    for line in wrap(d, card["footnote"], font(22), W - 2 * M):
        ops.append(("text", M, y, 22, False, MUTED, line))
        y += 30
    return ops


def render_png(card, path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for op in layout(card):
        if op[0] == "text":
            _, x, top, size, bold, fill, s = op
            d.text((x, top), s, font=font(size, bold), fill=fill)
        elif op[0] == "rect":
            _, x, top, w, h, fill, r = op
            if r:
                d.rounded_rectangle([x, top, x + w, top + h], radius=r, fill=fill)
            else:
                d.rectangle([x, top, x + w, top + h], fill=fill)
        elif op[0] == "line":
            _, x1, y1, x2, y2, fill, width = op
            d.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    d.text((M, H - 78), "Counts only \u2014 FlavorDB has no OAV data. Deterministic DB lookups + set intersections.",
           font=font(20), fill=MUTED)
    d.text((M, H - 50), "Source: FlavorDB (CC BY-NC-SA 3.0, research use) + USDA FoodData Central.",
           font=font(20), fill=MUTED)
    img.save(path)
    return path


def render_svg(card, path):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Helvetica, Arial, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    for op in layout(card):
        if op[0] == "text":
            _, x, top, size, bold, fill, s = op
            base = top + round(0.93 * size)
            w = ' font-weight="bold"' if bold else ""
            parts.append(f'<text x="{x}" y="{base}" font-size="{size}"{w} fill="{fill}">{sax.escape(s)}</text>')
        elif op[0] == "rect":
            _, x, top, w, h, fill, r = op
            rx = f' rx="{r}"' if r else ""
            parts.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}"{rx} fill="{fill}"/>')
        elif op[0] == "line":
            _, x1, y1, x2, y2, fill, width = op
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{fill}" stroke-width="{width}"/>')
    parts.append(f'<text x="{M}" y="{H - 58}" font-size="20" fill="{MUTED}">'
                 f'Counts only \u2014 FlavorDB has no OAV data. Deterministic DB lookups + set intersections.</text>')
    parts.append(f'<text x="{M}" y="{H - 30}" font-size="20" fill="{MUTED}">'
                 f'Source: FlavorDB (CC BY-NC-SA 3.0, research use) + USDA FoodData Central.</text>')
    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts))
    return path


def main():
    outdir = os.path.expanduser("~/workspace/flavor-research/system/output/cards")
    os.makedirs(outdir, exist_ok=True)
    manifest = []
    for card in CARDS:
        png = render_png(card, os.path.join(outdir, card["slug"] + ".png"))
        svg = render_svg(card, os.path.join(outdir, card["slug"] + ".svg"))
        manifest.append({"slug": card["slug"], "title": card["title"],
                         "thesis": card["thesis"],
                         "source": card["source"], "png": os.path.basename(png),
                         "svg": os.path.basename(svg)})
        print("made", card["slug"])
    with open(os.path.join(outdir, "cards.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"{len(CARDS)} cards in {outdir}")


if __name__ == "__main__":
    main()
