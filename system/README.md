# Flavor Pairing System — Phase 1

Deterministic flavor-pairing engine over a local FlavorDB snapshot. Built 2026-12-04 per
`../flavor-system-scope-and-plan-2026-12-04.md`. Stdlib-only Python, managed with `uv`
(no pip, no PyPI dependencies).

## Data provenance & licenses
- Source: FlavorDB (IIIT-Delhi), `https://cosylab.iiitd.edu.in/flavordb/entities_json?id=N`,
  fetched read-only 2026-12-04. Raw responses cached in `data/raw/{id}.json`.
- License: **CC BY-NC-SA 3.0 — research use with attribution.** Not for commercial use
  without separate permission (Eugene's research-first call, 2026-12-02).
- Note: FlavorDB rate-limits aggressively (403s on concurrent bursts). Ingestion runs
  2 threads with delays + backoff and is fully resumable from the raw cache.

## Run it
```bash
export PATH="$HOME/.local/bin:$PATH"
cd ~/workspace/flavor-research/system

uv run flavor-system ingest                    # fetch all entities + build data/flavordb.sqlite
uv run flavor-system regression                # Parmesan baseline gate (must PASS)
uv run flavor-system gold                      # gold-set eval: 49 pairings vs baseline (must PASS)
uv run flavor-system layer report              # layer clustering pilot (cuisine/context/technique)
uv run flavor-system layer log                 # log layer findings to closure queue
uv run flavor-system ask top Garlic --cell Korean:"home cooking":fermentation
uv run flavor-system ask bridge --cell-a "Korean:home cooking" --cell-b "Thai:street food"
uv run flavor-system ask missing "fish sauce" "palm sugar" "eggs"
uv run flavor-system info vanilla              # molecule count + top pairings with ranks
uv run flavor-system pair "Parmesan Cheese" Pear
uv run flavor-system pair apple cinnamon basil # 3-way intersection + shared molecule list
uv run flavor-system chart lemon               # SVG -> output/lemon.svg
uv run flavor-system recipe "tomato,basil,garlic,olive oil"   # reverse-engineer mode
uv run flavor-system profile apple             # full profile md + chart svg -> output/profiles/
```

## Determinism rules (enforced in code)
- Every number is a DB lookup or set intersection. Same inputs -> same outputs.
- Ingredient resolution is exact-match only for computation (id / name / alias / synonym).
  Fuzzy candidates are **flagged, never used**; unmapped ingredients are reported as gaps.
- FlavorDB has no OAV (odor-activity) data. Charts encode counts only and say so on-chart.
  Nothing estimated is presented as measured.

## Supplemental layer (v1, 2026-12-06)

Versioned, source-tagged entities beyond FlavorDB-native. Sources:
`data/supplemental/*.json` (one per entity + `substitutions.json`); built DB:
`data/supplemental.sqlite` (rebuildable, deletable). Build with
`uv run flavor-system supplement` — it enforces 100% source-tagging and runs
the native-only regression gate (a gate failure rejects the build).
Entities 10001+: Pandan, MSG, HFCS, Vegetable Oil (blend), Corn Syrup.
Tagging: `sourced` / `substituted` / `derived` / `composition` — see
`../graph-gap-closure-plan-2026-12-06.md`. Deleting `supplemental.sqlite`
restores the exact Phase 1 graph (rollback tested). Recipe mode logs
unmapped/thin/fuzzy findings to `data/closure-queue.jsonl` (chef-breakdown
feedback loop). Intensity (OAV / relative sweetness) coverage v1: 88.2% of
evidence molecules.

## Regression gate (Parmesan baseline, verified 2026-12-03)
Expected: Parmesan 165 molecules; ∩Pear 37; ∩Hazelnut 19 (nested in the 37); ∩Vanilla 53.
**Result 2026-12-04: PASS** — all four numbers reproduced exactly from the local DB
(165 / 37 / 19 / 53, hazelnut overlap nested in pear overlap).

DB snapshot 2026-12-04: 935 entities, 1,788 molecules, 60,208 entity–molecule links
(65 IDs in 1–1000 return 404 on FlavorDB — gaps in their ID space).

## Entity resolution notes
- Exact NAME match wins over alias (fix 2026-12-04: "lemon" -> Lemon, entity 240,
  Fruit Citrus, 193 molecules — not Lemon Peel Oil 114, which shares the alias "lemon").

## Phase 1 dogfood set (Eugene, 2026-12-04)
Standalones: apple, cinnamon, tomato, basil, lemon.
Test pairings: apple+cinnamon, tomato+basil.
Phase 2 breakdowns (engine support only, outputs after his confirm): Doritos, Heinz ketchup, soy sauce.
