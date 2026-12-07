# Mystery Pairing Challenge — Week 1: Cocoa × Potato

**Date:** 2026-12-06
**Status:** open — awaiting Eugene's verdict (keep / kill)

## The thesis

**Does mashed potato make chocolate cake taste more chocolatey?**

Cocoa (294 molecules) × Potato (254) share **157 molecules** — and 42 of
them carry roast / cocoa / potato / earthy / nutty notes, dominated by
pyrazines. The standout: 2,3,5-trimethylpyrazine, described as "roasted,
potato, cocoa, nutty, earthy" — one molecule that literally names both
ingredients. The graph's bet is that cocoa and potato rhyme at the molecule
level, and that rhyme should show up in the mouth, not just in the count.

## The experiment: chocolate potato cake, A/B

Bake one standard one-bowl chocolate cake, split the batter in two:

- **Batch A (test):** fold in ~200 g plain mashed potato (boiled, no butter/salt).
- **Batch B (control):** same recipe, no potato.

Taste blind, same day. One question: **which tastes more chocolatey?**
(Moister / richer, and whether you'd serve the potato version without
telling anyone, are the follow-ups.)

## What the verdict proves

- **Keep** → the 157-count signal is real. The pair gets a `keep` in the
  curation layer (endorsement, breaks ties in future recommendations) and
  becomes a gold-set candidate.
- **Kill** → count-only ranking missed something — most likely the overlap
  is generic roast notes, or texture/moisture confounded the taste. The
  pair is excluded from future recommendations and logged as a negative
  eval case. A kill is data, not failure.

## One honest flag

Counts only — FlavorDB has no OAV / concentration data, so this is shared
molecule *count*, not perceived intensity. The A/B test is what separates
"real rhyme" from "generic roast noise." Potato must be plain mashed or the
test is confounded.

*Full numbers (ranks, Jaccard, runners-up): `week-01-pick.json`.*
