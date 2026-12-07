# Mystery Pairing Challenge — Week 1: Cocoa × Potato

**Date:** 2026-12-06
**Status:** open — awaiting Eugene's verdict (keep / kill)

## The pair

| | Cocoa | Potato |
|---|---|---|
| FlavorDB category | Seed | Vegetable Tuber |
| Molecules | 294 | 254 |
| **Shared molecules** | **157** | |
| Jaccard similarity | 0.402 | |
| Rank for Cocoa | #4 of 939 | |
| Rank for Potato | #3 of 939 | |
| Top-quartile cutoff | rank ≤ 234 | |

Both sides are top-5 pairings for each other — far above the top-quartile bar.
Neither entity is thin, neither is in the degenerate 93-molecule core, and the
overlap is not a subset (shared/min = 0.618). Not in the gold set, not
previously curated — a fresh pick.

## Why the graph thinks it works

42 of the 157 shared molecules carry roast / cocoa / potato / earthy / nutty
flavor notes. The overlap is dominated by **pyrazines** — the roasted,
nutty, earthy family:

- **2,3,5-Trimethylpyrazine** — "roasted, potato, cocoa, nutty, earthy"
- **2,3,5,6-Tetramethylpyrazine** — "chocolate, cocoa, coffee, nutty"
- **2,3-Dimethylpyrazine** — "butter, caramel, cocoa, peanut, nutty"
- **2-Ethyl-3,5-Dimethylpyrazine** — "roast, potato, coffee"
- **3-(Methylthio)propionaldehyde** — "potato, cooked potato, earthy"
- **2,3-Butanedione** — "butter, caramel, creamy, sweet"
- **Vanillin** — "vanilla, chocolate, sweet, creamy"

In plain language: cocoa and potato share the same brown, roasted, earthy
flavor language. The graph is not claiming potato tastes like chocolate —
it is claiming they rhyme at the molecule level, and that rhyme is why
potato belongs in a chocolate cake.

## The dish: chocolate potato cake (A/B test)

Bake one standard one-bowl chocolate cake, split the batter in two:

- **Batch A (test):** fold in ~200 g plain mashed potato (boiled, no butter/salt).
- **Batch B (control):** same recipe, no potato.

Taste blind, same day. Questions to answer:

1. Which tastes more chocolatey?
2. Which is moister / richer?
3. Would you serve the potato version to someone without telling them?

## What the verdict means for the graph

- **Keep** → the 157-count signal is real. The pair gets a `keep` in the
  curation layer (endorsement, breaks ties in future recommendations) and
  becomes a gold-set candidate.
- **Kill** → count-only ranking missed something (e.g. the overlap is mostly
  generic roast notes, or texture/moisture confounds the taste). The pair is
  excluded from future recommendation lists and logged as a negative eval
  case — the graph must not surface it again in top-N.

Either verdict is useful. A kill is data, not failure.

## Honest flags

- Counts only — FlavorDB has no OAV / concentration data, so this is shared
  molecule *count*, not perceived intensity.
- The overlap leans on roast-family molecules that are common across many
  cooked foods; the A/B test is what separates "real rhyme" from "generic
  roast noise."
- Potato must be plain mashed (no butter/salt) or the test is confounded.

## How the pick was made

`system/scripts/mystery_pairing.py --week 1` (deterministic, re-runnable).
Rules: shared ≥ 60, both entities ≥ 60 molecules, cross-category, degenerate
core excluded, near-subsets excluded, hubs (Tea, Apple) excluded, known
classics denylisted, highest shared wins. Full pick JSON:
`mystery-pairing/week-01-pick.json`.

## Runners-up (future weeks)

1. Cocoa × Soybean — 156
2. Grape × Tomato — 152
3. Orange × Ginger — 151
4. Soybean × Potato — 150
5. Cocoa × Tomato — 149 (mole — the obvious week for it)
