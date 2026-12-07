# Mystery Pairing Challenge

One surprising-but-real pairing per week, picked by the graph. Eugene cooks
it, tastes it, verdicts **keep** or **kill**. The weird ones are the content —
and every verdict is training signal for the graph.

## How it works

1. **Pick** — `system/scripts/mystery_pairing.py --week N` computes the pick
   deterministically from the local FlavorDB graph. Rules (in the script):
   shared ≥ 60, both entities ≥ 60 molecules, cross-category, degenerate
   93-molecule core excluded, near-subsets excluded, hubs (Tea, Apple)
   excluded, known classics denylisted, highest shared count wins.
   The pick must be surprising to a normal cook, not an obvious classic,
   and cookable in one simple dish.
2. **Cook** — one simple dish, ideally an A/B against a control (same dish
   without the surprise ingredient). Blind taste where possible.
3. **Verdict** — Eugene's call, recorded in `mystery-pairing-log.jsonl`:
   - `keep` → curation endorsement; pair becomes a gold-set candidate.
   - `kill` → pair excluded from future recommendations; logged as a
     negative eval case. A kill is data, not failure.
4. **Next week** — re-run the script with the next week number. Picked and
   killed pairs are excluded from future picks (the script reads the log —
   see note below).

## Files

- `challenge-week-NN-<pair>-YYYY-MM-DD.md` — the challenge card: numbers,
  why the graph thinks it works, the dish, what the verdict means.
- `week-NN-pick.json` — machine-readable pick (counts, ranks, runners-up).
- `mystery-pairing-log.jsonl` — one JSON object per week: pair, numbers,
  dish, status, verdict, notes. This is the recurring record.
- `system/scripts/mystery_pairing.py` — the deterministic picker.

## Standing rules

- Counts only — no invented intensity (FlavorDB has no OAV data).
- Thin entities flagged, never hidden.
- No hallucinated pairings: every number is computed from the graph.
- Verdicts are Eugene's explicit calls only — nothing else is recorded.

## Scoreboard

| Week | Pair | Shared | Verdict |
|---|---|---|---|
| 1 | Cocoa × Potato | 157 | open |
