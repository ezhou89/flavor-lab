"""Shareable flavor cards — one visual card per breakdown.

Style matches the flavor system's chart.py: cream background #fdfcf8,
dark text #1a1a1a, amber #c98a2d, green #4a7a5b, DejaVu Sans.
Renders PNG (1080x1350, 4:5, post-ready) and a matching SVG.

ALL numbers come from verified output files — see SOURCES in each card dict.
No numbers are invented, re-rounded, or estimated here. D/N scores exist
only where the two-way scoring pilot ran them; Phase 2 breakdowns are
pairwise-only and say so on the card.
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
        "slug": "maangchi-bulgogi-jeongol",
        "title": "Bulgogi Stew",
        "subtitle": "Bulgogi-jeongol",
        "credit": "Maangchi (Emily Kim) · maangchi.com",
        "source": "system/output/breakdowns/maangchi-bulgogi-jeongol-2026-12-06.json",
        "pairs": [("Black pepper", "Carrot", 135),
                  ("Napa cabbage", "Carrot", 118),
                  ("Sesame oil", "Mushroom", 112)],
        "d": (69.5, "strong"), "n": 53.4, "both_high": False,
        "serving": "422 kcal · 29.2 g protein · 4.8 g fiber per serving",
        "why": "The flavor lives in the vegetable\u2013seasoning web \u2014 the top 15 pairs are all vegetables and seasonings, not beef.",
        "lever": None,
        "gaps": "Gaps: fish sauce + egg unmapped. Note: top pairs share one 93-molecule core, so D reads high.",
    },
    {
        "slug": "kylie-high-fiber-rice",
        "title": "High-Fiber Rice",
        "subtitle": "Quinoa, black beans & corn",
        "credit": "Kylie Sakaida (Nutrition by Kylie)",
        "source": "system/output/two-way-scoring-pilot-2026-12-06.json",
        "pairs": [("White rice", "Black beans", 132),
                  ("White rice", "Corn", 132),
                  ("Cilantro", "Lime juice", 130)],
        "d": (110.4, "exceptional"), "n": 65.4, "both_high": True,
        "serving": "291 kcal · 8.7 g protein · 4.4 g fiber per serving",
        "why": "Rice, beans and corn share a huge molecule web \u2014 and it scores high on nutrition too. First both-high recipe.",
        "lever": "Try this: +10 g ginger lifts D 110.4 \u2192 114.0 at ~0 kcal.",
        "gaps": "No gaps \u2014 every ingredient mapped (water is a carrier).",
    },
    {
        "slug": "hbh-sun-dried-tomato-chicken-orzo",
        "title": "Creamy Sun-Dried Tomato Chicken & Orzo",
        "subtitle": "One-skillet",
        "credit": "Half Baked Harvest (Tieghan Gerard)",
        "source": "system/output/two-way-scoring-pilot-2026-12-06.json",
        "pairs": [("Oregano", "Black pepper", 149),
                  ("Black pepper", "Lemon juice", 142),
                  ("Paprika", "Sun-dried tomatoes", 138)],
        "d": (70.5, "strong"), "n": 51.5, "both_high": False,
        "serving": "452 kcal · 24.2 g protein · 2.3 g fiber per serving",
        "why": "The seasonings carry it \u2014 oregano, paprika and black pepper run the web; chicken \u2229 orzo is only 14.",
        "lever": "Swap: cream \u2192 whole milk \u2014 sat fat 54.8 g \u2192 4.4 g, flavor preserved.",
        "gaps": "Gaps: olive oil unmapped; cream, salt, red pepper flakes thin.",
    },
    {
        "slug": "doritos-nacho-cheese",
        "title": "Doritos Nacho Cheese",
        "subtitle": "US label breakdown",
        "credit": "Published US ingredient list",
        "source": "system/output/breakdowns/doritos.md",
        "pairs": [("Corn", "Tomato", 130),
                  ("Onion", "Garlic", 120),
                  ("Tomato", "Onion", 118)],
        "d": None, "n": None, "both_high": False,
        "serving": None,
        "why": "The savory allium\u2013tomato web does more work than the headline cheese \u2014 corn \u2229 cheddar is only 49.",
        "lever": None,
        "gaps": "Gaps: oils, maltodextrin, MSG, spices, colors, flavors unmapped.",
    },
    {
        "slug": "heinz-ketchup",
        "title": "Heinz Tomato Ketchup",
        "subtitle": "US label breakdown",
        "credit": "Published US ingredient list",
        "source": "system/output/breakdowns/heinz-ketchup.md",
        "pairs": [("Tomato", "Onion", 118),
                  ("Tomato", "Vinegar", 35),
                  ("Vinegar", "Onion", 21)],
        "d": None, "n": None, "both_high": False,
        "serving": None,
        "why": "Onion \u2014 not vinegar \u2014 is ketchup's strongest partner: 118 vs 35.",
        "lever": None,
        "gaps": "Gaps: HFCS, corn syrup, spice, natural flavoring unmapped.",
    },
    {
        "slug": "soy-sauce",
        "title": "Soy Sauce",
        "subtitle": "Kikkoman retail label",
        "credit": "Published Kikkoman US ingredient list",
        "source": "system/output/breakdowns/soy-sauce.md",
        "pairs": [("Soybean", "Wheat", 104),
                  ("Soybean", "Salt", 4),
                  ("Wheat", "Water", 4)],
        "d": None, "n": None, "both_high": False,
        "serving": None,
        "why": "One pair carries the whole sauce \u2014 soybean \u2229 wheat at 104; every other pair is 4.",
        "lever": None,
        "gaps": "No gaps \u2014 all four ingredients mapped (water + salt thin: 4 molecules each).",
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


def render_png(card, path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    y = 56
    d.text((M, y), "FLAVOR GRAPH  \u00b7  WHY IT'S DELICIOUS", font=font(25, True), fill=MUTED)
    y += 44
    if card["both_high"]:
        d.rounded_rectangle([M, y, M + 218, y + 44], radius=22, fill=GREEN)
        d.text((M + 20, y + 8), "\u2605  BOTH-HIGH", font=font(24, True), fill="white")
        y += 58
    for line in wrap(d, card["title"], font(56, True), W - 2 * M):
        d.text((M, y), line, font=font(56, True), fill=INK)
        y += 66
    d.text((M, y), card["subtitle"], font=font(30), fill=MID)
    y += 44
    d.text((M, y), card["credit"], font=font(25), fill=MUTED)
    y += 62
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 34
    # Top pairs
    d.text((M, y), "TOP PAIRS \u2014 SHARED MOLECULES", font=font(25, True), fill=INK)
    y += 44
    max_c = max(c for _, _, c in card["pairs"])
    bar_x0 = M
    bar_max = W - 2 * M - 110
    for a, b, c in card["pairs"]:
        d.text((M, y), f"{a} \u2229 {b}", font=font(29), fill=INK)
        y += 42
        bw = max(8, int(bar_max * c / max_c))
        d.rectangle([bar_x0, y, bar_x0 + bw, y + 26], fill=GREEN)
        d.text((bar_x0 + bw + 14, y - 2), str(c), font=font(30, True), fill=INK)
        y += 52
    y += 12
    # Scores
    if card["d"] is not None:
        box_w = (W - 2 * M - 24) // 2
        d.rounded_rectangle([M, y, M + box_w, y + 150], radius=16, fill=GREEN_SOFT)
        d.rounded_rectangle([M + box_w + 24, y, W - M, y + 150], radius=16, fill=AMBER_SOFT)
        d.text((M + 28, y + 18), "DELICIOUSNESS", font=font(22, True), fill=MUTED)
        d.text((M + 28, y + 52), f"{card['d'][0]}", font=font(64, True), fill=INK)
        d.text((M + 28, y + 118), card["d"][1], font=font(24), fill=MID)
        d.text((M + box_w + 52, y + 18), "NUTRITION", font=font(22, True), fill=MUTED)
        d.text((M + box_w + 52, y + 52), f"{card['n']}", font=font(64, True), fill=INK)
        d.text((M + box_w + 52, y + 118), "per serving", font=font(24), fill=MID)
        y += 150
        if card["serving"]:
            y += 18
            d.text((M, y), card["serving"], font=font(24), fill=MUTED)
            y += 40
    else:
        d.rounded_rectangle([M, y, W - M, y + 84], radius=16, fill=GREEN_SOFT)
        d.text((M + 28, y + 26), "PAIRWISE BREAKDOWN \u2014 counts only, no D/N scores",
               font=font(26, True), fill=GREEN)
        y += 84
    y += 30
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 30
    d.text((M, y), "WHY IT'S DELICIOUS", font=font(25, True), fill=INK)
    y += 42
    for line in wrap(d, card["why"], font(29), W - 2 * M):
        d.text((M, y), line, font=font(29), fill=INK)
        y += 40
    if card["lever"]:
        y += 14
        for line in wrap(d, card["lever"], font(28, True), W - 2 * M):
            d.text((M, y), line, font=font(28, True), fill=AMBER)
            y += 38
    y += 26
    for line in wrap(d, card["gaps"], font(24), W - 2 * M):
        d.text((M, y), line, font=font(24), fill=MUTED)
        y += 32
    # Footer
    d.text((M, H - 78), "Counts only \u2014 FlavorDB has no OAV data. Deterministic DB lookups + set intersections.",
           font=font(20), fill=MUTED)
    d.text((M, H - 50), "Source: FlavorDB (CC BY-NC-SA 3.0, research use) + USDA FoodData Central.",
           font=font(20), fill=MUTED)
    img.save(path)
    return path


def render_svg(card, path):
    # Same layout, same strings — SVG source for editing/reuse.
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
             f'viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Helvetica, Arial, sans-serif">',
             f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    y = 82
    parts.append(f'<text x="{M}" y="{y}" font-size="25" font-weight="bold" fill="{MUTED}">'
                 f'FLAVOR GRAPH  \u00b7  WHY IT\u2019S DELICIOUS</text>')
    y += 44
    if card["both_high"]:
        parts.append(f'<rect x="{M}" y="{y}" width="218" height="44" rx="22" fill="{GREEN}"/>')
        parts.append(f'<text x="{M + 20}" y="{y + 30}" font-size="24" font-weight="bold" fill="white">'
                     f'\u2605  BOTH-HIGH</text>')
        y += 58
    # Title (single-line wrap approximated by PIL run — reuse same wrap via a dummy draw)
    from PIL import Image as _I, ImageDraw as _D
    _d = _D.Draw(_I.new("RGB", (10, 10)))
    for line in wrap(_d, card["title"], font(56, True), W - 2 * M):
        parts.append(f'<text x="{M}" y="{y + 52}" font-size="56" font-weight="bold" fill="{INK}">'
                     f'{sax.escape(line)}</text>')
        y += 66
    parts.append(f'<text x="{M}" y="{y + 30}" font-size="30" fill="{MID}">{sax.escape(card["subtitle"])}</text>')
    y += 44
    parts.append(f'<text x="{M}" y="{y + 25}" font-size="25" fill="{MUTED}">{sax.escape(card["credit"])}</text>')
    y += 62
    parts.append(f'<line x1="{M}" y1="{y}" x2="{W - M}" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    y += 34
    parts.append(f'<text x="{M}" y="{y + 25}" font-size="25" font-weight="bold" fill="{INK}">'
                 f'TOP PAIRS \u2014 SHARED MOLECULES</text>')
    y += 44
    max_c = max(c for _, _, c in card["pairs"])
    bar_max = W - 2 * M - 110
    for a, b, c in card["pairs"]:
        parts.append(f'<text x="{M}" y="{y + 28}" font-size="29" fill="{INK}">'
                     f'{sax.escape(a)} \u2229 {sax.escape(b)}</text>')
        y += 42
        bw = max(8, int(bar_max * c / max_c))
        parts.append(f'<rect x="{M}" y="{y}" width="{bw}" height="26" fill="{GREEN}"/>')
        parts.append(f'<text x="{M + bw + 14}" y="{y + 26}" font-size="30" font-weight="bold" fill="{INK}">{c}</text>')
        y += 52
    y += 12
    if card["d"] is not None:
        box_w = (W - 2 * M - 24) // 2
        parts.append(f'<rect x="{M}" y="{y}" width="{box_w}" height="150" rx="16" fill="{GREEN_SOFT}"/>')
        parts.append(f'<rect x="{M + box_w + 24}" y="{y}" width="{box_w}" height="150" rx="16" fill="{AMBER_SOFT}"/>')
        parts.append(f'<text x="{M + 28}" y="{y + 40}" font-size="22" font-weight="bold" fill="{MUTED}">DELICIOUSNESS</text>')
        parts.append(f'<text x="{M + 28}" y="{y + 108}" font-size="64" font-weight="bold" fill="{INK}">{card["d"][0]}</text>')
        parts.append(f'<text x="{M + 28}" y="{y + 136}" font-size="24" fill="{MID}">{card["d"][1]}</text>')
        parts.append(f'<text x="{M + box_w + 52}" y="{y + 40}" font-size="22" font-weight="bold" fill="{MUTED}">NUTRITION</text>')
        parts.append(f'<text x="{M + box_w + 52}" y="{y + 108}" font-size="64" font-weight="bold" fill="{INK}">{card["n"]}</text>')
        parts.append(f'<text x="{M + box_w + 52}" y="{y + 136}" font-size="24" fill="{MID}">per serving</text>')
        y += 150
        if card["serving"]:
            y += 18
            parts.append(f'<text x="{M}" y="{y + 24}" font-size="24" fill="{MUTED}">{sax.escape(card["serving"])}</text>')
            y += 40
    else:
        parts.append(f'<rect x="{M}" y="{y}" width="{W - 2 * M}" height="84" rx="16" fill="{GREEN_SOFT}"/>')
        parts.append(f'<text x="{M + 28}" y="{y + 52}" font-size="26" font-weight="bold" fill="{GREEN}">'
                     f'PAIRWISE BREAKDOWN \u2014 counts only, no D/N scores</text>')
        y += 84
    y += 30
    parts.append(f'<line x1="{M}" y1="{y}" x2="{W - M}" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    y += 30
    parts.append(f'<text x="{M}" y="{y + 25}" font-size="25" font-weight="bold" fill="{INK}">WHY IT\u2019S DELICIOUS</text>')
    y += 42
    for line in wrap(_d, card["why"], font(29), W - 2 * M):
        parts.append(f'<text x="{M}" y="{y + 28}" font-size="29" fill="{INK}">{sax.escape(line)}</text>')
        y += 40
    if card["lever"]:
        y += 14
        for line in wrap(_d, card["lever"], font(28, True), W - 2 * M):
            parts.append(f'<text x="{M}" y="{y + 28}" font-size="28" font-weight="bold" fill="{AMBER}">{sax.escape(line)}</text>')
            y += 38
    y += 26
    for line in wrap(_d, card["gaps"], font(24), W - 2 * M):
        parts.append(f'<text x="{M}" y="{y + 24}" font-size="24" fill="{MUTED}">{sax.escape(line)}</text>')
        y += 32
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
                         "source": card["source"], "png": os.path.basename(png),
                         "svg": os.path.basename(svg)})
        print("made", card["slug"])
    with open(os.path.join(outdir, "cards.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"{len(CARDS)} cards in {outdir}")


if __name__ == "__main__":
    main()
