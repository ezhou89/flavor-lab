# Flavor MCP server

MCP server for the Flavor Lab deterministic pairing graph and the Coffee
Lab matrix. Built in public — this repo is public, the data is
research-first, and every number the server returns is a set intersection
or a database lookup. Nothing is mocked; unresolvable ingredients error
clearly instead of guessing.

## Tools

| Tool | What it returns |
|---|---|
| `flavor_pairing(a, b)` | Shared-molecule count + rank between two ingredients (e.g. Parmesan∩Pear 37) |
| `top_pairings(ingredient, n)` | Top partners ranked by shared molecules |
| `surprise_pairing(seed?)` | A surprising high-sharing pair (seeded for reproducibility) |
| `breakdown(ingredients, servings)` | Pairwise matrix + deliciousness (D) and nutrition (N) scores, both-high flag, thin/unmapped/no-USDA flags |
| `list_gaps(limit)` | Current unmapped/thin findings from the closure queue |
| `coffee_matrix()` | 48-cell matrix overview: derived vs gap |
| `coffee_roast_ladder()` | Odor intensity per roast level |
| `coffee_extraction_ladder()` | Concentration/TDS/pH per brewing method |
| `coffee_species_contrast()` | Arabica vs Robusta markers (green + roasted) |
| `coffee_mocha_pairing()` | Coffee∩Cocoa 125 + context pairs |
| `coffee_pairing(ingredient)` | Coffee's shared molecules with any ingredient |

Counts only — the graph has no intensity/OAV data. Thin entities (≤9
molecules) are flagged, not hidden. The nutrition index is the pilot's
formula: mean of 5 capped FDA-DV components (equal weights = stated
convention, not a measurement).

## Install

No clone needed — run straight from this repo with `uvx`:

```bash
uvx --from "flavor-mcp @ git+https://github.com/ezhou89/flavor-lab#subdirectory=mcp-server" flavor-mcp
```

Per-platform configs live in `clients/` (Claude Desktop, Claude Code,
Cursor, VS Code) — see `clients/README.md`.

From a checkout:

```bash
cd mcp-server
uv sync
uv run flavor-mcp
```

(`uv.lock` is not shipped — it exceeds the push transport limit;
`uv sync` regenerates it. The SDK pin lives in `pyproject.toml`.)

## Data

The server ships compact JSON bundles in `src/flavor_mcp/data/`:

- `explorer-bundle-meta.json` + `explorer-bundle-ingredients-0..5.json`
  — 940 ingredients with molecule-id lists, sharded for transport
  (the full bundle is ~457 KB; shards are ≤84 KB each). Rebuild with
  `scripts/shard_bundle.py` after regenerating the bundle.
- `name_index.json` — name/alias/synonym → entity id.
- `variants.json` — 17 hand-verified mappings from the pilots
  (generic / form-variant / genus-standin, each source-tagged).
- `nutrition.json` — per-100g USDA SR Legacy values for 293 entities.
- `coffee_matrix.json` — the Coffee Lab matrix + first tests.
- `closure-queue.jsonl` — 103 gap findings.

The 79 MB raw FlavorDB dump and the sqlite binaries are NOT shipped
(regenerable — see the parent repo README). Rebuild the bundles with:

```bash
python3 scripts/build_explorer_bundle.py  # in flavor-lab/system/
python3 scripts/build_name_index.py
python3 scripts/build_nutrition_bundle.py
python3 scripts/build_variants.py
```

Set `FLAVOR_MCP_DATA_DIR` to point the server at a different data dir.

## ChatGPT

ChatGPT does **not** support MCP natively. Use the HTTP wrapper
(`hosted/app.py`, stdlib only) + the OpenAPI spec
(`openapi/chatgpt-actions.yaml`) as a GPT Action — see
`hosted/README.md`. No hosted endpoint exists yet; you deploy it.

## Tests

```bash
uv run python tests/smoke_test.py   # 22 checks against verified values
```

## Licenses — read this before using the data

- **Code in this directory (server, scripts): MIT** — see `LICENSE`.
- **FlavorDB data: CC BY-NC-SA 3.0** — research use with attribution.
  Not for commercial use.
- **FooDB data: CC BY-NC 4.0** — research use. Not for commercial use.
- **Recipe1M: research-only.** FlavorGraph code: Apache 2.0. Ahn data:
  CC BY 4.0. USDA FoodData Central: public domain (U.S. government).
- The supplemental paper data is cited per entity; papers retain their
  own licenses. If you commercialize anything built on this data, get
  permission first — the project is research-first by design.
