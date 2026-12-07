# Flavor cards

Shareable visual cards — one per breakdown. Post-ready (1080×1350, 4:5),
screen-first, in the system's chart style (cream `#fdfcf8`, green `#4a7a5b`,
amber `#c98a2d`).

Each card shows: dish name + creator credit, top 3 pairs with shared-molecule
counts, deliciousness + nutrition scores where two-way scoring ran them, a
one-line "why it's delicious", an optional lever (a swap or add that moves a
score), and a gaps note. Phase 2 breakdowns (Doritos, Heinz, soy sauce) are
pairwise-only and say so on the card — no D/N scores invented for them.

## Cards

| Card | D | N | Both-high |
|---|---|---|---|
| Maangchi Bulgogi Stew | 69.5 (strong) | 53.4 | No |
| Kylie High-Fiber Rice | 110.4 (exceptional) | 65.4 | **Yes** |
| HBH Sun-Dried Tomato Chicken & Orzo | 70.5 (strong) | 51.5 | No |
| Doritos Nacho Cheese | — (pairwise only) | — | — |
| Heinz Tomato Ketchup | — (pairwise only) | — | — |
| Soy Sauce (Kikkoman) | — (pairwise only) | — | — |

## Files

- `*.svg` — the card source, editable, same layout as the PNGs.
- `*.png` — rendered 1080×1350 PNGs. **Not in this repo**: the GitHub
  connector's snapshot push accepts UTF-8 files only, so PNGs stay local.
  Regenerate with one command (see below); they render identically to the SVGs.
- `cards.json` — manifest: slug, title, source output file, PNG/SVG names.
- `../../scripts/render_flavor_cards.py` — the generator. All numbers are
  hard-coded from verified output files (see `source` per card in `cards.json`
  and the docstring); nothing is re-computed or re-rounded at render time.

## Regenerate

```bash
python3 system/scripts/render_flavor_cards.py
# writes PNG + SVG for all cards to system/output/cards/
```

To add a card: add one entry to `CARDS` in the generator (numbers copied from
the verified breakdown JSON/MD — never typed from memory), re-run, eyeball the
PNG, push the SVG + script.

## Honesty rules (same as the charts)

Counts only — FlavorDB has no OAV data, so no card implies odor intensity.
Gaps are printed on the card, never hidden. Thin entities are flagged in the
source breakdowns. Nothing here is posted anywhere automatically; cards are
for Eugene's review until he says otherwise.
