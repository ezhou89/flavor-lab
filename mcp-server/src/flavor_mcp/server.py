"""Flavor MCP server (stdio).

Exposes the Flavor Lab deterministic pairing graph and the Coffee Lab
matrix over MCP. Every tool runs against the shipped JSON bundles
(see data.py) — real set intersections and database lookups, nothing
mocked. Unresolvable ingredients error clearly instead of guessing.

Run:  flavor-mcp            (after `uv sync` in mcp-server/)
       uvx --from "flavor-mcp @ git+https://github.com/ezhou89/flavor-lab#subdirectory=mcp-server" flavor-mcp
"""
from __future__ import annotations

import json

from mcp.server.mcpserver import MCPServer

from .data import Store

mcp = MCPServer(
    name="flavor-mcp",
    title="Flavor Lab MCP",
    description=(
        "Deterministic flavor-pairing graph (FlavorDB, 940 ingredients) and "
        "Coffee Lab bean x roast x extraction matrix. Counts only — no "
        "intensity/OAV data. Research-first data (CC BY-NC-SA / CC BY-NC): "
        "not for commercial use."
    ),
    version="0.1.0",
)

STORE = Store()


def _ok(payload: dict) -> str:
    return json.dumps(payload, indent=2)


@mcp.tool(description="Shared-molecule count + rank between two ingredients.")
def flavor_pairing(ingredient_a: str, ingredient_b: str) -> str:
    """How strongly two ingredients pair, by shared flavor molecules."""
    a = STORE.resolve(ingredient_a)
    b = STORE.resolve(ingredient_b)
    if a is None:
        return _ok({"error": f"Unmapped — no FlavorDB entity for {ingredient_a!r}",
                    "ingredient": ingredient_a})
    if b is None:
        return _ok({"error": f"Unmapped — no FlavorDB entity for {ingredient_b!r}",
                    "ingredient": ingredient_b})
    return _ok(STORE.pairing(a[0], b[0]))


@mcp.tool(description="Top pairing partners for one ingredient, ranked by shared molecules.")
def top_pairings(ingredient: str, n: int = 10) -> str:
    """Top partners for an ingredient, with shared-molecule counts and ranks."""
    r = STORE.resolve(ingredient)
    if r is None:
        return _ok({"error": f"Unmapped — no FlavorDB entity for {ingredient!r}",
                    "ingredient": ingredient})
    return _ok(STORE.top_pairings(r[0], max(1, min(n, 50))))


@mcp.tool(description="A surprising high-sharing pair, drawn from the precomputed list.")
def surprise_pairing(seed: int | None = None) -> str:
    """One surprising-but-real pairing. Same seed -> same pair."""
    return _ok(STORE.surprise_pairing(seed))


@mcp.tool(description="Break down a recipe: pairwise matrix + deliciousness (D) and nutrition (N) scores.")
def breakdown(ingredients: list[dict], servings: float = 1) -> str:
    """Score a recipe. ingredients: [{name, grams}] (grams optional, assumed
    100g and flagged). Returns D scores, N-index + components, both-high
    flag, and thin/unmapped/no-USDA flags."""
    try:
        return _ok(STORE.breakdown(ingredients, servings))
    except (ValueError, TypeError) as e:
        return _ok({"error": str(e)})


@mcp.tool(description="Current unmapped/thin gap findings from the closure queue.")
def list_gaps(limit: int = 20) -> str:
    """What the graph still can't map — the closure queue, summarized."""
    return _ok(STORE.gaps(max(1, min(limit, 100))))


@mcp.tool(description="Coffee matrix overview: species x roasts x methods, coverage, and the honesty note.")
def coffee_matrix() -> str:
    """The Coffee Lab matrix: 48 cells, what is derived vs gap, and why."""
    return _ok({
        "matrix": STORE.coffee["matrix"],
        "db_counts": STORE.coffee["db_counts"],
        "gate": STORE.coffee["gate"],
    })


@mcp.tool(description="Roast ladder: how aroma changes across light -> dark.")
def coffee_roast_ladder() -> str:
    """Odor intensity per roast level (bean frame, Arabica Catimor, single origin)."""
    return _ok(STORE.coffee["tests"]["roast_ladder"])


@mcp.tool(description="Extraction ladder: concentration/TDS/pH per brewing method.")
def coffee_extraction_ladder() -> str:
    """Per-mL and per-cup numbers by method (cup frame)."""
    return _ok(STORE.coffee["tests"]["extraction_ladder"])


@mcp.tool(description="Arabica vs Robusta marker compounds, green and roasted.")
def coffee_species_contrast() -> str:
    """Species separators — and why they don't survive roasting as one set."""
    return _ok(STORE.coffee["tests"]["species_contrast"])


@mcp.tool(description="Coffee + cocoa (mocha) pairing, with context pairs.")
def coffee_mocha_pairing() -> str:
    """The classic mocha pair, computed live from the bundle, plus context."""
    out = {"mocha": STORE.coffee_pairing("Cocoa")}
    out["context"] = {
        "coffee_tea": STORE.coffee_pairing("Tea"),
        "coffee_peanut": STORE.coffee_pairing("Peanut"),
        "coffee_tomato": STORE.coffee_pairing("Tomato"),
    }
    out["from_matrix"] = STORE.coffee["tests"]["mocha_pairing"]
    return _ok(out)


@mcp.tool(description="Shared molecules between Coffee and any ingredient.")
def coffee_pairing(ingredient: str) -> str:
    """Coffee's overlap with one ingredient, by shared molecules."""
    return _ok(STORE.coffee_pairing(ingredient))


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
