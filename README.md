# Flavor Lab

Deterministic flavor-pairing graph and recipe breakdown engine. Built December 2026
as a research-first project: every number is a database lookup or a set
intersection, every molecule is traced to a source, and unmapped ingredients are
flagged as gaps — never substituted silently.

**Building in public:** this repo is public by choice (December 2026) — the
work is developed in the open. The data is research-first under
non-commercial licenses (see Data provenance below); the MCP server code is
MIT. Nothing here is for commercial use without permission.

## MCP server — connect from any platform

`mcp-server/` exposes the graph over MCP (stdio): pairing, top pairings,
recipe breakdowns with two-way D/N scoring, gap list, and the Coffee Lab
matrix. See `mcp-server/README.md` for the tool list.

```bash
uvx --from "flavor-mcp @ git+https://github.com/ezhou89/flavor-lab#subdirectory=mcp-server" flavor-mcp
```

Configs for Claude Desktop, Claude Code, Cursor, and VS Code are in
`mcp-server/clients/`. ChatGPT has no native MCP — use the HTTP wrapper +
OpenAPI spec in `mcp-server/hosted/` and `mcp-server/openapi/` as a GPT
Action (see `mcp-server/clients/README.md`).

## What it is

- **Pairing engine** over a local FlavorDB snapshot (935 ingredients, 1,788
  molecules, 60,208 links): shared-molecule counts and ranks, e.g. Parmesan
  165 molecules; Parmesan∩Pear 37; ∩Hazelnut 19; ∩Vanilla 53.
- **Recipe breakdowns**: decompose a dish into its ingredients, score pairwise
  overlaps, and surface the strongest pairs (Doritos, Heinz ketchup, soy sauce,
  Hainan chicken — see `phase2-*`, `hainan-chicken-2026-12-06.md`).
- **Two-way scoring** (`two-way-scoring-pilot-2026-12-06.md`): every breakdown
  scores both deliciousness (D, molecule sharing) and nutrition (N, USDA
  FoodData Central SR Legacy). Recipes scoring high on both get a `both-high`
  flag. Chef recipes get a nutrition lens (swaps that preserve flavor);
  nutritionist recipes get a flavor lens (adds that lift flavor).
- **Layer clustering** (`layer-clustering-2026-12-06.md`): ingredients clustered
  by cuisine × context × technique, surfacing bridge ingredients, signature
  ingredients, and empty cells as gaps.
- **Chef-breakdown pipeline** (`chef-account-shortlist-*.md`,
  `nutritionist-lane-addition-2026-12-06.md`): monitored creator accounts
  (monitoring only — never followed from a personal account, credit + link
  back, no full recipe reproduction) whose recipes become breakdowns; every
  unmapped/thin ingredient feeds the gap-closure queue
  (`system/data/closure-queue.jsonl`).
- **Gap closure** (`graph-gap-closure-plan-2026-12-06.md`,
  `gap-closure-pandan-pilot-2026-12-06.md`): source-tagged supplemental
  entities from FooDB and published GC-MS papers (pandan pilot first).
  Supplemental entities are tagged `sourced` / `substituted` / `derived` /
  `composition`; substitution approval is waived but tagging is mandatory.
- **Recipe percentage model** (`recipe-percentage-pilot-2026-12-06.md`):
  percentage-weighted ingredient profiles — the same model as the Coffee Lab
  blend model — so ratios, not just presence, drive flavor voice; supports
  reverse-engineering existing recipes.
- **Evals**: gold set of ~50 known pairings re-run per change
  (`system/data/gold-set.json`, `uv run flavor-system gold`); Parmesan
  regression gate must PASS before any release.

## Scope & rules

Full scope: `flavor-system-scope-and-plan-2026-12-04.md`. Standing rules:
research-first (FlavorDB/FooDB/FlavorGraph/Ahn; non-commercial licenses fine
for research, permission later only if commercializing); dogfood-first
(breakdowns test the graph's validity and feed gaps back into the closure
queue); dual "Why is this delicious?" lens on every visual; no preference
tracking; classics first, weird later.

## Run it

```bash
cd system
uv run flavor-system ingest      # fetch FlavorDB entities + build data/flavordb.sqlite
uv run flavor-system regression  # Parmesan baseline gate (must PASS)
uv run flavor-system gold        # gold-set eval
uv run flavor-system pair "Parmesan Cheese" Pear
uv run flavor-system profile apple
uv run flavor-system ask top Garlic --cell Korean:"home cooking":fermentation
```

Stdlib-only Python, managed with `uv` (no pip, no PyPI dependencies).
See `system/README.md` for the full command list.

## Data provenance & licenses

- FlavorDB (IIIT-Delhi), CC BY-NC-SA 3.0 — research use with attribution.
- FlavorGraph code Apache 2.0; Ahn et al. data CC BY 4.0.
- USDA FoodData Central SR Legacy (2018-04) for nutrition scoring.

## What is NOT in this repo (regenerable)

- `system/data/raw/` — 935 FlavorDB entity JSONs (~79 MB). Rebuilt by
  `uv run flavor-system ingest` (resumable from cache; FlavorDB rate-limits,
  so ingestion uses delays + backoff).
- `system/data/flavordb.sqlite` and `system/data/supplemental.sqlite` —
  rebuilt by `ingest` / `uv run flavor-system supplement`.
- `system/data/usda_sr_legacy/food_nutrient.csv` (~35 MB) — re-download
  from USDA FoodData Central (SR Legacy 2018-04) into
  `system/data/usda_sr_legacy/`; `food.csv` and `nutrient.csv` are included.
- `system/.venv/` — recreated by `uv sync`.

## Related

- [Coffee Lab](https://github.com/ezhou89/coffee-lab) — separate mirror
  project: bean × roast × extraction matrix and percentage-weighted blend model.
