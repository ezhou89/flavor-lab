# Flavor cards

Shareable visual cards — one per breakdown. Post-ready (1080×1350, 4:5),
screen-first, in the system's chart style (cream `#fdfcf8`, green `#4a7a5b`,
amber `#c98a2d`).

**One thesis per card** (2026-12-06, Eugene's call): each card leads with a
single payoff for the reader — the one pairing to try and why it works in
one line. Everything else either supports the thesis or was cut. Each card
shows: dish name + creator credit, the thesis in large type, one supporting
line, a single hero pair with its shared-molecule count, and at most one
action line (a lever: a swap or add that moves a score). Scores appear only
when they ARE the thesis — Kylie's both-high D/N. Gaps and honesty notes
survive as small print at the foot of the card, never hidden, never the
headline. Phase 2 breakdowns (Doritos, Heinz, soy sauce) are pairwise-only
and say so in the footnote — no D/N scores invented for them.

## Cards

| Card | Thesis | Key number |
|---|---|---|
| Kylie High-Fiber Rice | The first recipe that's both delicious AND nutritious | D 110.4 · N 65.4; +10 g ginger → D 114.0 |
| Maangchi Bulgogi Stew | The vegetables make the stew — not the beef | Black pepper ∩ carrot 135 |
| HBH Sun-Dried Tomato Chicken & Orzo | The cream adds fat, not flavor | Cream → whole milk: sat fat 54.8 g → 4.4 g |
| Doritos Nacho Cheese | It's not the cheese — the allium–tomato web makes Doritos taste like Doritos | Corn ∩ tomato 130; corn ∩ cheddar only 49 |
| Heinz Tomato Ketchup | Onion — not vinegar — is ketchup's real partner | Tomato ∩ onion 118 vs tomato ∩ vinegar 35 |
| Soy Sauce (Kikkoman) | One pair carries the whole sauce | Soybean ∩ wheat 104; every other pair 4 |

## Files

- `*.svg` — the card source, editable, same layout as the PNGs.
- `*.png` — rendered 1080×1350 PNGs. **Not in this repo**: the GitHub
  connector's snapshot push accepts UTF-8 files only, so PNGs stay local.
  Regenerate with one command (see below); they render identically to the SVGs.
- `cards.json` — manifest: slug, title, thesis, source output file, PNG/SVG names.
- `../../scripts/render_flavor_cards.py` — the generator. All numbers are
  hard-coded from verified output files (see `source` per card in `cards.json`
  and the docstring); nothing is re-computed or re-rounded at render time.
  The PNG and SVG renderers share one layout function, so the two formats
  match by construction; the body (thesis through lever) is vertically
  centered between the divider and the footnote.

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
